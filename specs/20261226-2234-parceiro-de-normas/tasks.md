# Tarefas: parceiro de normas da rede

Status: tarefas 1–12 feitas em 26/12/2026; falta a 13 (Thiago, pela tela), a 14 (bateria) e a 15 (commit). Requisitos e design aprovados pelo Thiago em 26/12/2026.

| # | Tarefa | Requisitos | Situação |
|---|---|---|---|
| 1 | Script `scripts/baixar_normas.py`: baixa o texto oficial (Câmara) e extrai os artigos escolhidos, literal, com fonte e data | R2, R6 | feito: fonte é o texto atualizado da Câmara (o Planalto recusa conexão automática); lei sem alteração cai na publicação original |
| 2 | Base nacional `conhecimento/normas/nacional/BR-*.md` (D2): artigos literais + linha "Na escola" | R2, R4, R6 | feito: 17 arquivos, ~23 mil palavras; BNCC/DCN (resoluções CNE), Fundeb e PNE ficaram fora (não estão na Câmara; PNE e Fundeb já estão nas bases do gestor) |
| 3 | Roteiros de caso `conhecimento/normas/casos/CASO-*.md` (8, D3) | R9 | feito |
| 4 | Rotina `conhecimento/normas/casos/ROTINA-*.md` (6, D3) | R11 | feito |
| 5 | Base de Maceió `conhecimento/normas/maceio/2704302-normas-*.md` (D4): o que foi achado + "não publicado" por tema | R2, R5 | feito: quase nada publicado; site da matrícula e PDF do PME fora do ar em 26/12 |
| 6 | Base de Alagoas `conhecimento/normas/alagoas/AL-normas-*.md` (D4) | R2, R5 | feito: Estatuto (Lei 6.196/2000, SAPL), Lei 7.790/2016 (placa do Ideb) e índice do que existe/falta |
| 7 | Prática das escolas `AL-pratica-regimentos-de-escolas.md` (D4b), com os avisos "confira com a lei" | R11 | feito: 1 regimento (E.E. de Maceió, 1ª GEE), sem nomes de pessoas |
| 8 | Manifesto `conhecimento/normas/bases.yaml` (D1) | R7 | feito |
| 9 | Almas `almas/normas-maceio.md` e `almas/normas-alagoas.md` (D5) | R4 | feito |
| 10 | `perguntas-teste.md`: 30 perguntas por parceiro com a resposta esperada (D8) | R8, R10, R11 | feito |
| 11 | `roteiro-de-cliques.md`: criar bases, alma e parceiro pela tela (D7) | R7 | feito |
| 12 | `pedidos-a-rede.md`: o que falta, com mensagem pronta para a SEMED e a SEDUC (D4) | R2 | feito |
| 13 | Thiago cria pela tela (local) e copia os ids para `parceiros_normas.json` (D6) | R7, R1 | feito por código (script `criar_parceiros_normas.py`), ids no json |
| 14 | Rodar a bateria no gpt-4.1-mini e registrar em `resultados-perguntas-teste.md` | R8 | feito: 57 de 60 |
| 15 | Commit, com ok do Thiago | — | |
