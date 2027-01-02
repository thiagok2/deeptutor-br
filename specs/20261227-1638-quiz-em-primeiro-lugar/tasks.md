# Tasks: Quiz em primeiro lugar na tela do aluno

v1 (27/12/2026). Requirements e design aprovados em 27/12. As tarefas aguardam ok.

Status (27/12): tarefas 1–6 feitas. Falta a conferência (7) e o commit (8). Nada commitado.

## Regras de caminho

- **Só código do fork:**
  - `web/features/edutrilha/pratica/`;
  - `web/app/(publico)/aluno/`;
  - `specs/docs/como-estender-o-fork.md`.

  Nenhum arquivo do upstream. Nada no servidor e nenhuma DDL.
- **Sem IA e sem som novo.**
- **Teste local:** nunca chamar `codigos.gerar` na turma de demonstração.
- Commit com ok do Thiago (mensagem curta, sem atribuição), depois dos commits das specs 1532 e 1608.

## Entrega única

- [x] 1. Rolagem:
  - a caixa `h-dvh overflow-y-auto` nas duas páginas do aluno;
  - `h-full overflow-y-auto` no ranking em tela cheia.
  - _Requirements: 1.1; Design: D1_
- [x] 2. Registrar em `specs/docs/como-estender-o-fork.md` a regra "página fora do AppShell tem a própria área de
  rolagem" (o `globals.css` do upstream põe `overflow: hidden` no `html` e no `body`).
  - _Design: D1_
- [x] 3. Em `QuizDoAluno.tsx`, as funções puras `pendentes(quizzes)` e `fraseDoPrazo(fecha_em, agora)`, com vitest:
  - hoje, amanhã, dias, data e os minutos;
  - a ordem dos pendentes.
  - _Requirements: 2.1, 2.2; Design: D2_
- [x] 4. Componentes, que substituem o `QuizzesAbertos`:
  - `QuizEmDestaque`, com a ilustração, o prazo, o progresso, os pontos e o botão grande com o foco;
  - `OutrosPendentes`;
  - `RevisarQuizzes`, compacto.
  - _Requirements: 2.1–2.4; Design: D3_
- [x] 5. `PraticaDoAluno`:
  - o estado `livre` e o `mostrarLivre`;
  - sem a prática livre na tela, não busca a próxima questão;
  - o link "Quero praticar livre antes";
  - o `ConfirmarLivre` (modal com Esc, clique fora e o foco em "Fazer o quiz");
  - a `FaixaDoQuiz` fixa no alto;
  - a volta ao normal quando não houver pendente;
  - o `?quiz=` continua como está.
  - _Requirements: 3.1–3.6; Design: D4_
- [x] 6. vitest:
  - o destaque, e a prática escondida sem buscar questão;
  - "Começar o quiz";
  - o link e a confirmação (os dois botões e o Esc);
  - a faixa;
  - dois pendentes;
  - sem pendente, com "Rever quizzes".

  Ajustar os testes atuais que usam o `QuizzesAbertos`. Rodar a suíte da edutrilha, o tsc e o lint.
  - _Design: D5_

## Fechamento

- [ ] 7. Conferência local pelo Thiago, no telefone e no computador. Como aluno da turma 9º Ano A, com um quiz aberto:
  - a rolagem;
  - o destaque;
  - o caminho até a prática livre;
  - a faixa;
  - o fim do quiz.
- [x] 8. (27/12: feito; deploy sha-67cf1b9) Commit, com ok.
