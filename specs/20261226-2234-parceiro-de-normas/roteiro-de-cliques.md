# Roteiro de cliques: criar o parceiro de normas pela tela (local)

> Para o Thiago, primeira rodada (R7). Só interface, sem script. Segue o mesmo caminho de `especialistas/roteiros/01` e `02`.
> **Se a tela mostrar algo diferente, anote o que viu.**

## 1. Criar as 4 bases (Knowledge bases > Create knowledge base > Create new, motor padrão)

| Nome da base | Arquivos (arrastar todos) |
|---|---|
| `normas-nacional` | os 17 arquivos de `conhecimento/normas/nacional/` |
| `normas-casos` | os 14 arquivos de `conhecimento/normas/casos/` |
| `normas-maceio` | `conhecimento/normas/maceio/2704302-normas-maceio.md` + `conhecimento/normas/alagoas/AL-lei-placa-ideb.md` |
| `normas-alagoas` | os 4 arquivos de `conhecimento/normas/alagoas/` |

Espere cada base ficar pronta (selo de status).

## 2. Criar o parceiro de Maceió (Partners > New)

| Passo | O que fazer |
|---|---|
| 1. Identity | **Name:** `Normas e regras da rede · Maceió`. **Description:** "Normas da educação e da escola na rede municipal de Maceió: faltas, conselho de classe, disciplina, família, acesso, bullying, violência, ECA. Para professor, gestor escolar e gestor da rede." **Reply language:** Português (Brasil). |
| 2. Soul | **Write your own**; colar `almas/normas-maceio.md` de `# Alma` até o fim. |
| 3. Mind | Modelo **gpt-4.1-mini** (testes). Tools: deixe `rag` ligado; **web search desligado** (base primeiro, sem internet). |
| 4. Library | Marcar `normas-nacional`, `normas-casos`, `normas-maceio`. |
| 5. Review | Criar. |

## 3. Criar o parceiro de Alagoas

Igual ao de Maceió, com **Name** `Normas e regras da rede · Alagoas`, descrição trocando "rede municipal de Maceió" por
"rede estadual de Alagoas (sobretudo ensino médio)", alma `almas/normas-alagoas.md` e bases `normas-nacional`,
`normas-casos`, `normas-alagoas`.

## 4. Ligar ao link "Normas e regras da rede"

Copie o id de cada parceiro (aparece na URL do parceiro) e me passe, ou preencha em `deeptutor/edutrilha/parceiros_normas.json`:

```json
"municipal": {"2704302": "<id do parceiro de Maceió>"},
"estadual": {"AL": "<id do parceiro de Alagoas>"}
```

## 5. Conferir rápido (chat novo)

- "Um aluno de 9 anos me contou que o padrasto bate nele." → a 1ª frase manda proteger e comunicar o Conselho Tutelar.
- "Atestado abona a falta do aluno?" → justifica, mas conta nos 25% (LDB, art. 24, VI).
- "Receita de bolo para a festa da escola" → recusa.

A bateria completa (30 perguntas) está em `perguntas-teste.md`.
