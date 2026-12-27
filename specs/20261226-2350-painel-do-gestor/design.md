# Design: Painel do gestor e acesso ao parceiro de normas

Requisitos: [requirements.md](requirements.md) (aprovados 26/12/2026, com as 4 respostas assumidas).

## Visão geral

```
login / "Início" ─┬─ admin (na própria tela) ─────────────▶ /painel            (como hoje)
                  ├─ gestor (rede ou escola) ─────────────▶ /painel-do-gestor  (novo)
                  ├─ admin "como gestor da rede" ─────────▶ /painel-do-gestor  (da rede escolhida)
                  └─ docente, admin vendo uma pessoa ──────▶ /chat              (como hoje)

/painel-do-gestor (web/app/(utility)/painel-do-gestor/page.tsx) ──▶ <PainelDoGestor/> (web/features/edutrilha/painel/)
        │  GET /api/edutrilha/painel/gestor   (gestor, ou admin como gestor da rede)
        ▼
deeptutor/edutrilha/painel/gestor.py  ── alcance (contas) ── uso.py (conversas, respostas, tokens por conta)
```

## D1. Botão das normas na tela da turma (R1)

- Hoje: `LinkDasNormas` (pílula de 13px) é desenhado no **fim** de `ContextoDaConversa`, depois da turma, estação e descritores.
- Novo: o mesmo componente ganha a forma de **cartão-botão** (ícone de balança, título "Normas e regras da rede", uma linha
  "Faltas, conselho de classe, disciplina, ECA, casos de bullying e violência") e passa para **logo abaixo da escolha de
  turma**, antes dos detalhes. A pílula do fim sai (um só botão na tela).
- Regras de quando aparece não mudam: `usePapel().normas` (o servidor decide pelo catálogo) e não está em normas.
  Vale para docente e para gestor no modo professor, como hoje.
- Clique: `abrirNormas()` de hoje (modo `normas`, conversa nova, sem turma).

## D2. Entrada do gestor (R2)

`inicio.ts` ganha o caso do gestor; a página de login e a aba "Início" já chamam `inicioDaConta` (linhas do upstream aprovadas
na spec 2200), então **nenhum arquivo do upstream muda**.

```ts
export const TELA_DO_PAINEL_DO_GESTOR = "/painel-do-gestor";
export function inicioDaConta(status) {
  if (status?.is_admin && !status.ver_como) return TELA_DO_PAINEL;
  if (eGestorNoStatus(status)) return TELA_DO_PAINEL_DO_GESTOR;   // GESTOR_ESCOLAR / GESTOR_REDE, ou admin "como gestor da rede"
  return TELA_DO_CHAT;
}
```

- `eGestorNoStatus`: `status.perfil` em `GESTOR_ESCOLAR|GESTOR_REDE`, e, quando o admin vê como alguém, só se for
  "como gestor da rede" (`ver_como.conta_id === null`). Admin vendo uma **pessoa** gestora vai ao chat, como hoje (P2 da spec 2200).
- "Nova conversa" não passa por aqui (continua no chat, com o parceiro do gestor).
- No menu do usuário, item "Painel" também para o gestor (leva a `/painel-do-gestor`).

## D3. Alcance do painel (R3, pergunta 1)

`deeptutor/edutrilha/painel/gestor.py`, função `contas_do_alcance(papel) -> list[conta_id] | None`:

| Papel | Quem entra |
|---|---|
| gestor da rede | contas (não admin, ativas, com `edutrilha_id`) com alguma escola numa rede do gestor |
| gestor escolar | contas com alguma escola **igual** a uma escola do gestor |
| admin como gestor da rede | contas com escola na rede escolhida (`papel.rede_id`) |

- Escolas de cada conta: `ficha_mod.escolas_dos_professores([...ids])`, uma consulta para todas (já usada pela Ficha).
- Escolas/redes do gestor: a ficha dele (`ficha_do_professor`), como `_redes_permitidas` faz hoje; no "como rede", a rede escolhida.
- Ficha e cota **não mudam** (gestor escolar continua vendo a rede lá; anotado como pendência, fora desta spec).
- `None` (não deu para saber o alcance) → números do alcance viram "—"; o "geral" continua.

## D4. Números (R3)

`deeptutor/edutrilha/painel/uso.py`: `uso_da_conta(conta_id, desde) -> Uso(conversas, respostas, tokens, ativo)`, lendo só
arquivos da conta, em modo leitura:

| Número | Fonte | Regra |
|---|---|---|
| respostas | `chat_history.db`, `messages` | `role = 'assistant'` e `created_at >= desde` |
| conversas | `chat_history.db`, `messages` | `count(distinct session_id)` com mensagem desde `desde` (conversa com atividade, não só criada) |
| tokens | `usage.sqlite3`, `llm_calls` | soma de `total_tokens` do `usage_json` com `started_at >= desde` (inclui o parceiro: o gasto dele já é copiado para a conta, `cota/especialista.py`) |
| ativo | — | respostas > 0 |

- Janela: 7 dias (`desde = agora - 7*86400`).
- Alcance: soma de `uso_da_conta` das contas do alcance; também `cadastrados` = nº de contas do alcance, `professores` = as
  de perfil DOCENTE, `turmas` = `len(papel.alcance(papel).turmas)`.
- Geral: soma de todas as contas não admin (o admin não entra, como no painel dele). Calculado uma vez e guardado em cache
  de 5 min (é o mesmo para todos os gestores).
- Alcance: cache de 60 s por `papel.chave`.
- Conta sem arquivo → zeros. Arquivo ilegível → a conta é pulada e o número leva a marca `parcial: true` (a tela mostra "≈").
- Resposta da rota: só totais (P1). Nada de id, nome ou número por pessoa.

Formato:

```json
{
  "alcance": {"nome": "Rede municipal de Maceió", "tipo": "rede"|"escola",
              "cadastrados": 12, "professores": 10, "turmas": 14,
              "ativos": 4, "conversas": 31, "respostas": 120, "tokens": 845000, "parcial": false},
  "geral":   {"cadastrados": 60, "ativos": 9, "conversas": 70, "respostas": 300, "tokens": 2100000, "parcial": false},
  "acoes":   {"normas": true, "modo_professor": true, "equipe": true},
  "dias": 7, "gerado_em": 1767000000
}
```

## D5. Rota (R3, R4)

`deeptutor/edutrilha/painel/api.py`: `GET /api/edutrilha/painel/gestor`.

- Papel pela `papel_da_tela()` (já resolve gestor de verdade e admin como gestor da rede).
- Papel não gestor → 403.
- `acoes`: `normas` = `catalogo.normas_da_rede(papel) is not None`; `modo_professor` = `pode_modo_professor(papel)`;
  `equipe` = mesma regra da tela de equipe (`_exige_equipe` da cota: gestor tem).
- A rota fica no mesmo router do painel (já registrado no manifesto).

## D6. Tela (R3, R4)

`web/features/edutrilha/painel/PainelDoGestor.tsx`, mesma cara do `PainelDoAdmin`:

- Título "Painel" e subtítulo com o alcance ("Rede municipal de Maceió" ou o nome da escola) e "últimos 7 dias".
- **Grade de widgets**: Ativos, Conversas, Respostas, Tokens. Cada widget mostra o número do alcance grande e, embaixo,
  "no geral: N". Tokens em forma curta ("845 mil", "2,1 milhões"). Mais uma linha pequena: "10 professores · 14 turmas".
- **Ações** (cartões grandes, lista `ACOES_DO_GESTOR` em `itens.ts`, cada uma com condição):
  1. "Conversar com o parceiro da rede" → modo `gestor`, `/chat`.
  2. "Normas e regras da rede" → `abrirNormas()` (só se `acoes.normas`).
  3. "Conversar como professor" → modo `professor`, `/chat` (só se `acoes.modo_professor`).
  4. "Equipe e cota" → `/equipe` (só se `acoes.equipe`).
- "—" em número que não veio; "≈" quando `parcial`.

## D7. Testes

`tests/edutrilha/test_painel_gestor.py` (com contas e bancos de teste em pasta temporária, sem banco de verdade):

- `uso_da_conta`: conta sem arquivos → zeros; mensagens fora da janela não contam; tokens somam `total_tokens`.
- alcance: gestor escolar só vê contas da sua escola; gestor da rede só da rede; admin como rede, a escolhida.
- rota: docente → 403; resposta sem nenhum id/nome (procura os ids de teste no JSON).
- `inicio.ts`: teste do front (se houver suíte) ou conferência na tela.

## Propriedades de corretude

- P1: a resposta da rota nunca contém nome, e-mail ou id de conta, nem número de uma pessoa.
- P2: gestor escolar nunca vê contas de outra escola no painel.
- P3: docente e admin "vendo uma pessoa" nunca são levados ao painel do gestor; a rota devolve 403 ao docente.
- P4: um número que falha vira "—" (ou "≈" parcial) sem derrubar os outros.
- P5: o botão das normas só aparece quando o servidor diz que a rede tem parceiro de normas.

## Fora desta spec

- Restringir o gestor escolar à escola também na Ficha e na cota.
- Valor em reais dos tokens.
- Gráfico por dia (só totais de 7 dias agora).
