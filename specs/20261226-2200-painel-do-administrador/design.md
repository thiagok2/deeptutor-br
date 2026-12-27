# Design: Painel do administrador

Requisitos: [requirements.md](requirements.md).

## Visão geral

```
login (admin) ─────────────────────────────▶ /painel
"Início" no menu lateral (admin) ──────────▶ /painel
"Nova conversa" (todos) ───────────────────▶ /chat (como hoje)
botão "Iniciar conversa" no Painel ────────▶ /chat
login / "Início" de quem não é admin, ou admin "vendo como" ──▶ /chat (como hoje)

/painel (web/app/(utility)/painel/page.tsx) ──▶ <PainelDoAdmin/> (web/features/edutrilha/painel/)
        │  GET /api/edutrilha/painel  (só admin)
        ▼
deeptutor/edutrilha/painel/  ── numeros.py (uma função por contagem) ── api.py
```

## D1. Entrada do administrador (R1)

Uma função do fork decide o início: `inicioDaConta(status)` em `web/features/edutrilha/painel/inicio.ts` devolve `"/painel"` para administrador sem "ver como" e `"/chat"` para os outros. O hook `useInicio()` a usa na tela.

- **Login:** a página de login já chama o fork (`EntrandoNoAmbiente`). Quando o destino é o padrão `/`, ela passa a ir para `inicioDaConta(status)`. Um `next=` explícito (link de volta) continua valendo.
- **"Início" no menu lateral:** é a aba "home" de `CategoryNavigation` (hoje abre a prateleira e, recolhida, vai a `/chat`). Para o administrador, o clique leva a `useInicio()` = `/painel`; "Nova conversa" continua abrindo a conversa nova.
- **Botão "Iniciar conversa" no Painel:** vai para `/chat`, conversa nova.
- **Menu do usuário** (`MenuVerComo`, só admin): item **Painel**, levando a `/painel`.
- **"Voltar à minha tela"** (fim do "ver como") leva ao Painel, a tela do administrador.
- Digitar `/` na barra continua indo a `/chat` (redirect estático do `next.config.js`, que não sabe quem é admin; não mexo).

### Linhas no upstream (pedem ok do Thiago; entram na tabela de `como-estender-o-fork.md` com teste de guarda)

| Arquivo | Linha |
|---|---|
| `web/app/(auth)/login/page.tsx` | destino depois do login: `next` explícito ou `inicioDaConta(status)` (nos dois pontos: já logado e após login) |
| `web/components/sidebar/CategoryNavigation.tsx` (aba "Início", `CategoryTabs`) | ao clicar, `useInicio()`: leva a `/painel` quando é admin; para os outros fica igual (só abre a prateleira; recolhida, vai a `/chat`) |

## D2. Números (R2)

`deeptutor/edutrilha/painel/numeros.py`. Cada contagem é uma função pura que lê uma fonte e devolve `int | dict | None`; `None` vira "—" na tela.

| Widget | Função | Fonte |
|---|---|---|
| Usuários (total e por perfil) | `usuarios()` | `deeptutor.multi_user.identity` (lista de contas) + `politica_docente.perfil_da_conta` |
| Ativos 7 e 30 dias | `ativos(agora)` | `data/system/audit/usage.jsonl` (`time`, `user_id`); lê de trás para frente até passar de 30 dias |
| Bases de conhecimento | `bases()` | pastas `knowledge_bases/*` dos parceiros e do workspace do admin (sem repetir nome) |
| Questões do banco | `questoes()` | `banco_questoes.repositorio`: `count(*)` (aprovadas e total) |
| Parceiros | `parceiros()` | `data/partners/*` (sem `_`); separa "de gestor" pelo `catalogo` e o resto como especialistas |

- Os ativos não contam o admin (o registro de uso já não grava admin).
- `resumo(agora)` chama todas dentro de `try` individual e devolve `{"numeros": {...}, "gerado_em": ...}`; cache de 60 s.
- Só contagens: nenhum nome, e-mail ou id sai da rota.

## D3. Lista única de widgets e ações (R3, R4.3)

`web/features/edutrilha/painel/itens.ts`:

```ts
export const WIDGETS: Widget[] = [
  { chave: "usuarios", rotulo: "Usuários", detalhe: porPerfil },
  { chave: "ativos", rotulo: "Ativos", detalhe: seteETrinta },
  { chave: "bases", rotulo: "Bases de conhecimento" },
  { chave: "questoes", rotulo: "Questões no banco" },
  { chave: "parceiros", rotulo: "Parceiros", detalhe: gestorEEspecialistas },
];
export const ACOES: Acao[] = [
  { rotulo: "Acessar como gestor de uma rede", para: "/como-gestor", icone: Landmark },
  { rotulo: "Conversar com o especialista de mercado", parceiro: "especialista-de-mercado", emBreve: true },
  { rotulo: "Iniciar conversa", para: "/chat", marcaVisto: true },
];
```

- Para adicionar um widget: uma linha em `WIDGETS` e uma função em `numeros.py` com a mesma chave.
- Ação com `parceiro` fica desabilitada ("em breve") enquanto o parceiro não existir (o servidor devolve `parceiros_existentes`); quando existir, abre a página do parceiro (`/partners/<id>`), onde o administrador já conversa com qualquer parceiro.
- "Ver como professor sorteado", "Ver como gestor sorteado" e "Administração" ficam no menu (R3.3); o Painel repete como botões pequenos numa linha abaixo.

## D4. Rota (R4.4)

`deeptutor/edutrilha/painel/api.py`: `GET /api/edutrilha/painel` → `resumo()` + `parceiros_existentes` (ids das ações com parceiro que já existem). Exige admin (`get_current_user().is_admin`, senão 403). Registrada em `modules/manifests/server.json`, como as outras do fork.

## D5. Tela

`PainelDoAdmin`: título "Painel", grade de widgets (2 colunas no celular, 5 no desktop), ações em cartões grandes (ícone, título, uma linha de explicação), linha de botões pequenos. Usa os mesmos componentes e cores do fork (estações).

## Propriedades de corretude

- P1: não-admin nunca é levado a `/painel`, e `GET /painel` devolve 403 para ele.
- P2: admin "vendo como" (pessoa ou rede) nunca é levado a `/painel`.
- P3: "Nova conversa" e "Iniciar conversa" sempre levam ao chat; só login e "Início" levam o admin ao Painel.
- P4: a resposta da rota não contém nome, e-mail nem id de conta.
- P5: uma contagem que falha vira `None` sem derrubar as outras.
