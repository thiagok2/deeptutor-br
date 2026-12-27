# Requirements: Quiz em primeiro lugar na tela do aluno (e a rolagem da prática)

Status: aprovada em 27/12/2026 com as recomendações. A R1 já foi corrigida (defeito). Ajusta a
[prática do aluno](../20261227-0037-pratica-do-aluno/requirements.md) e o
[quiz gamificado](../20261227-1343-quiz-gamificado/requirements.md).

## Introdução

O Thiago usou a prática como aluno em 27/12 e encontrou três problemas:

1. **A rolagem não funcionava.** Na prática e no quiz, o conteúdo abaixo da tela ficava inacessível.
2. **O quiz não chama atenção.** Hoje ele é um cartão pequeno, do mesmo tamanho dos outros, no alto da prática.
3. **Com quiz pendente, o quiz deve vir antes da prática livre.** O aluno pode até praticar livre, mas por um caminho
   mais difícil.

Tudo sem IA.

## Requisitos

### R1. A prática e o quiz rolam até o fim (corrigido em 27/12)

1. Em telefone e computador, todo o conteúdo da prática, do quiz e da entrada do aluno DEVE ser alcançável rolando.
   - Causa: o DeepTutor trava a rolagem do `html` e do `body`. As páginas do aluno não tinham uma área de rolagem
     própria.
   - Correção: a área de rolagem fica nas duas páginas do aluno e no ranking em tela cheia do professor.

### R2. Quiz pendente em destaque

**User story:** como aluno, quero ver logo que o professor mandou um quiz, sem precisar procurar.

1. Quando o aluno tem um quiz aberto que ainda não terminou, a tela da prática DEVE abrir com um **cartão grande de
   chamada**, no lugar do topo de hoje. Ele traz:
   - a frase "Seu professor mandou um quiz!", com uma ilustração do jogo;
   - o nome do quiz, o componente e o número de questões;
   - o prazo, de forma clara: "fecha hoje às 18h", "fecha amanhã" ou "fecha em 5 dias";
   - o progresso, se ele já começou: "você respondeu 4 de 10";
   - um botão grande: **"Começar o quiz"** ou **"Continuar o quiz"**.
2. Com mais de um quiz pendente, o cartão grande DEVE mostrar o que fecha primeiro. Os outros aparecem logo abaixo, em
   cartões menores.
3. O cartão DEVE ter movimento leve de entrada, que some com `prefers-reduced-motion`, e nenhum som.
4. Os quizzes já feitos ou encerrados DEVEM aparecer mais discretos, numa linha "Rever quizzes", abaixo da prática.

### R3. Com quiz pendente, o quiz vem antes da prática livre

**User story:** como professor, quero que o aluno faça o quiz antes de ir para a prática livre.

1. Enquanto houver quiz pendente, a prática livre NÃO DEVE aparecer na tela inicial. No lugar dela vai só um link
   discreto no fim: "Quero praticar livre antes".
2. Ao tocar no link, DEVE aparecer uma confirmação:
   - o texto "O quiz '{nome}' fecha {prazo}. Quer mesmo praticar livre antes de fazer o quiz?";
   - os botões **"Fazer o quiz"** (o principal) e "Praticar livre mesmo assim" (o secundário).
3. Quem escolhe praticar livre DEVE ver uma faixa fixa no alto da prática: "Você tem um quiz para fazer: {nome} ·
   Fazer agora →".
4. A escolha de praticar livre vale só até o aluno sair da tela ou recarregar. Na próxima entrada, o quiz volta a vir
   primeiro.
5. Quando o aluno termina o quiz, ou quando ele fecha, a prática volta a ser como hoje.
6. Quem entra pelo link do quiz (`?quiz=`) continua indo direto ao quiz, como já funciona.

## Pontos que pedem ok

1. **O "caminho mais difícil" é o link discreto mais a confirmação** (R3.1, R3.2). A prática livre não é bloqueada.
   Recomendo esta, porque bloquear tiraria o aluno que já terminou o que podia fazer.
2. **A escolha de praticar livre não fica guardada** (R3.4). O quiz volta a vir primeiro a cada entrada. Recomendo
   esta.
3. **O quiz não começa sozinho** ao entrar: o aluno toca em "Começar o quiz". Recomendo esta, porque começar sozinho
   assustaria quem entrou só para olhar.
