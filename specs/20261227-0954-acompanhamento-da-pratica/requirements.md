# Requirements: Acompanhamento da prática e banco de questões à vista

Status: v1 (27/12/2026), rascunho aguardando ok do Thiago. Continua a
[prática do aluno](../20261227-0037-pratica-do-aluno/requirements.md).

## Introdução

A prática do aluno já funciona: o aluno entra com o código da turma, resolve questões liberadas e vê a resolução. Cada
resposta fica em `tutor.pratica_tentativas`. O professor ainda não vê nada disso. Também não consegue ver as 1.856
questões que existem na plataforma.

Esta spec dá ao professor:

1. o **quiz da turma** (escolha do Thiago em 27/12): um conjunto de questões com nome e prazo, que a turma inteira faz e
   que serve de "sessão" para comparar e ver melhoria;
2. o acompanhamento do quiz, com aprofundamento por aluno;
3. a visão das questões (quais mais erram e mais acertam, quantas vezes caíram);
4. a visão geral da turma e a página de cada aluno, com o histórico agrupado por quiz;
5. o banco de questões à vista.

**Tudo sem IA:** só consulta, soma e exibição. Nada aqui chama modelo nem manda dado de aluno ao modelo.

## Glossário

- **Quiz:** conjunto fixo de questões que o professor monta para uma turma, com nome, abertura e prazo. Todos os alunos
  recebem as mesmas questões.
- **Prática livre:** o que já existe: o aluno resolve as questões liberadas, na ordem que o sistema escolhe.
- **Tentativa:** uma resposta do aluno a uma questão (já gravada hoje). Ganha a origem: prática livre ou um quiz.
- **Acerto na primeira:** a tentativa que conta para as estatísticas, a primeira do aluno naquela questão (no quiz: a
  única).
- **Distrator:** a alternativa errada mais marcada numa questão.
- **Alcance:** as turmas que o professor (ou o gestor no modo professor) já vê hoje.

## Requisitos

### R1. O professor monta um quiz para a turma

**User story:** como professor, quero passar um quiz para a turma, para todos fazerem as mesmas questões e eu comparar.

1. Na página da turma, o professor DEVE poder criar um quiz com: nome, componente, assuntos (um ou mais descritores, ou
   todos), quantidade de questões (de 5 a 30), abertura e prazo.
2. As questões DEVEM ser sorteadas na criação entre as do banco que atendem ao filtro, e ficar fixas. O professor DEVE
   poder ver a lista, trocar uma questão por outra do mesmo assunto e sortear de novo, enquanto nenhum aluno respondeu.
3. O professor DEVE poder criar o quiz também a partir de questões escolhidas no banco de questões (R7).
4. O professor DEVE poder encerrar o quiz antes do prazo e reabrir um quiz encerrado. Depois que um aluno respondeu, as
   questões NÃO DEVEM mudar.
5. A turma PODE ter mais de um quiz aberto ao mesmo tempo.
6. O quiz NÃO DEPENDE das liberações da prática livre: estar no quiz basta para o aluno ver a questão dentro dele.

### R2. O aluno faz o quiz

**User story:** como aluno, quero ver o quiz que o professor passou, fazer e saber como fui.

1. Na Prática, os quizzes abertos da turma DEVEM aparecer antes da prática livre, com nome, prazo e progresso ("3 de 10").
2. Cada questão do quiz DEVE ser respondida uma vez só. Depois de confirmar, o aluno vê se acertou, o gabarito e a
   resolução, como na prática livre.
3. O aluno DEVE poder sair e voltar enquanto o quiz está aberto, continuando de onde parou.
4. No fim, o aluno DEVE ver o resultado (acertos de N) e, por questão, se acertou.
5. Depois do prazo ou do encerramento, o quiz NÃO DEVE aceitar respostas. O aluno DEVE poder rever o que respondeu.
6. As respostas do quiz DEVEM entrar no histórico do aluno, marcadas com o quiz.

### R3. O professor acompanha um quiz e aprofunda por aluno

**User story:** como professor, quero ver como a turma foi num quiz e olhar cada aluno.

1. A visão do quiz DEVE mostrar: quantos alunos terminaram, começaram e não começaram; média de acerto; e a distribuição
   das notas (faixas de acerto).
2. Por questão do quiz: percentual de acerto, a alternativa mais marcada e quantos marcaram cada alternativa.
3. Por descritor do quiz: percentual de acerto da turma.
4. A lista de alunos com nota e situação (terminou, em andamento, não começou). Ao abrir um aluno, DEVE mostrar cada
   questão: a alternativa marcada, a certa e se acertou, com o enunciado e a resolução à mão.
5. O professor DEVE poder comparar os quizzes da turma lado a lado (média e participação por quiz, em ordem de data).

### R4. Visão das questões: o que mais erram e mais acertam

**User story:** como professor, quero saber quais questões a turma mais erra, para retomar o assunto.

1. Para a turma (e para o conjunto das turmas do alcance), por questão: quantas vezes caiu, quantos alunos responderam,
   percentual de acerto na primeira e o distrator.
2. A lista DEVE poder ser ordenada por "mais erradas" e "mais acertadas" e filtrada por componente, descritor, origem
   (prática livre, um quiz, todas) e período (padrão: últimos 30 dias).
3. Ao abrir uma questão: o enunciado completo, a figura, as alternativas com quantos marcaram cada uma, o gabarito e a
   resolução.
4. Questão com poucas respostas (menos de 5 alunos) DEVE vir marcada como "poucas respostas", para não tirar conclusão.

### R5. Visão geral do desempenho da turma

**User story:** como professor, quero ver numa olhada como a turma está na prática.

1. Nos últimos 30 dias (com outros períodos à escolha): alunos que praticaram e que não praticaram, questões respondidas
   e acerto na primeira, por componente.
2. Acerto por descritor, do mais fraco ao mais forte, e acerto por estação.
3. A evolução semanal do acerto (e por quiz, R3.5), para ver se a turma melhora.
4. A lista de alunos com: última prática, respondidas, acerto, e o link para a página do aluno.
5. Esta visão DEVE ficar na página da turma, no bloco da prática ou logo abaixo dele, sem tirar o passo a passo.

### R6. A página do aluno

**User story:** como professor, quero abrir um aluno e ver a trajetória dele na prática.

1. Cada aluno da turma DEVE ter uma página, aberta pela lista de alunos da turma e pelas visões R3 a R5.
2. A página DEVE mostrar: estação atual por componente, total respondido, acerto na primeira, e o acerto por componente e
   por descritor (forte e fraco).
3. O histórico DEVE vir agrupado por quiz (nota em cada quiz, em ordem de data) e, para a prática livre, por semana, para
   ver a melhoria.
4. O professor DEVE poder ver tudo o que o aluno respondeu: questão, alternativa marcada, a certa, data e origem.
5. A página NÃO DEVE mostrar CPF nem dado protegido. O nome aparece só nesta tela.

### R7. O banco de questões à vista (débito de hoje)

**User story:** como professor, quero ver as questões que existem na plataforma antes de liberar ou montar um quiz.

1. O professor DEVE poder navegar pelas questões do banco do Tutor (`tutor.questoes`, ativas) por componente, ano,
   descritor e nível, com busca por texto.
2. Cada questão DEVE abrir com texto-base, enunciado, figura, alternativas, gabarito e resolução.
3. A lista DEVE mostrar a origem (semente do EduTrilha ou variante do Tutor) e quantas questões há por descritor.
4. Com uso nas turmas do alcance, a questão DEVE mostrar quantas vezes caiu e o acerto (como em R4).
5. O professor DEVE poder marcar questões e montar um quiz com elas (R1.3), ou liberar o descritor para a prática livre.
6. O banco de questões é só leitura: editar e apagar questões ficam fora desta spec.

### R8. Sem IA, privacidade e alcance

1. Nenhuma visão desta spec DEVE chamar modelo de IA. Os números vêm de contagens no banco.
2. O professor DEVE ver só as turmas do seu alcance. O aluno DEVE ver só os próprios dados.
3. Nomes de alunos aparecem só nas telas do professor. Nada desta spec vai ao parceiro nem ao modelo. A consulta do
   parceiro à prática (spec anterior, R7) continua lá, por código `ALUNO_…`.
4. O banco de questões (R7) NÃO DEVE aparecer ao aluno: o aluno nunca vê gabarito antes de responder.

### R9. Escala e caminho do código

1. As visões DEVEM responder em menos de 500 ms para uma turma de 40 alunos com 30 dias de prática, e não pesar na prova
   de conceito de 100 alunos simultâneos.
2. Tudo no código do fork (`deeptutor/edutrilha/pratica/`, `web/features/edutrilha/pratica/`); tabelas novas no esquema
   `tutor`; nenhum arquivo do upstream além do registro de rotas, se precisar.
3. O DDL novo DEVE ser aplicado no banco local primeiro; em produção, só com ok.

## Fora desta spec

- Editar, apagar ou criar questões pela tela.
- Exportar planilha ou PDF dos resultados (pode vir depois).
- Quiz com tempo cronometrado, nota com peso, ou quiz para várias turmas de uma vez.
- Qualquer análise feita por IA.

## Pontos para o Thiago decidir

1. **Gabarito no quiz:** mostrar o gabarito e a resolução logo depois de cada questão (como na prática livre, proposto
   em R2.2), ou só no fim do quiz, para um aluno não passar a resposta ao colega durante o quiz.
2. **Prática livre durante o quiz:** se a mesma questão do quiz estiver liberada na prática livre, o aluno pode vê-la
   antes. Proposta: deixar, e o quiz sortear de preferência questões que o aluno ainda não fez.
3. **Ordem das entregas:** proposta 1) banco de questões (R7), 2) visão das questões e da turma com a prática livre (R4,
   R5), 3) página do aluno (R6), 4) quiz (R1 a R3). As três primeiras usam os dados que já existem.
