# Requisitos: capa do livro gerada por IA e estante digital

Status: aprovado pelo Thiago em 28/12/2026, com as propostas e a estante em prateleira (ver Respostas).

Relação com outras specs:

- `20261228-1540-vitrine-dos-livros`: requisitos aprovados, design aguardando ok. Ela já cobre **autor e revisor**: a
  ficha do livro, preenchida pelo admin na tela e mostrada no cartão e no topo do livro. Esta spec **não repete** esse
  ponto, só o usa. Lá, a capa por imagem gerada ficou fora do escopo; esta spec trata exatamente disso.
- `20261228-0851-acervo-dos-livros`: os livros são do professor e são gerados ou montados na fase de desenvolvimento.

## Problema

Em 28/12/2026, a biblioteca ("Livros") mostrava todos os livros com o mesmo ícone pequeno e o título cortado. Um primeiro
ajuste, feito só no local e ainda não commitado, trocou o cartão por uma capa desenhada em CSS
(`web/features/edutrilha/livros/CapaNaEstante.tsx`) e passou a mostrar o título inteiro. Ao ver isso, o Thiago pediu
que a capa seja **gerada por IA**, para o acervo parecer uma biblioteca digital de verdade.

Situação no código, conferida em 28/12:

- O Tutor já tem o serviço de geração de imagem (`deeptutor/services/imagegen/`, com suporte a DALL·E e gpt-image da
  OpenAI), mas **nenhum modelo de imagem está configurado** (`model_catalog.json`, serviço `imagegen` vazio).
- O livro não tem campo de capa. O `metadata` livre do livro é onde a spec da vitrine já guarda a ficha
  (`edutrilha_ficha`).

## Pedido (Thiago, 28/12/2026)

"Título de livro jamais deve ser cortado... use ícones mais ilustrativos... acho que eles deveriam aparecer como
biblioteca digital." Depois: "com capa do livro e tal... melhor ser gerado por IA... e não achei onde inserir o autor e
revisor."

## Glossário

- **Capa:** imagem vertical (proporção de livro, 3:4) que representa o livro na estante e na abertura do livro.
- **Capa desenhada:** a capa em CSS e ícones que já existe no local. Fica como reserva quando o livro não tem imagem.
- **Estante:** a página "Livros" mostrada como uma biblioteca: capas lado a lado, título inteiro embaixo ou ao lado.

## Requisitos

### R1. Estante digital

**User story:** Como professor, quero ver os livros como numa biblioteca, com capa e título inteiro, para achar o livro
certo de relance.

1. THE página "Livros" SHALL mostrar cada livro com a sua capa e o título **inteiro**, que quebra em linhas e nunca é
   cortado.
2. THE cartão SHALL mostrar o tipo (série, questões e resoluções, gestor), o componente e o ano, como na vitrine.
3. WHEN o livro tiver ficha (spec da vitrine), THE cartão SHALL mostrar autor e revisor abaixo do título.
4. WHEN o livro não tiver capa gerada, THE cartão SHALL usar a capa desenhada (cor e ícone pelo componente e pelo tipo,
   com o selo do ano).
5. THE leitura em andamento SHALL continuar visível no cartão (percentual lido).

### R2. Capa gerada por IA

**User story:** Como equipe EduTrilha, quero gerar uma capa ilustrada para cada livro publicado, para o acervo ter cara
de produto acabado.

1. THE capa SHALL ser gerada **uma vez por livro**, pelo administrador, e guardada junto com o livro. Abrir ou listar o
   livro nunca gera imagem de novo.
2. THE geração SHALL partir do título, do tipo, do componente e do ano, com um estilo único para todo o acervo (mesma
   paleta e mesmo traço), para a estante ficar uniforme.
3. THE capa SHALL NOT ter texto escrito na imagem. Título, ano e selos são desenhados pela tela por cima da imagem,
   para não sair com erro de grafia.
4. THE capa SHALL NOT trazer pessoas reais, marcas, logotipos de terceiros nem rostos de alunos.
5. THE administrador SHALL poder gerar de novo uma capa de que não gostou, ou apagá-la e voltar à capa desenhada.
6. WHEN a geração falhar, THE livro SHALL continuar com a capa desenhada, e o admin SHALL ver a mensagem do erro.
7. THE geração SHALL ficar disponível só para o administrador. Professor, gestor e equipe pedagógica só veem a capa
   pronta.

### R3. Custo controlado

1. THE geração SHALL usar o modelo de imagem da OpenAI, com a chave que já existe. O modelo e a qualidade são escolhidos
   no design, com o preço por imagem conferido antes.
2. THE custo SHALL ficar na casa dos centavos de dólar por capa. Para os 26 livros do catálogo, o total previsto deve
   ficar abaixo de US$ 5, a confirmar no design.
3. THE tela SHALL avisar o admin, antes de gerar, que a ação gasta IA.

### R4. Onde a capa aparece

1. THE capa SHALL aparecer na estante ("Livros") e nos cartões de livro em "Toda a aprendizagem".
2. THE capa SHALL aparecer também na página de abertura do livro ("Como ler este livro").

### R5. Sem efeito colateral

1. THE livro sem capa SHALL continuar abrindo e aparecendo como hoje, com a capa desenhada.
2. THE mudança SHALL seguir a regra do fork: a lógica fica no módulo do fork e, nos arquivos do upstream, entra só a
   chamada (`specs/docs/como-estender-o-fork.md`).
3. THE capa SHALL NOT ser enviada para fora do Tutor além da chamada ao modelo de imagem. O pedido à OpenAI leva só o
   título e a descrição curta do livro, nunca dados de professor ou aluno.

## Fora do escopo

- Autor e revisor: ficam na spec da vitrine.
- Ilustrações dentro dos capítulos.
- Capas para Trilha de Domínio, Prática e Leitura imersiva.

## Perguntas (com proposta)

1. **Estilo da capa:** proposta de ilustração plana e suave (flat), na paleta azul do Tutor, com um objeto que remeta
   ao conteúdo: régua e compasso para Matemática, livros e balões de fala para Língua Portuguesa, gráfico e prédio
   público para o gestor. A alternativa seria uma aquarela leve. Qual prefere?
2. **Quem gera:** proposta de um botão "Gerar capa" na ficha do livro (spec da vitrine), só para admin. A alternativa é
   gerar por script na hora de produzir o livro. Qual prefere?
3. **Ordem com a vitrine:** proposta de fazer primeiro a vitrine (ficha, autor e revisor) e depois esta spec, que
   depende da ficha. A capa desenhada já feita no local entra como a capa da vitrine. Concorda?
4. **Formato da estante:** capa à esquerda e texto à direita, como está agora no local, ou capas em pé lado a lado com
   o título embaixo, como numa prateleira?

## Respostas (Thiago, 28/12/2026)

1. Estilo: **ilustração plana e suave**, na paleta azul do Tutor (proposta).
2. Quem gera: **botão "Gerar capa" na ficha do livro**, só para admin (proposta).
3. Ordem: **a vitrine primeiro**, depois esta spec (proposta).
4. Estante: **capas em pé, lado a lado, numa prateleira**, com o título inteiro embaixo.
