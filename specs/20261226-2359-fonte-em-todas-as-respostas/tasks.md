# Tasks: Fonte em todas as respostas, com página em HTML

Requisitos e design aprovados em 26/12/2026 (inclui ok para `partner.py`/`tools.py` do upstream e renomear os arquivos
dos especialistas).

Status 27/12: tarefas 1–10 feitas. pytest (multi_user + capabilities) e vitest do fork verdes, tsc ok. Bateria no gpt-4.1-mini (15 perguntas, `build/fonte-testes/rodada1.json`): o modelo escreveu a linha em 9 de 12 respostas com base; a conferência completou as outras 3 e tirou nomes inventados e nomes de base. Ajustes depois da bateria: recusa não ganha fonte; nome de base ("gestor-comum") sai da linha. Descoberto no teste da rota: as bases do gestor são publicadas fatiadas (`[arquivo › título › seção]` + "Contexto:"); `pagina.desfatiar` remonta o .md. Professor só vê páginas dos parceiros liberados no login (a liberação de normas/especialistas acontece ao entrar). Falta: tarefa 11 (produção e commit, com ok).

## Servidor

- [x] 1. `deeptutor/edutrilha/fontes/conferir.py` (`conferir(texto, consultados)`) e testes (D2; P1, P2).
- [x] 2. `services/subagent/partner.py`: guardar os nomes dos eventos SOURCES em `ConsultResult.fontes` (D2.1).
- [x] 3. `capabilities/subagent/tools.py`: segurar a linha "Fonte" no texto ao vivo; conferir no fim; último
  `answer_delta` com a linha; `state["answer"]` conferido (D2.2; P4). Teste de guarda e linha em `como-estender-o-fork.md`.
- [x] 4. `deeptutor/edutrilha/fontes/pagina.py` (montar a página de um .md, sem anotação) e `api.py`
  (`GET /api/edutrilha/fontes/{arquivo}`), registrada no manifesto; testes (D3; P3, P5).

## Almas e bases

- [x] 5. `bloco-da-fonte.md` e `aplicar_bloco.py`; aplicar nas almas locais e nos modelos das specs (D1).
- [x] 6. Renomear os arquivos dos especialistas (`MAT9-`, `LP9-`) e reindexar as duas bases locais (D3).

## Web

- [x] 7. `fonteDaResposta.ts`: todo `.md` vira link; `/fontes/[arquivo]` dinâmico para quem não tem página estática,
  com a faixa "Texto da base, sem revisão" (D3; R4).
- [x] 8. Testes web.

## Fechamento

- [x] 9. pytest e vitest do fork, tsc; bateria curta no gpt-4.1-mini (5 por tipo de parceiro).
- [~] 10. Reiniciar o servidor local e conferir na tela. (servidor reiniciado e rota conferida pela API; a tela fica para o Thiago)
- [x] 11. (27/12: feito; deploy sha-67cf1b9) Produção (almas e bases dos especialistas) e commit, só com ok do Thiago.
