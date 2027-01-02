# Requisitos: acervo para gerar os livros do professor (começando pelo 9º ano)

Status: aprovada em 28/12 com as respostas abaixo.

## Problema

Em 28/12/2026, a primeira tentativa de livro de Matemática do 9º ano saiu com um sumário fraco: 5 capítulos genéricos, sem os
temas da matriz e sem as estações. Ela foi apagada. O motivo foi gerar o livro só com uma base e um texto de intenção. O
gerador resumiu a intenção em vez de seguir a estrutura pedida.

Decisão do Thiago: **antes de gerar livros, construir os recursos** que os sustentam. Muito desse material já existe e será
reaproveitado.

Os livros são **sempre do professor**: o leitor é o professor, nunca o aluno. Eles vão cobrir do 1º ao 9º ano, depois o ensino
médio, haverá um livro para o gestor, e **as questões e suas resoluções ficam num livro separado**. A primeira rodada é o 9º
ano.

### Como o gerador de livros usa cada recurso (conferido no código em 28/12)

| Recurso | Onde entra | Observação |
|---|---|---|
| Base de conhecimento | Consultada página a página enquanto o livro é escrito | É o que mais pesa no conteúdo |
| Arquivo selecionado | Entra inteiro no planejamento do sumário | Lugar certo para a estrutura obrigatória |
| Caderno de questões (SQLite do DeepTutor, `notebook_entries`) | Entra no planejamento, por categoria | Até 50 questões por categoria. Não lê o nosso `tutor.questoes` |
| Conversas e cadernos de notas | Entram no planejamento | Pouco úteis aqui: são pessoais e soltos |

### O que já existe para o 9º ano

- Bases `matematica-9ano` e `lingua-portuguesa-9ano` (8 arquivos cada): estações e níveis, habilidades do ReCAL e descritores,
  como ensinar por estação, sequências A a D, perguntas rápidas.
- Base `comum`: cardápio de adaptações (DUA), Ideb para o professor, introdução ao ReCAL, Saveal e Ideal.
- `tutor.questoes`: sementes do EduTrilha (LP 240, MT 231) e variantes do multiplicador, com descritor e resolução.
- Metodologia do Igor (oficina, estações, mini-simulado) em `especialistas/fontes/`.

## Requisitos

### Catálogo e modelos de livro

- **R1. Catálogo dos livros.** Um arquivo `livros/catalogo.md` lista cada livro previsto: título provisório, anos cobertos,
  componente, tipo (R2), situação (planejado, recursos prontos, gerado, revisado, publicado) e as bases que usa. A primeira
  versão traz o catálogo completo como proposta (1º ao 9º, médio, gestor) e detalha só o 9º.
- **R2. Três tipos de livro, cada um com um esqueleto padrão.**
  - **Livro da série** (por componente): o professor domina o que ensinar e como ensinar. Começa com estações e oficina; segue
    pelos temas da matriz, descritor por descritor (o que o aluno precisa fazer, erros comuns e o que revelam, uma atividade
    por estação, estimar antes de calcular em MT ou buscar a pista no texto em LP); fecha com mini-simulado e erros por
    estação.
  - **Livro de questões e resoluções** (por componente, nos anos de prova): por descritor, questões no estilo da prova, com
    resolução comentada, o erro que cada alternativa errada revela e mais de uma forma de explicar a mesma ideia.
  - **Livro do gestor:** a relação entre indicadores, melhoria da educação e recursos da rede (Fundeb, VAAR, ICMS
    educacional), desafios e a contribuição da educação como meta do município ou estado.
- **R3. Esqueleto por livro.** Cada livro do catálogo tem um arquivo `livros/<livro>/esqueleto.md` com a lista de capítulos
  obrigatória, tirada do modelo do seu tipo. Ele é anexado como arquivo na criação do livro, e o texto de intenção diz que a
  estrutura é obrigatória.
- **R4. Leitor é o professor, sempre.** Todo esqueleto e todo texto de intenção dizem isso em todos os livros, inclusive no de
  questões. O livro do gestor é a exceção: o leitor é o gestor da rede.

### Recursos do 9º ano

- **R5. Base do livro.** Cada livro do 9º usa a base do componente (`matematica-9ano` ou `lingua-portuguesa-9ano`) mais a
  `comum`. Não se cria base nova quando a existente já cobre; só se acrescenta o que falta (R6, R7).
- **R6. Neurodivergência.** Um arquivo novo na base `comum` com orientações pedagógicas para alunos com TEA, TDAH, dislexia e
  discalculia: como apresentar, como adaptar a atividade, como avaliar. Só o ângulo pedagógico, nunca dado de saúde de aluno.
  O livro da série usa esse arquivo junto com o cardápio DUA (ver pergunta aberta 2).
- **R7. (Retirado em 28/12, ver design D4.) Questões no caderno do DeepTutor, só para os livros.** As questões do 9º ano de `tutor.questoes` são copiadas para o
  caderno de questões do admin no SQLite, com uma categoria por componente e descritor (assim cada categoria fica abaixo do
  limite de 50). Cada questão leva o id dela no `tutor.questoes`, o gabarito e a resolução. A cópia serve só para gerar os
  livros: não muda o `tutor.questoes`, não aparece para professores e pode ser refeita do zero.
- **R8. Questões também na base, se precisar.** Se no design ficar claro que o caderno só pesa no sumário e não nas páginas, as
  mesmas questões vão também para um .md por descritor na base do livro de questões, para serem consultadas página a página.

### Geração

- **R9. Roteiro de geração.** Um `livros/roteiro.md` diz, passo a passo, como gerar um livro do catálogo pela tela: modelo
  ativo, bases, arquivo de esqueleto, categorias de questões, texto de intenção, profundidade, tipo de capítulo, conferir o
  sumário antes de confirmar e anotar estimativa e gasto. Esse roteiro é a base da conversa com o Igor.
- **R10. Primeira rodada: 9º ano, quatro livros.** Gerados nesta ordem, conferindo cada sumário antes de confirmar:
  1. MT 9º, livro da série;
  2. MT 9º, questões e resoluções;
  3. LP 9º, livro da série;
  4. LP 9º, questões e resoluções.

  Para cada um, a estimativa e o gasto real ficam anotados no catálogo.

## Fora do escopo

- Recursos e livros do 1º ao 8º ano, do ensino médio e do gestor: estão no catálogo como planejados e serão a próxima rodada.
- Publicar os livros e a área de aprendizagem para professores: é a spec `20261228-0008-livros-publicados`. O R9 e o R10 dela
  (primeiro livro) passam para esta spec.
- Mudanças no gerador de livros do upstream.
- Revisão pedagógica dos livros (a combinar com o Igor).

## Critérios de aceite

1. `livros/catalogo.md`, os três modelos de esqueleto e os quatro esqueletos do 9º ano existem e foram aprovados pelo Thiago.
2. O arquivo de neurodivergência está na base `comum`, reindexada.
3. O caderno de questões do admin tem as questões do 9º ano, uma categoria por componente e descritor, todas com id, gabarito e
   resolução; `tutor.questoes` não mudou.
4. O sumário de cada livro do 9º ano segue o esqueleto antes da geração ser confirmada.
5. Os quatro livros foram gerados, com estimativa e gasto anotados.

## Decisões (28/12)

1. **Agrupamento:** 1º; 2º (prova); 3º e 4º; 5º (prova); 6º a 8º; 9º (prova); 1ª e 2ª série do médio; 3ª série (prova).
2. **Neurodivergência:** capítulo próprio no livro da série, mais uma linha de adaptação em cada atividade.
3. **Questões:** nos anos de prova, o livro de questões usa só as sementes do EduTrilha. Nos outros anos, sementes e questões
   do Tutor (leitura do Claude para "só sementes, se for ano de prova" e "melhor ambas"; confirmar).
4. **R7 retirado:** o caderno do SQLite não serve a nenhum livro (design D4); fica o .md na base (R8) e a montagem.
5. **As melhores questões, venham de onde vierem** (substitui a decisão 3): sementes, questões do Tutor aprovadas no portão e questões externas com fonte (design D5b).
6. **MT 9º precisa cobrir os 37 descritores.** Os 14 sem questão ficam para uma conversa à parte (pedido do Thiago).
