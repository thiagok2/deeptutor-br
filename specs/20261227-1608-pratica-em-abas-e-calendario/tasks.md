# Tasks: Prática em abas, atalho da Home e atividades no calendário

v1 (27/12/2026). Requirements e design aprovados em 27/12, com as recomendações. As tarefas aguardam ok.

Status (27/12): entregas 1 e 2 feitas (1–12, com o R5 do tooltip). Falta a conferência (13) e os commits (14). Desvio do D1: a página da turma lê `turma.pratica`
nos próprios dados, e não no resumo, para não esperar outro pedido antes das abas. Nada commitado.

## Regras de caminho

- **Só código do fork:**
  - `deeptutor/edutrilha/pratica/`;
  - `web/features/edutrilha/pratica/`;
  - `web/features/edutrilha/contexto/` (TurmaPage e ContextoDaConversa já são do fork).

  Nenhum arquivo do upstream. O calendário é usado por import (`get_calendar_store`, `EventInput`,
  `EventPatchRequest`, `CreateCalendar`), atrás de um adaptador.
- **Sem DDL novo.** O mapa vai em `tutor.pratica_eventos`, que vem de `pratica_ddl.sql` (spec 20261227-0037). Essa DDL
  ainda é só local e vai a produção junto com a prática, com ok.
- **Sem IA e sem nome de aluno** no calendário.
- **Teste local:** nunca chamar `codigos.gerar` na turma de demonstração.
- **Entrega a entrega:** testes verdes, conferência na tela e commit com ok do Thiago (mensagem curta, sem atribuição).

## Entrega 1: abas na turma, atalho da Home e correção das pílulas (D1, D2, D4)

- [x] 1. `repositorio.tem_pratica(turma)` com `ANOS_COM_PRATICA = ("9",)`, no lugar de `e_nono_ano`, nas 5 chamadas.
  - O resumo ganha `tem_pratica`, e `nono_ano` fica junto por compatibilidade.
  - A turma do contexto da Home ganha `pratica`.
  - pytest: "9º ano", "9º Ano A" e "7º ano", e um ano novo na lista passa a valer.
  - A tela não testa mais o ano com `/9/`.
  - _Requirements: 1.4, 2.3; Design: D1_
- [x] 2. `Acompanhamento` passa a receber `ver` e `aoTrocar(ver)` por props, em vez de guardar a sub-aba no próprio
  estado. Valor desconhecido vira `geral`. Ajustar os testes que abrem as sub-abas.
  - _Requirements: 1.6; Design: D1_
- [x] 3. `TurmaPage.tsx`:
  - as abas "Estações e alunos" e "Prática no Tutor" logo depois do `<header>`, com `tablist`, `tab`, `tabpanel` e as
    setas;
  - `aba` e `ver` lidos do endereço e escritos com `router.replace(…, { scroll: false })`;
  - `novo_quiz=1` abre a prática, a sub-aba Quizzes e o formulário;
  - o chip do resumo, vindo de `professor.resumo`;
  - turma sem prática (`tem_pratica` falso): sem abas e sem a prática;
  - os painéis são montados só quando a aba está aberta.
  - _Requirements: 1.1–1.4, 1.6, 1.7; Design: D1_
- [x] 4. Remover `PraticaNoTutor.tsx` e os testes dele (R1.5). Mover para a TurmaPage o que ainda vale do resumo, que
  é só o chip.
  - _Requirements: 1.5_
- [x] 5. `ContextoDaConversa.tsx`: o link "🎯 Quizzes da turma" na linha da turma escolhida, só com `turma.pratica`, para
  `/turma/{id}?aba=pratica&ver=quizzes`.
  - _Requirements: 2.1–2.4; Design: D2_
- [x] 6. `PraticaDaTurma`: com "todos os assuntos" liberado, as pílulas aparecem com ✓ e desabilitadas, e a frase do
  R4.2 fica no lugar do botão.
  - _Requirements: 4.1, 4.2; Design: D4_
- [x] 7. vitest:
  - abas e endereço (ler e escrever `aba` e `ver`);
  - `novo_quiz=1`;
  - turma sem prática;
  - o chip;
  - o link da Home, que aparece só na turma com prática;
  - as pílulas com "todos" liberado.

  Rodar a suíte da edutrilha, o tsc e o lint.
  - _Requirements: R1, R2, R4_

- [x] 7b. R5, tooltip das siglas:
  - `SiglaDoDescritor` e `OpcaoDoDescritor`;
  - `descricao_do_descritor` na questão do aluno (`publica`) e no resultado do quiz;
  - aplicar no cartão da questão, no resultado do quiz, nas liberações, na lista de quizzes, na questão aberta e no
    filtro do banco;
  - vitest.
  - _Requirements: 5.1–5.4_

## Entrega 2: atividades no calendário (D3)

- [x] 8. `pratica/calendario_do_professor.py`:
  - o mapa (`ler`, `gravar`, `marcar_apagado` em `tutor.pratica_eventos`);
  - `_calendario()`, que cria o calendário "Prática no Tutor" ou o cria de novo se foi apagado;
  - `quiz_criado`, `quiz_mudou`, `quiz_apagado` e `liberado`;
  - tudo dentro de `try/except`, com `logger.warning` sem conteúdo.
  - _Requirements: 3.1–3.7; Design: D3_
- [x] 9. Ligar as funções em `api_professor.py`, depois da gravação no banco dar certo:
  - `criar_quiz`;
  - `encerrar` e `reabrir`, com o quiz relido;
  - `apagar`;
  - `liberar`, só quando algo foi liberado.
  - _Requirements: 3.2–3.4, 3.6, 3.8; Design: D3_
- [x] 10. pytest com o `CalendarStore` real num diretório temporário e o mapa falso em memória:
  - criar, encerrar, reabrir e apagar o quiz;
  - duas liberações no dia viram um evento;
  - evento apagado não volta;
  - calendário apagado é criado de novo;
  - o store com erro deixa a rota em 200;
  - nenhum nome de aluno;
  - o contrato com o upstream (as classes e os campos usados).
  - _Requirements: R3; Design: D6_
- [x] 11. Conferir no banco local (sem gerar código na turma de demonstração): criar um quiz de teste, ver no
  `/calendar` e apagá-lo. Anotar o limite "evento só no calendário de quem fez a ação" em
  `specs/docs/radar-de-escala.md`.
  - _Requirements: 3.1–3.5; Design: D3_

## Fechamento

- [x] 12. A cada entrega: pytest (edutrilha), vitest (edutrilha), tsc e lint sem erro.
- [ ] 13. Conferência local pelo Thiago na turma 9º Ano A:
  - as abas e o endereço;
  - o link da Home;
  - as pílulas;
  - o calendário depois de criar, encerrar e apagar um quiz e de liberar assuntos.
- [x] 14. (27/12: feito; deploy sha-67cf1b9) Commits por entrega, com ok. Esta spec depende da spec 20261227-1532, que ainda não foi commitada: o commit
  dela vem antes.
