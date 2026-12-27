# Design: Fonte em todas as respostas, com página em HTML

Requisitos: [requirements.md](requirements.md) (aprovados 26/12/2026, com as 4 respostas assumidas).

## Visão geral

```
alma (bloco único "Fonte")  ──▶  parceiro responde ... "Fonte: a.md, b.md"
                                        │
consult_subagent (capabilities/subagent/tools.py)
   ├─ junta os arquivos que a busca trouxe (eventos SOURCES do parceiro, hoje descartados)
   ├─ segura a linha "Fonte:" fora do texto ao vivo
   └─ no fim: edutrilha/fontes/conferir.py → linha conferida/completada → resposta final do turno
                                        │
tela: fonteDaResposta.ts → cada nome vira link /fontes/<nome>
   ├─ arquivo do piloto (página anotada, estática)  → como hoje
   └─ os outros → página que lê  GET /api/edutrilha/fontes/<nome>  (o .md da base, na hora)
```

## D1. Bloco único da fonte nas almas (R1)

- Texto num arquivo só: `specs/20261226-2359-fonte-em-todas-as-respostas/bloco-da-fonte.md`, entre marcadores
  `<!-- bloco:fonte -->` … `<!-- /bloco:fonte -->`.

  ```
  ## Fonte no fim da resposta
  Quando uso a minha base, termino com uma linha: `Fonte:` e o nome dos arquivos .md de onde tirei a resposta
  (até 3, os que mais pesaram), separados por vírgula. Só nome de arquivo que apareceu na busca; nunca invento.
  Recusa, pergunta fora do tema ou conversa sem consulta à base: sem linha de fonte.
  ```
- Script `aplicar_bloco.py`: põe (ou troca, se já existe) o bloco no fim de cada alma de parceiro **com base** em
  `data/partners/*/…/SOUL.md` e nos modelos de alma das specs (gestor, normas, especialistas). Sem `--executar`, só mostra
  o que mudaria. Idempotente (rodar de novo não duplica).
- Nos parceiros de gestor, a regra 6 de hoje ("Termino com a fonte…") continua; o bloco só a detalha (até 3, sem inventar).
- Produção: as almas sobem pelo `publicar_alma.py` (já existe), só com ok e o token do Thiago.

## D2. Conferência da linha da fonte (R2)

`deeptutor/edutrilha/fontes/conferir.py`, função pura:

```python
def conferir(texto: str, consultados: list[str]) -> str
```

- `consultados`: nomes de arquivo (`title` dos eventos SOURCES), na ordem e com repetição (mais vezes = mais consultado).
- Separa a linha final com a mesma regra do `separarFonte` da tela (última linha curta começando por "Fonte:").
- Com linha: mantém só nomes `.md` que estão em `consultados` (o resto da linha, como "Censo Escolar", fica);
  se não sobrar nenhum `.md`, troca pelos mais consultados.
- Sem linha e `consultados` não vazio: acrescenta `\n\nFonte: a.md, b.md, c.md` (até 3, por frequência).
- `consultados` vazio: devolve o texto igual (P2).
- Não toca no corpo (P1).

Onde roda (só parceiros, `spec.kind == "partner"`):
1. `services/subagent/partner.py`: o evento `SOURCES` do parceiro passa a ser guardado (`state["fontes"]`) e volta em
   `ConsultResult.fontes` (campo novo, padrão vazio). Linha marcada `# EduTrilha`.
2. `capabilities/subagent/tools.py`:
   - `_stream_answer` não manda ao vivo o pedaço a partir de uma linha que começa com "Fonte" (o resto do texto sai igual).
   - depois do `consult`: `final = conferir(result.final_text, result.fontes)`; o pedaço que falta mostrar (a linha da fonte
     conferida) sai num último `answer_delta`, e `live["text"]` passa a ser `final`. Assim o `final_text_override` vê o texto
     ao vivo igual à resposta e não publica de novo (sem resposta duplicada).
   - `state["answer"] = final` (é o que fica gravado na conversa).
- Falha na conferência: segue com a resposta do parceiro como veio e um aviso no log (nunca derruba a resposta).

São arquivos do upstream (`partner.py`, `tools.py`), já com linhas do fork: **peço ok para essas duas mudanças**; entram na
tabela de `specs/docs/como-estender-o-fork.md` com teste de guarda.

## D3. Página de todo arquivo citável (R3, R4)

**Fonte do texto:** o `.md` que o servidor já guarda de cada base indexada (`data/knowledge_bases/<base>/raw/<arquivo>.md`),
o mesmo que o modelo leu. Nada é gerado no build; atualizar a base atualiza a página.

- Rota `GET /api/edutrilha/fontes/{arquivo}` (`deeptutor/edutrilha/fontes/api.py`):
  - procura o arquivo nas bases dos parceiros que a pessoa pode ver (`visible_partner_cards` → bases de cada um);
    não achou ou não pode ver → 404. Admin vê todas.
  - nome só `[\w.-]+\.md`, sem caminho (nada de `../`).
  - devolve o mesmo formato da página de hoje (`titulo`, `apresentacao`, `origem`, `corpo`, `atualizado_em`,
    `situacao: "sem revisão"`), montado por funções do `gerar_fontes.py` movidas para `deeptutor/edutrilha/fontes/pagina.py`
    (separar título e "Como ler", tirar linhas "Uso:" e outras instruções ao modelo, conferir CPF; sem anotação).
  - cache por arquivo e data de modificação.
- Tela: `/fontes/[arquivo]` passa a aceitar qualquer nome (`dynamicParams` liga):
  - arquivo do piloto com página estática → como hoje;
  - os outros → a mesma `PaginaDaFonteView`, com os dados da rota e a faixa "Texto da base, sem revisão".
- Link na resposta: `pedacosDaFonte` hoje só liga o nome que tem página estática; passa a ligar **todo** `.md`
  (a rota decide se existe; se não, a página diz "fonte não encontrada" com link de volta).

**Nomes repetidos (R3.3):** hoje há 8 nomes iguais entre os especialistas (`01-estacoes-e-niveis.md` etc. em Matemática e
em Português). Proposta: renomear com prefixo (`MAT9-01-…`, `LP9-01-…`) em `especialistas/base/`, reindexar as duas bases
locais e, com ok, as de produção. A rota recusa nome que aparece em mais de uma base que a pessoa vê (devolve 409 e loga),
para nunca mostrar o arquivo errado.

## D4. Testes

- `conferir`: nome inventado sai; sem linha acrescenta os 3 mais consultados; sem consulta não mexe; corpo intacto;
  "Fonte: Censo Escolar" (sem .md) com consulta ganha os .md.
- `tools.py`: o texto ao vivo não mostra a linha da fonte; a resposta final tem a linha conferida; não publica duas vezes.
- rota: arquivo de base que a pessoa não vê → 404; `../x.md` → 404; linhas "Uso:" não aparecem; nome repetido → 409.
- `aplicar_bloco.py`: rodar duas vezes não duplica.
- web: todo `.md` da linha vira link; página dinâmica mostra "sem revisão".
- Bateria curta no gpt-4.1-mini: 5 perguntas por tipo de parceiro (gestor, normas, especialista), conferindo a linha.

## Propriedades de corretude

- P1: a conferência nunca muda o texto antes da linha da fonte.
- P2: sem busca, sem linha nova.
- P3: a rota nunca devolve arquivo de base que a pessoa não alcança, nem fora de `raw/`.
- P4: a resposta aparece uma vez só na tela.
- P5: a página nunca mostra CPF nem as linhas de instrução ao modelo.

## Fora desta spec

- Leitura crítica pela IA (anotação) dos arquivos fora do piloto.
- Conversa comum do Tutor sem parceiro (busca do próprio chat): fica para depois, se o Thiago quiser.
