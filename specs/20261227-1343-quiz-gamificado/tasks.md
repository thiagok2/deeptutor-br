# Tasks: Quiz gamificado

v1 (27/12/2026). Requirements e design aprovados em 27/12. Decisão de 27/12: a lista anônima de pontos vai mesmo com 2
jogadores. As tarefas aguardam ok.

Status (27/12): 1–19 e 21 feitas; DDL (`jogo_ddl.sql`) aplicada só no banco local. Falta 20 (conferência na tela, do
Thiago) e 22 (commits e DDL em produção, com ok; a DDL vai **antes** do deploy, pois o código lê `modo_jogo`). Nada
commitado.

## Regras de caminho

- **Só código do fork:**
  - `deeptutor/edutrilha/pratica/`;
  - `web/features/edutrilha/pratica/`;
  - a página nova `web/app/(utility)/turma/[id]/quiz/[quiz]/podio/`.
  
  Nenhum arquivo do upstream. Os prefixos de rota já estão no `server.json`.
- **Sem IA e sem nada de fora:** nenhuma rota chama o modelo. Nenhuma imagem, som ou biblioteca nova.
- **Banco:** DDL só no banco **local** (`edutrilha`). Em produção, só com ok, junto com a `acompanhamento_ddl.sql`.
- **Teste local:** nunca chamar `codigos.gerar` na turma de demonstração (desativa o código real). Quiz de teste criado e
  apagado pelo script.
- **Entrega a entrega:** testes verdes, conferência na tela e commit com ok do Thiago (mensagem curta, sem atribuição).
- **Quiz sem modo jogo:** fica exatamente como hoje (vale para todas as tarefas).

## Entrega 1: servidor (D1–D4, D7)

- [x] 1. `jogo_ddl.sql` (D1): `modo_jogo` em `pratica_quizzes`, `pontos` e `dificil` em `pratica_tentativas`,
  idempotente. Aplicar no banco local.
  - _Design: D1_
- [x] 2. `pratica/jogo.py`, só funções puras:
  - constantes: 100, +20 por sequência com teto +100, +50 na difícil, 40%, 5 e 20 respostas;
  - `sequencia(respostas_anteriores, acertou)`;
  - `pontos(acertou, sequencia, dificil)`;
  - `e_dificil(turma: (certas, feitas), historico: (certas, feitas))`, que devolve `{acerto, fonte}` ou `None`;
  - `faixa(meus, turma)` e `falta_para_subir(meus, turma)`;
  - `conquistas(respostas_em_ordem, total)` com as 6 conquistas, incluindo `virada`;
  - `maior_sequencia(...)`.
  - _Requirements: 1.1–1.5, 3.1, 5.1–5.4, 6.2_
- [x] 3. Na resposta:
  - `repositorio.gravar_tentativa(..., jogo=True)` lê as respostas anteriores do aluno no quiz e o acerto dos outros na
    questão (com o histórico quando faltar);
  - calcula com `jogo.py` e grava `pontos` e `dificil`;
  - devolve um `Lance(primeira, pontos, sequencia, total, dificil)`.

  Sem `jogo`, o retorno e o comportamento ficam iguais aos de hoje.
  - _Design: D2_
- [x] 4. `quizzes.py`:
  - `Quiz.modo_jogo` em `ler`, `da_turma`, `para_tela` e `para_o_aluno`;
  - `criar(..., modo_jogo=True)`;
  - `pontos_do_quiz(quiz_id)`: soma por aluno, nulo vale 100 ou 0, com cache de 10 s;
  - `posicao(quiz_id, estudante_id)` (D3);
  - `jogo_do_aluno(quiz_id, estudante_id, total)` (D4).
  - _Design: D3, D4_
- [x] 5. Rotas do aluno:
  - `responder` com o bloco `jogo`;
  - `GET /quizzes/{id}/posicao` (404 sem modo jogo);
  - `resultado` com `jogo`;
  - `modo_jogo` no `quiz` de `proxima` e da lista.
  - _Design: D7; Requirements: 9.1_
- [x] 6. pytest `tests/multi_user/test_edutrilha_jogo.py`, com banco falso:
  - funções puras: limites de sequência e teto; difícil pelas duas fontes e nos limites de 5 e 20; faixa; falta para
    subir; as 6 conquistas;
  - rotas: com e sem modo jogo; `/posicao` dá 404 sem modo jogo; a lista vem com 2 jogadores;
  - varredura: nenhuma resposta do aluno traz nome, código `ALUNO_` ou uuid de outro aluno.
  - _Design: D9_
- [x] 7. Medição no banco local com dados sintéticos (40 alunos, quiz de 10 questões): `responder` com jogo e
  `/posicao` abaixo de 300 ms. A turma é apagada no fim.
  - _Requirements: 9.2_

## Entrega 2: tela do aluno (D5)

- [x] 8. Base em `web/features/edutrilha/pratica/jogo/`:
  - `mensagens.ts`: ~6 frases por situação, sem repetir seguido;
  - `useMovimento.ts` (`prefers-reduced-motion`);
  - `som.ts`: Web Audio com 3 efeitos, desligado por padrão, guardado em `localStorage` `et_quiz_som`;
  - tipos novos em `api.ts` (`jogo` em `Resultado`, `posicao`, `modo_jogo`).
  - _Requirements: 2.2, 8.1, 8.2_
- [x] 9. `TrilhaDoQuiz.tsx`: estações por questão e o trenzinho, verde no acerto e cinza no erro. Substitui a barra de
  progresso quando há modo jogo.
  - _Design: D5_
- [x] 10. `Reacao.tsx` e `Confete.tsx`:
  - acerto: "+N" contando, a sequência e confete;
  - difícil: selo dourado com o percentual e a fonte ("da turma" ou "de quem já respondeu");
  - erro: frase de ânimo;
  - some em ~1,5 s ou com um toque;
  - o gabarito e a resolução continuam logo abaixo.
  - _Requirements: 2.1–2.3, 3.2, 3.3_
- [x] 11. `Ilustracoes.tsx`: trem, foguete, mapa, montanha e troféu em SVG com animação CSS, e a escolha pelo momento.
  - _Requirements: 4.2_
- [x] 12. `BarraDaTurma.tsx` e `Intervalo.tsx`:
  - a barra é SVG com pontinhos anônimos, e o ponto do aluno desliza do lugar anterior para o novo;
  - a frase de faixa ou de "faltam N acertos", com "N já jogaram";
  - o intervalo aparece depois das questões 3, 6, 9… e da metade, nunca depois da última, e fecha com "Continuar".
  - _Requirements: 4.1–4.3, 5.1–5.4_
- [x] 13. `Celebracao.tsx`: troféu, pontos contando, acertos de M, maior sequência, posição e conquistas entrando uma
  a uma; depois, "Rever as questões" (a lista de hoje).
  - _Requirements: 6.1–6.3_
- [x] 14. Ligar tudo em `QuizDoAluno.tsx`:
  - o botão de som no cabeçalho;
  - "reduzir movimento" sem confete, deslize nem contagem;
  - o cartão do quiz na lista ganha os pontos quando há modo jogo.
  - _Requirements: 8.1–8.4_
- [x] 15. vitest `tests/edutrilha-jogo.spec.tsx`:
  - reação de acerto, difícil e erro;
  - o intervalo aparece na 3ª e na metade, e não na última;
  - a barra destaca o aluno;
  - "reduzir movimento" sem confete;
  - o som começa desligado;
  - a celebração mostra as conquistas;
  - o quiz sem modo jogo fica igual.
  - _Design: D9_

## Entrega 3: professor (D6)

- [x] 16. Criação: caixa "Modo jogo" marcada em `NovoQuiz` e `PedidoQuiz.modo_jogo`. O modo não muda depois da
  primeira resposta.
  - _Requirements: 7.1_
- [x] 17. Página do quiz: colunas Pontos e Maior sequência, ícones das conquistas e ordem por pontos (`_visao_do_quiz`).
  - _Requirements: 7.2_
- [x] 18. Pódio:
  - `GET /pratica/quizzes/{id}/podio`, só do professor, no alcance;
  - página `/turma/[id]/quiz/[quiz]/podio` em tela cheia, com 3º, 2º e 1º entrando, nome, pontos e troféu;
  - botão "Pódio" na página do quiz.

  Testes: o cookie do aluno dá 401 e fora do alcance dá 403.
  - _Requirements: 7.3_

## Fechamento

- [x] 19. A cada entrega: pytest (edutrilha), vitest (edutrilha), tsc e lint sem erro. A varredura do cookie do aluno
  continua verde.
- [ ] 20. Conferência local pelo Thiago: um quiz com modo jogo feito por 2 alunos em 2 navegadores (intervalo,
  posição, celebração, pódio), e um sem modo jogo.
- [x] 21. Registrar no `specs/docs/radar-de-escala.md` a soma da posição com cache de 10 s.
- [x] 22. (27/12: feito; deploy sha-67cf1b9) Commits por entrega, com ok. DDL em produção à parte, com ok.
