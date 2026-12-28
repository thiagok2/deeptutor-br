# Requisitos: vitrine dos livros em "Toda a aprendizagem"

Status: aprovado pelo Thiago em 28/12/2026, com as respostas abaixo (ver Respostas).

## Problema

A tela "Toda a aprendizagem" (`/learning`) ficou pobre perto do Painel e das outras telas do Tutor:

- os cartões são cinza, sem borda nem destaque, e todos os livros têm o mesmo ícone de livro;
- não dá para distinguir de relance um livro de série, um livro de questões e um livro do gestor, nem o componente
  (LP ou MT) e o ano;
- o livro não diz quem escreveu nem quem revisou. Isso pesa porque o livro é um produto validado pela equipe (spec
  `20261228-0851-acervo-dos-livros`), e o professor precisa ver que houve revisão.

## Pedido (Thiago, 28/12/2026)

"Deixar alinhado com os demais, com esses widgets. Os livros, a depender do material, poderiam ter ícones ou capas.
Vou colocar o revisor e o autor para aparecer desde o nome, então um acréscimo de campos novos."

## Glossário

- **Tipo do livro:** série, questões e resoluções, ou gestor (catálogo em `livros/catalogo.md`).
- **Capa:** a área de cor e ícone à esquerda do cartão, que identifica o tipo e o componente. Não é imagem gerada.
- **Autor e revisor:** nomes de pessoas que respondem pelo conteúdo e pela revisão do livro.

## Requisitos

### R1. Tela no mesmo padrão visual do Painel

**User story:** Como professor, quero que "Toda a aprendizagem" tenha a mesma cara do Painel, para sentir que é uma só
ferramenta.

1. THE tela SHALL usar o padrão claro já adotado no Painel: cartão branco-azulado, borda fina, título em azul escuro e
   ícone num quadradinho azul-claro. Nada de degradê azul-marinho.
2. THE tela SHALL mostrar no topo uma faixa de números curtos, no estilo dos quadros do Painel: livros disponíveis,
   livros em leitura (progresso acima de 0) e livros concluídos.
3. THE cartões SHALL ficar com a mesma altura numa linha, com o título em até 2 linhas, sem cortar no meio da palavra
   quando couber.

### R2. Capa por tipo de material

**User story:** Como professor, quero saber de relance se o livro é de série, de questões ou do gestor, e de qual
componente e ano, para achar o que preciso sem abrir cada um.

1. THE cartão do livro SHALL mostrar uma capa com ícone e cor pelo tipo: série, questões e resoluções, gestor.
2. THE capa SHALL trazer o componente (LP ou MT) e o ano (ex.: "MT · 9º") quando o livro tiver esses dados.
3. WHEN o livro não tiver tipo informado, THE cartão SHALL usar a capa padrão de livro, como hoje.
4. THE cores das capas SHALL ser suaves e seguir a paleta do Tutor. LP e MT podem ter tons diferentes do mesmo azul ou
   uma segunda cor clara, desde que o conjunto continue uniforme.

### R3. Autor e revisor do livro

**User story:** Como professor, quero ver quem escreveu e quem revisou o livro logo abaixo do nome, para confiar no
material.

1. THE livro SHALL ter os campos novos: autor, revisor, tipo, componente e ano. Todos opcionais.
2. THE cartão SHALL mostrar, abaixo do título: "Autor: … · Revisão: …". Se só um existir, mostra só ele; se nenhum,
   mostra a linha de hoje (tipo e data).
3. THE página do livro SHALL mostrar autor e revisor também no topo do livro, perto do título.
4. THE campos SHALL ser preenchidos pela equipe (conta admin) na criação ou depois, sem mexer no conteúdo do livro e sem
   gastar IA.
5. THE professor, o gestor e a equipe pedagógica SHALL só ver os campos, nunca editar.
6. THE livros montados por script (questões e resoluções) SHALL já sair com tipo, componente e ano preenchidos; autor
   e revisor entram pelo script (opções) ou depois pela ficha.
7. THE autor e o revisor SHALL ser nomes de pessoa, em texto livre; cada campo aceita mais de um nome.

### R4. Sem efeito colateral

1. THE mudança SHALL valer para livros já existentes: livro sem os campos novos continua abrindo e aparecendo igual.
2. THE mudança SHALL NOT alterar Trilha de Domínio, Prática e Leitura imersiva, além do padrão visual dos cartões.

## Fora do escopo

- Capa com imagem gerada por IA ou foto.
- Revisão dentro do livro (comentários, aprovação por página). O revisor aqui é só o nome.
- O livro que aparece como "Compilando" em "O que precisa da sua atenção": é outra questão (livro de LP 9º em geração);
  vejo à parte se você quiser.

## Perguntas (com proposta)

1. **Onde a equipe preenche autor e revisor?** Proposta: um botão "Ficha do livro" no cartão e no topo do livro, só para
   admin, com os cinco campos. Alternativa: só por script (mais simples, sem tela).
2. **Autor é pessoa ou equipe?** Proposta: texto livre, com "Equipe EduTrilha" como padrão; o revisor é texto livre,
   ex.: "Igor (especialista MT)". Aceita mais de um nome, separados por vírgula.
3. **Capa: ícone ou letra grande?** Proposta: quadrado de capa com ícone do tipo (livro aberto para série, lista de
   questões para questões, gráfico para gestor) e, embaixo, a etiqueta "MT · 9º".
4. **Números do topo (R1.2):** servem os três (disponíveis, em leitura, concluídos) ou prefere outros?

## Respostas (Thiago, 28/12/2026)

1. Ficha do livro na tela, só para administrador: **ok**. E ficar atento a continuar alinhado às atualizações do projeto
   original (upstream): a lógica fica no módulo do fork, e nos arquivos do upstream entra só a chamada
   (`specs/docs/como-estender-o-fork.md`).
2. Autor e revisor: **pessoa** (sem "Equipe EduTrilha" como padrão).
3. Capa com ícone do tipo e etiqueta "MT · 9º": **ok**.
4. Números do topo: **ok, por ora esses três**.
