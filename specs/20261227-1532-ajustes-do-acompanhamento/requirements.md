# Requirements: Ajustes do acompanhamento (EduTrilha na página do aluno, prática recolhível, descritor com detalhe)

Status: v1 aprovada em 27/12/2026, com as recomendações: (1a) estações primeiro e a prática fechada; (2) a última
avaliação de cada componente; (3) sinal quando errou na avaliação e não praticou ou pratica abaixo de 50%. Ajusta o
[acompanhamento da prática](../20261227-0954-acompanhamento-da-pratica/requirements.md) e o
[quiz gamificado](../20261227-1343-quiz-gamificado/requirements.md).

## Introdução

O Thiago conferiu as telas em 27/12 e pediu três ajustes:

1. **A página do aluno deve trazer também os dados do EduTrilha.** Hoje ela mostra só a prática no Tutor. O EduTrilha
   já entrega, por aluno e por avaliação (`tutor_leitura.estacao_resultados`):
   - a estação (faixa) e o nível;
   - a proficiência e os acertos;
   - os acertos por nível;
   - os **acertos por descritor**.

   Na turma de demonstração local são 30 alunos com uma avaliação de LP e uma de MT (3º ciclo).
2. **Os blocos da prática devem poder ser recolhidos.** Na página da turma, a Prática dos alunos e o Acompanhamento
   ficam acima das **estações**, que são o foco da trilha, e empurram as estações para baixo.
3. **O descritor que aparece só como sigla deve abrir um detalhe ao clicar.** Hoje "D28" aparece sem dizer o que é.
   Ao clicar, deve abrir um modal com o que o descritor avalia e o acerto naquele contexto.

**Tudo sem IA:** só leitura e exibição. Os dados do aluno no EduTrilha continuam só na tela do professor; nada vai ao
modelo.

## Requisitos

### R1. A página do aluno mostra o EduTrilha ao lado da prática

**User story:** como professor, quero ver na mesma página o que o aluno mostrou nas avaliações do EduTrilha e o que ele
faz na prática, para saber se a prática está indo no ponto certo.

1. A página do aluno DEVE ter um bloco **"No EduTrilha"**, por componente, com:
   - a estação atual (nome da faixa) e o nível;
   - a proficiência;
   - os acertos da última avaliação ("20 de 26");
   - o nome da avaliação e a data em que foi publicada.
2. Com mais de uma avaliação no componente, DEVE mostrar a evolução da proficiência e da estação por avaliação (linha ou
   barras, com o número escrito).
3. O acerto por descritor DEVE juntar as duas fontes numa tabela por componente:
   - descritor (com o detalhe da R3);
   - acerto na última avaliação do EduTrilha ("1 de 2");
   - acerto na prática (de primeira);
   - um sinal quando o aluno errou o descritor na avaliação e ainda não praticou, ou pratica com pouco acerto: é ali que
     o professor deve olhar.
4. Resultado de **demonstração** DEVE aparecer marcado como tal.
5. Sem avaliação no EduTrilha, o bloco DEVE dizer isso em linguagem simples, e o resto da página continua.
6. A leitura DEVE vir só de `tutor_leitura.*` (o que o Tutor já pode ler) e só para aluno da turma do alcance do
   professor, como hoje.

### R2. Prática e acompanhamento recolhíveis na página da turma

**User story:** como professor, quero ver as estações da turma logo de cara e abrir a prática só quando precisar.

1. Os blocos "Prática dos alunos" e "Acompanhamento" DEVEM ficar num só grupo **"Prática no Tutor"**, que pode ser aberto
   e fechado.
2. Fechado, o grupo DEVE mostrar uma linha de resumo:
   - o status ("Pronta para os alunos" ou "Falta configurar");
   - os quizzes abertos;
   - as respostas dos últimos 7 dias.
3. A escolha (aberto ou fechado) DEVE ficar guardada no navegador do professor.
4. Ao chegar pelo banco de questões com "Montar quiz" (`?novo_quiz=1`), o grupo DEVE abrir sozinho.
5. Ver ponto 1 para decidir: o grupo começa fechado, e as estações ficam onde estão ou sobem para antes dele.

### R3. Descritor com detalhe ao clicar

**User story:** como professor, quero saber o que um descritor avalia e como a turma ou o aluno está nele, sem sair da
tela.

1. Toda sigla de descritor nas telas do acompanhamento DEVE ser clicável e abrir um modal:
   - visão geral;
   - questões;
   - página do aluno;
   - página do quiz;
   - banco de questões.
2. O modal DEVE mostrar:
   - o código, o componente e a **descrição** do descritor (de `tutor_leitura.descritores`);
   - o acerto **no contexto** da tela: na turma, no aluno ou no quiz, com "N de M" e a cor da faixa de acerto;
   - na página do aluno, também o acerto na última avaliação do EduTrilha;
   - quantas questões do banco existem para o descritor, com o atalho "Ver no banco de questões".
3. O modal DEVE fechar com Esc, com o clique fora e com o botão "Fechar", e ser acessível pelo teclado.
4. Onde houver espaço (tabelas largas), a descrição curta PODE aparecer também ao passar o mouse.

### R4. Prazo do quiz fácil de escolher (pedido de 27/12, na aprovação do design)

**User story:** como professor, quero dar o prazo do quiz com um clique e, se precisar, escolher uma data no calendário.

1. Na criação do quiz, o prazo DEVE vir com **1 dia** já escolhido.
2. DEVE haver um atalho de um clique para **1 semana**.
3. DEVE haver **"Outra data"**, com um calendário para escolher o dia. O quiz fecha no fim desse dia (23h59 no horário
   do professor).
4. A tela DEVE mostrar por escrito quando o quiz fecha ("Fecha em sex., 03/01, às 23h59"). O prazo NÃO PODE ser antes
   da abertura.

### R5. Liberar vários assuntos de uma vez na prática (pedido de 27/12, na revisão das tarefas)

**User story:** como professor, quero marcar vários assuntos e liberar todos de uma vez para a prática.

1. Em "Liberar as questões", o professor DEVE poder marcar **vários** assuntos do componente (a mesma lista do quiz,
   com quantas questões cada um tem) e liberar todos num só clique ("Liberar 3 assuntos").
2. Continua havendo "Todos os assuntos" do componente e a opção "por estação".
3. Assunto que já está liberado DEVE aparecer marcado como tal e não ser liberado de novo.
4. Cada assunto continua sendo uma liberação própria, que pode ser retirada sozinha.

### R6. Link e QR Code do quiz (pedido de 27/12, antes de começar)

**User story:** como professor, quero projetar um QR Code ou mandar um link no grupo da turma que leve o aluno direto ao
quiz.

1. A página do quiz DEVE ter **"Link e QR Code"**, com o link para copiar e o QR grande, para projetar ou imprimir.
2. O link DEVE levar o aluno à entrada já com o código da turma preenchido; ele só escolhe o nome e cai **direto no
   quiz**. Se já estiver com a sessão aberta no aparelho, vai direto ao quiz.
3. O link NÃO DEVE carregar nada do aluno: só o código da turma (que a turma já recebe) e o id do quiz.
4. Sem código ativo na turma, a tela DEVE dizer que é preciso gerar o código primeiro (passo 1 da Prática dos alunos).
5. Quiz agendado ou encerrado: o link funciona, e o aluno vê "ainda não abriu" ou o resultado, como no cartão.

### R7. Ranking do quiz: compartilhar e, se o professor quiser, mostrar aos alunos (pedido de 27/12, durante a entrega 1)

**User story:** como professor, quero projetar o ranking do quiz para a turma e escolher se os alunos podem ver o
ranking no próprio aparelho.

1. A página do quiz DEVE ter **"Ranking em tela cheia"**: todos os alunos que jogaram, em ordem de pontos, com nome,
   pontos e acertos, para projetar. É a evolução do pódio de hoje (o pódio fica no alto da mesma tela).
2. Na criação do quiz, e depois na página do quiz, DEVE haver a configuração **"Os alunos veem o ranking quando o quiz
   fechar"**. Vem desligada.
3. Com ela ligada e o quiz **fechado** (prazo passado ou encerrado), o aluno DEVE ver, no resultado do quiz:
   - os **5 primeiros**, com primeiro nome e inicial do sobrenome ("Ana S."), e os pontos;
   - a **própria posição** ("Você ficou em 12º de 28").

   Quem está abaixo dos 5 primeiros não aparece para a turma.
4. Com o quiz aberto, ou com a configuração desligada, o aluno continua vendo só a posição anônima (spec
   20261227-1343).
5. Só vale para quiz com modo jogo. O nome completo nunca vai para a tela do aluno.

## Fora do escopo

- Gravar ou mudar qualquer dado no EduTrilha.
- Dados do aluno no EduTrilha na tela do aluno (a prática do aluno continua sem eles).
- O mesmo detalhe de descritor no chat ou no parceiro.

## Pontos para o Thiago decidir

1. **Ordem na página da turma.**
   - (a) As estações sobem para logo depois dos números da turma; a "Prática no Tutor" vem depois, **fechada** por
     padrão. **Recomendado**: o foco da trilha aparece primeiro.
   - (b) A ordem fica como está, só com a prática fechada por padrão.
2. **O que conta como "última avaliação"** no cruzamento por descritor (R1.3): a avaliação mais recente publicada de
   cada componente (**recomendado**), ou a soma de todas as avaliações do ano.
3. **O sinal de atenção** (R1.3): aparece quando o aluno errou o descritor na avaliação **e** ainda não praticou, ou
   praticou com acerto abaixo de 50% (**recomendado**). A alternativa é só mostrar os números, sem sinal.
