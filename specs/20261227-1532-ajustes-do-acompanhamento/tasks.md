# Tasks: Ajustes do acompanhamento

v1 (27/12/2026). Requirements e design aprovados em 27/12. O prazo do quiz (R4, D7) entrou na aprovação do design. As
tarefas aguardam ok.

Status (27/12): entregas 1–5 feitas (1–22). ajustes_ddl.sql só no banco local. Falta a conferência (23) e os commits (24). Nada commitado.

## Regras de caminho

- **Só código do fork:** `deeptutor/edutrilha/pratica/`, `web/features/edutrilha/pratica/` e
  `web/features/edutrilha/contexto/TurmaPage.tsx` (que já é do fork). Nenhum arquivo do upstream; os prefixos de rota
  já estão no `server.json`.
- **Sem IA.** O EduTrilha só é lido por `tutor_leitura.*`. A única DDL é a da entrega 5 (local; produção com ok, antes
  do deploy).
- **Teste local:** nunca chamar `codigos.gerar` na turma de demonstração.
- **Entrega a entrega:** testes verdes, conferência na tela e commit com ok do Thiago (mensagem curta, sem atribuição).

## Entrega 1: prática recolhível, prazo do quiz e vários assuntos (D2, D7, D8)

- [x] 1. Rota `GET /turmas/{id}/resumo-da-pratica`, com `pronta`, `quizzes_abertos`, `respostas_7d` e `nono_ano`,
  dentro do alcance. Testes: as contagens, o 403 e o 401 com o cookie do aluno.
  - _Requirements: 2.2; Design: D2_
- [x] 2. `PraticaNoTutor.tsx`:
  - o cartão abre e fecha com `aria-expanded`;
  - fechado, mostra a linha de resumo e não monta a Prática nem o Acompanhamento;
  - a escolha fica em `localStorage` (`et_turma_pratica_aberta`) e começa fechada;
  - com `novo_quiz=1`, abre sozinho e não grava a escolha.
  - _Requirements: 2.1–2.4_
- [x] 3. `TurmaPage.tsx`: a ordem passa a ser números → Estações → Alunos → Prática no Tutor. Ajustar os testes da turma
  e da prática que dependem da ordem ou do bloco aberto.
  - _Requirements: 2.5 (ponto 1a)_
- [x] 4. Prazo do quiz em `NovoQuiz`:
  - pílulas **1 dia** (padrão), **1 semana** e **Outra data**;
  - "Outra data" mostra um `<input type="date">` com `min` na abertura e fecha às 23h59 locais;
  - a frase "Fecha em …";
  - o aviso, com o "Criar" desligado, se a data ficar antes da abertura;
  - o prazo acompanha a abertura nas opções relativas.

  Testes: o `fecha_em` enviado em cada opção e a recusa de data passada.
  - _Requirements: 4.1–4.4; Design: D7_

- [x] 5. Vários assuntos na liberação da prática:
  - a rota de liberação aceita `descritores` (lista), numa transação, pulando os já liberados;
  - em `PraticaDaTurma`, pílulas marcáveis com a contagem de questões, as já liberadas com ✓ e "Liberar N assuntos".

  Testes: a lista, os repetidos pulados, o `descritor` único de antes ainda vale, e a tela envia os marcados.
  - _Requirements: 5.1–5.4; Design: D8_

## Entrega 2: descritor com detalhe (D3)

- [x] 6. `repositorio.descritores(componente, ano)`: a leitura de `tutor_leitura.descritores`, com cache, movida de
  `api_aluno._nomes_dos_descritores`, que passa a usá-la.
  - _Design: D3_
- [x] 7. Rota `GET /descritores?componente=&ano=`, com código, descrição e questões no banco, e 403 sem turma. Testes:
  conteúdo, 403 e 401 com o cookie do aluno.
  - _Requirements: 3.2_
- [x] 8. `Descritores.tsx` (provedor e `useDescritor`, uma busca por componente e por página) e `Descritor.tsx`:
  - a sigla vira botão com `title`;
  - o modal com `<dialog>` mostra a descrição, o acerto do contexto, o acerto da avaliação (opcional) e as questões
    no banco com o atalho;
  - fecha com Esc, com o clique fora e com "Fechar", e devolve o foco.
  - _Requirements: 3.1–3.4_
- [x] 9. O banco de questões lê `?componente=&descritor=` da URL.
  - _Requirements: 3.2_
- [x] 10. Trocar as siglas, cada uma com o seu contexto:
  - Visão geral (turma no período);
  - Questões (turma no período);
  - Página do quiz (o quiz);
  - Página do aluno (o aluno; a avaliação entra na entrega 3);
  - Banco de questões (sem acerto).
  - _Requirements: 3.1_
- [x] 11. vitest: o modal abre com a descrição e o acerto, fecha com Esc, e o atalho tem o endereço filtrado; uma só
  busca para várias siglas do mesmo componente.
  - _Design: D5_

## Entrega 3: EduTrilha na página do aluno (D1)

- [x] 12. `repositorio.resultados_do_aluno(estudante_id)` e a montagem do bloco `edutrilha`:
  - a última avaliação por componente;
  - a evolução em ordem de data;
  - `por_descritor` da última.

  Se a leitura falhar, o bloco vem `null`. Entra na rota da página do aluno.
  - _Requirements: 1.1–1.6; Design: D1_
- [x] 13. pytest com banco falso:
  - a última por componente, a evolução e a marca de demonstração;
  - o bloco `null` na falha, sem 503;
  - aluno fora da turma continua 404.
  - _Design: D5_
- [x] 14. Bloco **"No EduTrilha"** na `PaginaDoAluno`:
  - estação com a cor da faixa, nível, proficiência, acertos, avaliação e data, e o selo de demonstração;
  - a linha de proficiência, com 2 ou mais avaliações;
  - a frase simples sem avaliação.
  - _Requirements: 1.1, 1.2, 1.4, 1.5_
- [x] 15. Tabela **"Avaliação × prática por descritor"**, que substitui a lista "Acerto por descritor":
  - as linhas são a união das duas fontes;
  - o sinal ⚠ com texto para leitor de tela;
  - a ordem: com sinal, erradas na avaliação, o resto;
  - a sigla abre o modal com os dois acertos.
  - _Requirements: 1.3; pontos 2 e 3_
- [x] 16. vitest: o bloco com e sem avaliação, a demonstração, a tabela com e sem o sinal, e a ordem das linhas.
  - _Design: D5_

## Entrega 4: link e QR Code do quiz (D9)

- [x] 17. Rota `GET /quizzes/{id}/qr.svg?origem=`:
  - monta o link com o código ativo e gera o SVG com `qrcode`;
  - recusa: `origem` inválida dá 400, turma sem código dá 409, sem o pacote dá 501, fora do alcance dá 403.

  Testes: cada recusa, o SVG com o link certo e o 401 com o cookie do aluno.
  - _Requirements: 6.1, 6.3, 6.4; Design: D9_
- [x] 18. Tela:
  - botão "🔗 Link e QR Code" na página do quiz, com o `<dialog>`, o QR, "Copiar" e "Abrir em tela cheia";
  - `EntrarAluno` lê `?codigo=&quiz=` e leva a `/aluno/pratica?quiz=`;
  - `PraticaDoAluno` abre o quiz pelo `?quiz=`, ou avisa e segue.

  vitest para os três.
  - _Requirements: 6.1–6.5_

## Entrega 5: ranking do quiz (D10)

- [x] 19. `ajustes_ddl.sql` (`ranking_para_alunos`), aplicado no banco local. `Quiz`, `criar` e `PedidoQuiz` passam a
  ter o campo. Nova rota `POST /quizzes/{id}/ranking`.
  - _Requirements: 7.2; Design: D10_
- [x] 20. Ranking:
  - `/podio` devolve o ranking completo, com desempate;
  - o `resultado` do aluno traz `ranking` (top 5 com `nome_curto`, `meu_lugar` e `jogaram`) só com modo jogo,
    configuração ligada e quiz encerrado.

  pytest: as três condições, o nome curto, nenhum id ou código, e o desempate.
  - _Requirements: 7.1, 7.3–7.5_
- [x] 21. Tela:
  - a caixa na criação e o interruptor na página do quiz;
  - "Ranking em tela cheia", com o pódio e a lista;
  - o cartão "Ranking da turma" na celebração e na revisão.

  vitest.
  - _Requirements: 7.1–7.4_

## Fechamento

- [x] 22. A cada entrega: pytest (edutrilha), vitest (edutrilha), tsc e lint sem erro. A varredura do cookie do aluno
  continua verde.
- [ ] 23. Conferência local pelo Thiago na turma de demonstração 9º Ano A:
  - a página da turma com a prática fechada e aberta;
  - criar um quiz com cada opção de prazo;
  - liberar vários assuntos de uma vez;
  - abrir o modal de um descritor em cada tela;
  - a página de um aluno com avaliação no EduTrilha;
  - abrir o quiz pelo QR no celular;
  - um quiz com ranking para os alunos, encerrado, visto como professor (tela cheia) e como aluno (top 5).
- [x] 24. (27/12: feito; deploy sha-67cf1b9) Commits por entrega, com ok.
