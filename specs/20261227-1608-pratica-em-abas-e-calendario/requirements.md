# Requirements: Prática em abas, atalho da Home e atividades no calendário

Status: aprovada em 27/12/2026 com as recomendações. Ajusta a
[spec de ajustes do acompanhamento](../20261227-1532-ajustes-do-acompanhamento/requirements.md), ainda não commitada.

## Introdução

O Thiago conferiu a página da turma em 27/12 e pediu três coisas:

1. **A "Prática no Tutor" no topo da página da turma, em abas.** Hoje ela é um grupo recolhível no fim da página,
   depois das estações e dos alunos. O professor tem de rolar até lá e abrir o grupo.
2. **Na Home do professor, um atalho para os quizzes da turma.** Ao escolher a turma, deve haver um botão que leva
   direto à área do quiz, com a aba certa já aberta.
3. **Criar um quiz ou liberar a prática registra uma atividade no calendário do professor.**

Na conferência apareceu também um erro: com "Matemática: todos os assuntos" já liberado, as pílulas dos assuntos
continuam marcáveis, e o botão oferece "Liberar 23 assuntos", o que repete uma liberação que já existe.

**O que já existe e será reaproveitado:**
- o **calendário do DeepTutor** (`/calendar`), com um calendário por conta. O professor já o vê no menu, porque ele
  segue a superfície `chat`, a única liberada para o professor;
- a tabela de mapa `tutor.pratica_eventos` (conta, chave, dia, id do evento), criada pela
  [spec da prática do aluno](../20261227-0037-pratica-do-aluno/design.md) (D11) e ainda sem uso. Não há DDL novo.

**Tudo sem IA.** No calendário não vai nome de aluno.

## Requisitos

### R1. A página da turma em duas abas

**User story:** como professor, quero chegar à prática da turma sem rolar a página, sem perder de vista que as estações
são o foco da trilha.

1. Logo abaixo do cabeçalho da turma DEVE haver duas abas:
   - **"Estações e alunos"**: escola e período, estações e alunos, como hoje;
   - **"Prática no Tutor"**: a prática dos alunos (código, liberação, endereço) e o acompanhamento (visão geral,
     quizzes, questões).
2. A aba aberta DEVE ficar no endereço (`?aba=pratica`), para que o link e o botão voltar do navegador funcionem.
   Sem `?aba`, abre "Estações e alunos".
3. O rótulo da aba "Prática no Tutor" DEVE trazer um resumo curto, quando houver: "1 quiz aberto" ou "pronta".
4. A aba "Prática no Tutor" DEVE aparecer só nas turmas de 9º ano, que são as que têm questões no banco. Nas outras
   turmas fica só o conteúdo de hoje, sem abas.
5. O grupo recolhível "Prática no Tutor" e a escolha de aberto/fechado guardada no navegador DEVEM sair, porque a aba
   os substitui.
6. Dentro do acompanhamento, a sub-aba (Visão geral, Quizzes, Questões) TAMBÉM DEVE ir para o endereço
   (`?aba=pratica&ver=quizzes`).
7. O link antigo `?novo_quiz=1` DEVE continuar funcionando: ele abre a aba "Prática no Tutor", a sub-aba Quizzes e o
   formulário de novo quiz.

### R2. Atalho da Home para os quizzes da turma

**User story:** como professor, quero ir da Home direto para os quizzes da turma escolhida.

1. Quando o professor escolhe uma turma de 9º ano na Home, a linha da turma escolhida (turma › estação) DEVE ganhar o
   botão **"🎯 Quizzes da turma"**.
2. O botão DEVE levar a `/turma/{id}?aba=pratica&ver=quizzes`.
3. Turma de outro ano NÃO DEVE mostrar o botão.
4. O botão NÃO DEVE gastar nada nem chamar o modelo: é só um link.

### R3. Atividades no calendário do professor

**User story:** como professor, quero ver no meu calendário quando abri a prática e quando cada quiz está valendo.

1. As atividades DEVEM ir para um calendário próprio, **"Prática no Tutor"**, na conta do professor. Ele é criado na
   primeira atividade, e o professor pode escondê-lo ou trocar a cor no próprio calendário.
2. **Quiz criado:** DEVE virar um evento com hora, da abertura até o prazo:
   - título "Quiz: {nome} · {turma}";
   - nas notas, o componente, o número de questões e o link para a página do quiz.
3. O evento do quiz DEVE acompanhar o quiz:
   - encerrar antes do prazo encurta o evento até a hora do encerramento;
   - reabrir estende o evento até o novo prazo;
   - apagar o quiz apaga o evento.
4. **Prática liberada:** liberar assuntos DEVE registrar um evento de dia inteiro, "Prática liberada · {turma}", com os
   assuntos nas notas ("Matemática: D28, D30" ou "Matemática: todos os assuntos").
   - Várias liberações da mesma turma no mesmo dia juntam-se num só evento, e as notas vão acumulando os assuntos.
5. Se o professor apagou o evento no calendário, o Tutor NÃO DEVE recriá-lo.
6. Uma falha no calendário NUNCA DEVE impedir a criação do quiz nem a liberação: ela só fica no log.
7. Nenhum nome ou código de aluno vai para o calendário.
8. Só as ações do professor entram no calendário. A resposta do aluno não registra nada (o calendário agrupado por
   respostas, do D11 da spec da prática do aluno, continua fora).

### R4. Correção: assuntos quando "todos os assuntos" já está liberado

1. Com "todos os assuntos" liberado no componente, as pílulas DEVEM aparecer como incluídas (✓) e sem marcar, e o
   botão "Liberar N assuntos" NÃO DEVE aparecer.
2. No lugar dele, uma frase DEVE explicar: "Todos os assuntos já estão liberados. Para liberar só alguns, retire
   'todos os assuntos' acima."

### R5. Tooltip com a descrição em toda sigla de descritor

Pedido do Thiago em 27/12, durante a entrega 1: "sempre que aparecer o código dos descritores apenas, ter um tooltip
com a descrição".

1. Onde a sigla aparece sozinha (por exemplo "D28"), passar o mouse ou focar pelo teclado DEVE mostrar a descrição
   oficial do descritor.
2. Vale para o professor e para o aluno:
   - no cartão da questão e no resultado do quiz;
   - nas liberações e na lista de quizzes;
   - na questão aberta do banco e no filtro de descritores.
3. No aluno, a descrição DEVE vir do servidor junto com a questão, nunca da rota do professor.
4. Onde a sigla já abre o modal do descritor, o comportamento continua o mesmo.

## Pontos que pedem ok

1. **A aba padrão é "Estações e alunos"**, e não a última que o professor abriu. Assim a página sempre começa pelo
   foco da trilha. Recomendo esta.
2. **A aba "Prática no Tutor" só nas turmas de 9º ano** (R1.4). Recomendo esta, porque nas outras turmas a aba ficaria
   vazia.
3. **"Abrir a prática" é liberar assuntos** (R3.4). Gerar ou trocar o código não vai ao calendário. Recomendo esta,
   porque o código dura 30 dias e não marca um momento da aula.
4. **O quiz ocupa o calendário da abertura ao prazo** (R3.2). Com o prazo de 1 semana, ele vira uma faixa de 7 dias.
   A outra opção é um evento curto só na abertura, mais um no prazo. Recomendo a faixa, porque mostra o quiz valendo.
5. **Sem lembrete** nos eventos. Recomendo esta por ora.
