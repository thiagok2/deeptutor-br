# Implementation Plan: contexto da conversa (turmas e estações em widgets)

> Status em 11/12/2026: **aprovado; em implementação** na branch `custom/contexto-da-conversa`. Tarefas 0 a 3 e 7 (página da turma) prontas; tarefa 4 (tela) pronta, menos 4.5 (marcador de troca de contexto no histórico, opcional: precisaria guardar a seleção por mensagem). Python: 61 testes do contexto; web: 25 testes novos; testados também contra o banco de desenvolvimento. Falta: 5.2, 6. Nada foi commitado.
> **Views (pedido 14):** o Thiago aplicou `views_estacao.sql` em 11/12/2026 (confirmar em qual banco na tarefa 0.3). Produção depende da equipe do EduTrilha aplicar o mesmo SQL.
> Referências: `requirements.md` v3 (R = requisito), `design.md` v2 (§ = seção, P = propriedade).

## Overview

Primeiro o **bloco puro e a trava de privacidade** (a parte arriscada, sem rede e sem tela), depois a leitura da avaliação, depois a ligação no servidor, depois a tela. Nenhum dado de aluno chega ao modelo antes de P2 a P2d estarem testadas. Sem interruptor (decisão de 11/12/2026): o recurso é do perfil Docente; teste local primeiro.

## Tasks

- [ ] 0. Preparação
  - [x] 0.1 Branch `custom/contexto-da-conversa`; rodar os testes de partida (Python e web) e anotar o que já falha
  - [x] 0.2 Achar no código do upstream (a) qual campo do payload chega ao prompt de sistema e (b) se o `TurnRequest` aceita `edutrilha_contexto` ou o rejeita; registrado no design §3.1: entrada por `config.edutrilha_contexto`, saída pelo espaço `learner_profile_prompt` (bloco de runtime do upstream) (R1.2, R5.4)
  - [x] 0.3 Conferir em qual banco as views foram aplicadas; `SELECT count(*), count(proficiencia) FROM tutor_leitura.estacao_resultados` e `descritores` com o papel `tutor_app`; confirmar que `SELECT` em `trilhas.resultados` dá "permission denied" (pedido 14). **Feito em 11/12/2026:** as views existem (480 linhas, 464 com resultado, 240 alunos; 200 descritores), conferidas com o acesso de leitura do MCP. **Pendente só:** conferir com o papel `tutor_app` quando a conexão dele existir (a leitura do Tutor já foi testada com o usuário de desenvolvimento)
  - [x] 0.4 Marcar o pedido 14 como "aplicado em desenvolvimento" no documento de pedidos

- [ ] 1. Modelo e bloco puro (sem rede) — `deeptutor/edutrilha/contexto/`
  - [x] 1.1 `selecao.py`: `Selecao(turma_id, componente, faixa)` com validação estrita (UUID, códigos curtos); estação sem turma é descartada (R4.3, P3)
  - [x] 1.2 `modelos.py`: `DadosDaEstacao` (grupo, próxima estação, alunos com proficiência, nível, acertos, itens, descritores com taxa; descritores do grupo) e a lista permitida de campos (design §6)
  - [x] 1.3 `codigos.py`: identificador `ALUNO_` + hash do id, estável por aluno (R6.5, P9)
  - [x] 1.4 `bloco.py`: `montar_bloco(ficha, selecao, dados)`: implícito, turma (distribuição), estação (descritores frágeis do grupo e linha por aluno), instrução de uso (R1, R5, R6.1 a R6.2)
  - [x] 1.5 Regras de §2: descritor frágil do aluno (< 50%), do grupo (5 menores, mínimo 2 alunos), próxima estação (mesmo componente, complexidade acima), aluno sem resultado contado e omitido (R6.7, P6, P2d)
  - [x] 1.6 Orçamento: 800 sem estação, 3.000 com estação; corte pelos alunos de menor proficiência e resumo do resto (R5.3, P5)
  - [x] 1.7 Testes P2, P2b, P2d, P5, P6, P9 com Ficha e avaliação sintéticas: sem nome, `estudante_id`, CPF, e-mail, telefone ou nome do professor; sem linha por aluno sem estação; estação com 40 alunos; faixa sem nível; `acertos_por_descritor` vazio; demonstração marcada (R6.8, R6.10)

- [ ] 2. Leitura da avaliação — `avaliacao.py`
  - [x] 2.1 `ler_estacao(turma_id, componente, faixa)`: consulta às views `tutor_leitura.estacao_resultados` e `descritores`, mesma conexão e papel da Ficha; cache de 10 min; erro ou ausência = `None` (R6.4, P4)
  - [x] 2.2 Conferir que a turma pertence à Ficha do professor antes de consultar; turma alheia é ignorada sem consulta (R6.4, P2c)
  - [x] 2.3 Teste contra o banco de desenvolvimento (somente leitura) e com fonte falsa; teste de que a consulta só roda com estação selecionada (P7)

- [ ] 3. Ligação no servidor
  - [x] 3.1 `ligacao.aplicar` (valida a seleção e guarda só ids em `edutrilha_selecao`) e `ligacao.juntar` (monta o texto na hora, no executor, fora da thread do loop, e não o grava com o turno); falha aberta (R1.3, P1, P4)
  - [x] 3.2 Chamada protegida em `apply_learning_policy` (`learning_access.py`), no padrão da cota; uma linha em `request_preparer.py` retirando `edutrilha_contexto` de `raw_config`; uma chamada em `executor.py` juntando o bloco a `learner_profile_prompt` (design §3.1 e §5)
  - [x] 3.3 ~~Interruptor~~ **Retirado em 11/12/2026** (o recurso é da natureza da aplicação): só o perfil Docente recebe o contexto (`ligacao.e_docente`) (R7.2, P8)
  - [x] 3.4 Rotas de leitura: `GET /contexto/estacao` (resumo do grupo, sem alunos) e `GET /contexto/alunos` (código ↔ nome, só para a tela; nomes da view do pedido 6, e sem eles a tela mostra o código)
  - [x] 3.5 Registrar a rota em `modules/manifests/server.json` e regerar `router_index.json` com o script
  - [x] 3.6 Testes: bloco não depende de outro campo do payload (P1); conta que não é Docente tem o turno idêntico ao de hoje (P8); teste que falha se um sync apagar a chamada em `apply_learning_policy`; o bloco não aparece como mensagem do professor (R1.2)
  - [x] 3.7 Cota: confirmar que o bloco entra na conta de tokens como qualquer mensagem (R7.1). Confirmado: a cota mede os tokens reais das chamadas ao modelo (registro de uso), então o bloco entra como qualquer parte do prompt; a pré-checagem de mensagem grande olha só o texto do professor

- [ ] 4. Tela — `web/features/edutrilha/contexto/`
  - [x] 4.1 `useSelecao.ts`: estado `{turma?, estacao?}` em memória e `sessionStorage`; trocar a turma limpa a estação (R4.3)
  - [x] 4.2 `WidgetsDeTurma.tsx` (topo): nome, etapa/ano, componente, total de alunos, marca de demonstração; agrupar por escola e recolher depois de 6 (R2)
  - [x] 4.3 `WidgetsDeEstacao.tsx` (abaixo, só com turma): só as estações da turma, sem a faixa "Sem resultado"; nome, componente, N alunos, próxima, 2 ou 3 descritores frágeis do grupo; metáfora de estações, sem "fio" nem "nível" (R3)
  - [x] 4.4 `SeloDeContexto.tsx`: "Conversando sobre: 7º A · Matemática · estação Básico" com "x"; trocar ou remover vale na próxima mensagem (R4.1 a R4.5)
  - [ ] 4.5 **(opcional, não bloqueia)** Marcador discreto de troca de contexto no histórico, gravado junto com a mensagem, só para leitura (decisão 3)
  - [x] 4.6 Envio: acrescentar `edutrilha_contexto` (só ids) ao turno
  - [x] 4.7 Troca do identificador por nome na exibição das respostas (`nomes.ts` + uma linha no `MarkdownRenderer`); identificador desconhecido fica como código; o texto guardado e o enviado seguem com o identificador (R6.5)
  - [x] 4.8 Atalhos Explicar/Planejar/Praticar partindo da seleção (com estação, turma ou nenhuma); `SaudacaoDoProfessor` sem usar `ESTACOES_EXEMPLO` quando houver seleção (R4.6)
  - [x] 4.9 `contexto: boolean` em `ListaDeLiberacao` (`home-guiada.ts`), verdadeiro só para DOCENTE; sem turmas, a Home é a de hoje; aviso discreto quando a Ficha for a cópia de reserva (R2.3, R5.6, R7.3)
  - [x] 4.10 Textos em `web/overlays/pt-BR.json`
  - [x] 4.11 Testes (`web/tests/edutrilha-contexto.spec.tsx`): turma antes de estação; trocar turma limpa a estação; só estações da turma; selo e remoção; Home sem turmas igual à de hoje; envio só com ids; marcador; nenhuma chamada ao modelo ao navegar (P7)
  - [x] 4.12 Montar os componentes em `ChatWorkspace.tsx` e o envio no ponto do composer (design §5), com teste de que a ligação existe

- [ ] 5. Documentação
  - [x] 5.1 Registrar cada arquivo do upstream tocado em `specs/docs/como-estender-o-fork.md`, com o teste que o protege
  - [ ] 5.2 Atualizar o status deste `tasks.md` e as memórias do projeto

- [ ] 6. Conferência e publicação
  - [ ] 6.1 Rodar todos os testes (Python e web), lint e build
  - [~] 6.2 **Feito o ensaio do servidor com dados reais (11/12/2026, professora de demonstração):** bloco de 2.150 caracteres, 12 identificadores resolvidos em nome, nenhum nome no texto do modelo, página da turma sem `estudante_id`; achou e corrigiu o nome da escola da turma. **Falta o ensaio no navegador** (entrar como docente, escolher turma e estação, abrir a página). Ensaio local com conta de professor de demonstração: entrar como docente de demonstração, escolher turma, escolher estação, conferir o bloco enviado (log local, sem gravar nomes), trocar contexto, remover, desligar
  - [ ] 6.3 **Parar e pedir confirmação do Thiago** antes de commitar
  - [ ] 6.4 Para produção: as views dos pedidos 14 e 15 **já estão aplicadas** (o banco de desenvolvimento e o de produção são o mesmo, 11/12/2026); publicar e conferir com uma conta real de docente

- [ ] 7. Página da turma (R8, design §10)
  - [x] 7.1 `contexto/consultas.py`: `turma_detalhes`, `turma_estudantes`, `estacao_objetivos`, `turma_periodos`, e o filtro por turma de `estacao_resultados`; `views_turma.sql` gerado das mesmas consultas, com teste de sincronia e de "sem dado pessoal"; pedido 15 no documento de pedidos (e o pedido 6 passa a ser atendido por ele)
  - [x] 7.2 `contexto/turma.py`: `montar_pagina` (pura) e `ler_turma`; nome social, ordem sem acento, aluno sem resultado, parte faltando (P11, P12, P13)
  - [x] 7.3 Rota `GET /contexto/turma/{id}` com acesso só à turma da própria Ficha; `GET /contexto/alunos` devolve `nomes` (P10)
  - [x] 7.4 `rotulo_ano` único (Python e web), corrigindo a duplicação "5º anoº ano" em `bloco.py`, `modelo.ts`, `SaudacaoDoProfessor` e `FichaPage`
  - [x] 7.5 `TurmaPage` e a rota `/turma/[id]`; "Detalhes" no widget da turma
  - [x] 7.6 Troca de identificador por nome no chat (R8.10): `GET /contexto/nomes` e `useNomesDosAlunos`. **Resolvido pela proposta do Thiago (11/12/2026):** o identificador do aluno passou a ser estável e único (hash do id), e não um código por estação; a troca não precisa da seleção de cada mensagem
  - [x] 7.7 Testes (Python e web), conferência contra o banco de desenvolvimento e documentação do que for tocado no upstream

## Dependências

0 → 1 → 2 → 3 → 4 → 5 → 6. A tarefa 1 pode andar sem banco; a 2 precisa das views (0.3); a 4 pode começar em paralelo à 3 usando uma resposta falsa. Produção só com o pedido 14 aplicado lá.
