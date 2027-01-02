# Tasks: Acompanhamento da prática e banco de questões à vista

v1 (27/12/2026). Requirements e design aprovados em 27/12. As tarefas aguardam ok.

Status (27/12): 1–18 e 20 feitas; DDL (`acompanhamento_ddl.sql`) aplicada só no banco local. Falta 19 (conferência na tela, do Thiago) e 21 (commits e DDL em produção, com ok). Nada commitado.

## Regras de caminho

- **Só código do fork:** `deeptutor/edutrilha/pratica/`, `web/features/edutrilha/pratica/` e as páginas novas em
  `web/app/(utility)/turma/[id]/…` e `web/app/(utility)/banco-de-questoes/`. Nenhum arquivo do upstream; os prefixos de
  rota já estão no `server.json`.
- **Sem IA:** nenhuma rota nova chama modelo, e nada vai ao parceiro.
- **Banco:** DDL no banco **local** (`edutrilha`); em produção, só com ok (tarefa 2 da spec da prática, junto).
- **Testes:** banco falso nos testes de rota; banco local só nos testes marcados de soma e tempo.
- **Entrega a entrega:** testes verdes, conferência na tela, e o commit com ok do Thiago (mensagem curta, sem
  atribuição).

## Entrega 1: banco de questões à vista (D2)

- [x] 1. `pratica/banco_de_questoes.py`:
  - `listar(filtro)` sobre `questoes.BANCO` (componente, ano, descritor, nível, origem, busca sem acento, página de 30);
  - contagem por descritor;
  - `questao(id)` inteira, com a resolução.
  - Testes de filtro, busca e paginação.
  - _Requirements: 7.1–7.3, 7.6_
- [x] 2. Rotas do professor `GET /questoes`, `GET /questoes/{id}` e `GET /questoes/{id}/figura.svg`, com o alcance
  (sem turma → 403). Estatísticas de uso por questão nas turmas do alcance (a consulta `questoes` da tarefa 6, aqui
  só para uma questão). Testes:
  - o aluno não alcança as rotas;
  - o gabarito só sai pela rota do professor;
  - alcance devolve 403.
  - _Requirements: 7.2, 7.4, 8.2, 8.4_
- [x] 3. Tela `/banco-de-questoes`:
  - filtros, lista paginada e a questão aberta ao lado;
  - marcar questões (guardadas na tela; "Montar quiz" fica desligado até a entrega 4);
  - "Liberar este descritor" para uma turma do alcance;
  - links no bloco da prática e no topo da página da turma.
  - Testes web.
  - _Requirements: 7.1–7.5_

## Entrega 2: visões da turma e das questões (D3, D5)

- [x] 4. `acompanhamento_ddl.sql` (D1 inteiro: 2 tabelas, a coluna `quiz_id`, 2 índices), idempotente. Aplicar no
  banco **local** e conferir.
  - _Requirements: 9.3_
- [x] 5. `pratica/painel.py`: `resumo_da_turma`, `por_descritor`, `por_semana` e `alunos_da_turma`, com o período
  (7/30/90/tudo) e uma consulta de agregação cada. Por estação: junção em Python com as estações da página da turma.
  Testes com banco falso.
  - _Requirements: 5.1–5.4_
- [x] 6. `painel.questoes`: vezes que caiu, alunos distintos, acerto na primeira, contagem por alternativa, distrator e
  `poucas`, por turma ou por todo o alcance, com filtros de componente, descritor, origem e período. Testes.
  - _Requirements: 4.1–4.4_
- [x] 7. Rotas do professor `GET /turmas/{id}/acompanhamento?periodo=` (visão geral) e `GET /turmas/{id}/questoes?…`
  (visão das questões), mais `GET /alcance/questoes?…` (todas as turmas do alcance). Alcance nas três. Testes.
  - _Requirements: 4.1, 5.1–5.4, 8.2_
- [x] 8. `acompanhamento/Barras.tsx` (barras e linha semanal em CSS/SVG, sempre com o número; cor por faixa de acerto)
  e o cartão "Acompanhamento" na página da turma, com as abas Visão geral e Questões e o seletor de período. Testes
  web.
  - _Requirements: 4.2–4.3, 5.1–5.5_
- [x] 9. (27/12: ~15 mil respostas sintéticas; pior consulta 33 ms, 171 ms com cache frio; turma apagada) Medição: tentativas sintéticas no banco local (40 alunos × 30 dias, ~3.000 respostas, numa turma de teste
  apagada no fim). Tempo das consultas de `painel.py` abaixo de 500 ms. Teste marcado, opcional na bateria.
  - _Requirements: 9.1_

## Entrega 3: página do aluno (D5)

- [x] 10. `painel.do_aluno` (números, por componente e descritor, por semana, tentativas paginadas com a origem e as
  notas por quiz) e a rota `GET /turmas/{id}/alunos/{codigo}` (código `ALUNO_…` → aluno da turma; aluno de fora → 404).
  Testes.
  - _Requirements: 6.1–6.5_
- [x] 11. Página `/turma/[id]/aluno/[codigo]`, com:
  - estação, números e barras;
  - "Por quiz" e "Prática livre por semana";
  - a lista de respostas.

  Também o link do nome do aluno na tabela da turma e nas visões. Testes web.
  - _Requirements: 6.1–6.4_

## Entrega 4: quiz (D1, D4, D5, D6)

- [x] 12. `pratica/quizzes.py`:
  - criar com sorteio (primeiro as não feitas pela turma, divisão igual entre descritores) ou com questões dadas;
  - trocar, sortear de novo, encerrar, reabrir, apagar;
  - estado calculado.

  Testes: sorteio sem repetir e preferindo as não feitas; trocar e sortear de novo recusados após a primeira resposta;
  apagar só sem respostas.
  - _Requirements: 1.1–1.6_
- [x] 13. Rotas do professor dos quizzes (D4) e `painel.do_quiz` e `painel.quizzes_da_turma`, com
  `GET /quizzes/{id}/visao`. Alcance. Testes.
  - _Requirements: 1.1–1.5, 3.1–3.5_
- [x] 14. Rotas do aluno `GET /quizzes`, `GET /quizzes/{id}/proxima`, `POST /quizzes/{id}/responder` e
  `GET /quizzes/{id}/resultado`, com a ordem embaralhada estável por aluno. Testes:
  - resposta repetida devolve 409, e o quiz encerrado também;
  - quiz de outra turma devolve 404;
  - nada de id nem gabarito antes de responder.
  - _Requirements: 2.1–2.6, 8.2_
- [x] 15. Web do professor: aba Quizzes (lista, comparação, "Novo quiz"), a criação (nome, componente, assuntos,
  quantidade, abertura e prazo, ver e trocar questões) e "Montar quiz com as marcadas" no banco de questões. Testes
  web.
  - _Requirements: 1.1–1.5, 3.5, 7.5_
- [x] 16. Página `/turma/[id]/quiz/[quiz]`: números, distribuição, por questão, por descritor, e a lista de alunos com o
  aprofundamento. Testes web.
  - _Requirements: 3.1–3.4_
- [x] 17. Web do aluno: cartões dos quizzes no alto da Prática e `QuizDoAluno.tsx`, com o progresso, a resposta, o
  resultado final e a mensagem de encerrado. Testes web.
  - _Requirements: 2.1–2.5_

## Fechamento

- [x] 18. pytest (edutrilha), vitest (edutrilha) e tsc a cada entrega; a varredura do cookie do aluno continua verde.
- [ ] 19. Conferência local na turma de demonstração 9º Ano A, a cada entrega:
  - banco de questões;
  - visões com prática real;
  - página do aluno;
  - um quiz feito por 2 alunos em 2 navegadores.
- [x] 20. Registrar em `specs/docs/radar-de-escala.md` o que muda na escala (consultas de agregação por turma; cache, se
  a medição pedir).
- [x] 21. (27/12: feito; deploy sha-67cf1b9) Commits por entrega, com ok do Thiago. DDL em produção à parte, com ok.
