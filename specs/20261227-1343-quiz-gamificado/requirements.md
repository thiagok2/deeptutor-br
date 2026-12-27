# Requirements: Quiz gamificado

Status: v1 aprovada em 27/12/2026, com as recomendações nos 4 pontos: (1a) o aluno vê só a faixa anônima, pódio com
nomes só na tela do professor; (2) a rapidez não conta; (3a) ilustrações próprias em SVG/CSS; (4) som curto, desligado
por padrão. Continua o
[acompanhamento da prática](../20261227-0954-acompanhamento-da-pratica/requirements.md) (quiz do professor, R1–R3).

## Introdução

O quiz do professor já funciona: o aluno responde uma questão por vez, vê o gabarito e a resolução, e no fim vê "acertou
N de M". Funciona, mas é seco. O pedido do Thiago (27/12): deixar o quiz com cara de jogo, no espírito dos quizzes de
sala de aula:

- pontos e sequência de acertos;
- incentivo quando o aluno acerta uma questão que muitos erram;
- de tempos em tempos, uma tela de intervalo com imagem ou animação;
- noção animada de como ele está diante da turma;
- no fim, uma tela de celebração.

O **espírito** é o dos quizzes de sala de aula. O **visual e o nome são nossos**: nada de cores, formas, sons ou marca de
produto existente. A identidade segue a do EduTrilha (estações).

**Tudo sem IA:** pontos, comparação e mensagens saem de contas e de textos fixos. Nada vai ao modelo.

## Glossário

- **Pontos:** a pontuação de jogo de um aluno num quiz. Não substitui o acerto: as estatísticas do professor
  (acompanhamento) continuam por acerto.
- **Sequência:** acertos seguidos do aluno no quiz.
- **Questão difícil:** questão do quiz em que a turma acerta pouco (ver R3).
- **Intervalo:** a tela que aparece entre questões, a cada poucas questões.
- **Posição:** onde o aluno está diante da turma no quiz, pelos pontos.

## Requisitos

### R1. Pontos e sequência

**User story:** como aluno, quero ganhar pontos e ver minha sequência crescer, para ter vontade de acertar a próxima.

1. Cada acerto DEVE valer pontos (base 100).
2. Acertos seguidos DEVEM somar um bônus de sequência que cresce (ex.: +20 no 2º seguido, +40 no 3º, até um teto). O
   erro zera a sequência, sem tirar pontos.
3. O erro NÃO DEVE tirar pontos.
4. Os pontos DEVEM ser calculados no servidor, a partir das respostas gravadas (o aluno não manda pontos).
5. Os pontos NÃO DEVEM mudar o acerto, a nota do quiz nem nenhuma estatística do acompanhamento.

### R2. Reação animada a cada resposta

**User story:** como aluno, quero sentir na hora que acertei ou errei.

1. Ao confirmar, a tela DEVE reagir com animação: no acerto, celebração (confete, pontos subindo, sequência); no erro, uma
   mensagem de ânimo, sem tom de castigo.
2. As mensagens DEVEM variar (um conjunto fixo de frases), para não repetirem sempre.
3. O gabarito e a resolução CONTINUAM aparecendo depois da reação, como hoje.

### R3. Incentivo na questão que muitos erram

**User story:** como aluno, quero ser reconhecido quando acerto uma questão difícil.

1. A questão DEVE ser tratada como difícil quando, entre as respostas da turma naquele quiz, o acerto está abaixo de um
   limite (ex.: 40%) e há respostas suficientes (ex.: 5 ou mais). Com poucas respostas, vale o acerto histórico da
   questão no banco, quando existir.
2. Acertar uma questão difícil DEVE dar um bônus de pontos e um destaque próprio ("Só 3 em cada 10 acertaram esta!").
3. O número mostrado DEVE ser agregado: nunca quem errou ou quem acertou.

### R4. Intervalo a cada poucas questões

**User story:** como aluno, quero uma pausa divertida no meio do quiz que mostre como estou indo.

1. A cada N questões (ex.: 3) e na metade do quiz, DEVE aparecer uma tela de intervalo, que o aluno fecha com
   "Continuar".
2. O intervalo DEVE ter uma imagem ou animação (ver ponto 3 para decidir), escolhida conforme o momento: indo bem,
   recuperando-se, sequência longa.
3. O intervalo DEVE mostrar os pontos, a sequência e a posição diante da turma (R5), de forma animada.

### R5. Como estou diante da turma

**User story:** como aluno, quero saber como estou em relação aos colegas, sem expor ninguém.

1. A posição DEVE comparar os pontos do aluno com os da turma **naquele quiz**, contando só quem já respondeu.
2. A forma de mostrar depende do ponto 1 para decidir. Em todas as formas, o aluno NÃO DEVE ver o nome de outro aluno.
3. Para quem está nas últimas posições, a mensagem DEVE olhar para frente ("faltam 2 acertos para subir"), nunca
   "você está em último".
4. Quem responde no começo do prazo vê a turma que já respondeu; a posição DEVE dizer isso ("entre os 12 que já
   jogaram").

### R6. Celebração final e conquistas

**User story:** como aluno, quero terminar o quiz com uma tela de vitória que mostre o que conquistei.

1. No fim, DEVE aparecer uma tela de celebração animada: pontos totais, acertos de M, a maior sequência e a posição (R5).
2. O aluno DEVE ganhar conquistas do quiz, de um conjunto fixo (ex.: "Terminou o quiz", "Sequência de 5", "Acertou uma
   difícil", "Sem erro").
3. Depois, o aluno DEVE poder rever cada questão (o resultado de hoje).

### R7. O professor controla e vê

**User story:** como professor, quero ligar o modo jogo e ver os pontos da turma.

1. Ao criar o quiz, o professor DEVE poder escolher se o quiz tem o modo jogo (padrão: ligado). Desligado, o quiz fica
   como hoje.
2. Na página do quiz, o professor DEVE ver os pontos, a maior sequência e as conquistas de cada aluno, com os nomes (o
   professor já vê os nomes hoje).
3. O professor PODE projetar na sala um pódio da turma ao fim do quiz (ver ponto 1 para decidir o que aparece).

### R8. Justo, acessível e leve

1. A animação DEVE respeitar "reduzir movimento" do aparelho: sem confete nem movimento, só a mensagem.
2. O som, se houver, DEVE começar desligado, com um botão para ligar.
3. O tempo de resposta NÃO DEVE contar pontos (o quiz tem prazo de dias, não é ao vivo; ver ponto 2).
4. Imagens e animações DEVEM ser leves (celular simples, internet fraca): nada de vídeo, e nada baixado de serviço de
   fora.
5. Nada de compra, loja, moeda ou propaganda.

### R9. Privacidade e escala

1. O aluno só recebe números agregados da turma e a própria posição. Nenhuma rota do aluno devolve nome, código nem
   pontos de outro aluno identificável.
2. A posição e o "quantos acertaram" DEVEM sair de consultas leves (abaixo de 300 ms com 40 alunos) e PODEM ser
   guardados por alguns segundos.
3. Nada desta spec chama o modelo.

## Fora do escopo

- **Modo ao vivo** (o professor projeta, todos respondem juntos, contagem regressiva e pontos por rapidez). Esta é a
  experiência mais próxima dos quizzes de sala, mas pede sincronização em tempo real: fica para uma spec própria, se o
  Thiago quiser.
- Pontos na prática livre e ranking geral entre quizzes.
- Avatar e apelido escolhidos pelo aluno.

## Pontos para o Thiago decidir

1. **O que o aluno vê da turma.**
   - (a) Só a faixa, sem lista: "Você está entre os 25% com mais pontos", com uma barra animada em que ele é um ponto
     no meio de pontos anônimos. **Recomendado**: não expõe ninguém e não humilha quem está atrás.
   - (b) Um pódio dos 3 primeiros com **apelidos gerados** (ex.: "Tucano Azul"), e o aluno vê o próprio apelido.
   - (c) Pódio com os nomes reais.

   Com alunos menores de idade, recomendo (a) para o aluno, e deixar o pódio com nomes (c) só na tela do professor
   (R7.3), que decide se projeta.
2. **A rapidez conta pontos?** Recomendo não, pelo prazo de dias e pela diferença de aparelho e de leitura. A rapidez
   fica para o modo ao vivo.
3. **Imagens do intervalo.**
   - (a) Ilustrações e animações próprias em SVG/CSS, no tema das estações (trem, mapa, troféu, foguete), sem baixar
     nada. **Recomendado**.
   - (b) Uma pasta de GIFs curados que o administrador sobe.
   - (c) GIFs de serviço de fora: não recomendo (conteúdo imprevisível, internet e privacidade).
4. **Som:** efeitos curtos, desligados por padrão (recomendado), ou sem som nenhum.
