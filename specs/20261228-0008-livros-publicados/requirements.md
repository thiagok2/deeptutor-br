# Requisitos: livros publicados pela equipe e área de aprendizagem por fases

Status: v2 aprovada em 28/12. Design aprovado em 28/12 ([design.md](design.md)); tarefas em [tasks.md](tasks.md).

## Problema

A área "Toda a aprendizagem" do DeepTutor tem quatro recursos: Livros, Trilha de Domínio, Prática e Leitura imersiva. Hoje
só o admin a vê. Seguindo a linha de liberar só o que dominamos, decidimos em 27/12/2026:

- **Livros** viram produto da equipe. A equipe gera cada livro em tempo de desenvolvimento, revisa e publica só para leitura a
  professores, gestores da rede e equipe pedagógica. Ler não gasta tokens, e o conteúdo chega validado e controlado.
- **Trilha de Domínio** e **Leitura imersiva** gastam IA a cada uso. Ficam reservadas para períodos de formação, abertas e
  fechadas pela equipe. Isso pode virar um diferencial da plataforma.
- **Prática** do DeepTutor lê o SQLite (`notebook_entries`), não o banco `tutor.questoes`. A nossa Prática é outra.

O que o upstream já oferece (conferido no código em 27/12):

- Catálogo compartilhado: livro criado pela conta admin aparece para o usuário que tem `book_permission` com leitura, como
  padrão ou por livro (`multi_user/book_access.py`, `multi_user/book_permission.py`). Hoje essa permissão fica no cadastro de
  cada usuário.
- Leitor só-leitura não gera, não refaz e não aprofunda páginas, porque as rotas exigem permissão de edição. O progresso e as
  respostas dos quizzes ficam guardados por pessoa, sem IA.
- "Perguntar sobre a página" abre um chat ligado à página. Gasta tokens.
- Exportação do livro em Markdown (`book/export.py`).
- Estimativa de tamanho e tempo antes de gerar (`book/estimate.py`).

## Requisitos

### Leitura dos livros

- **R1. Livros só para leitura, por perfil.** Professor, gestor escolar e gestor da rede (perfis do EduTrilha) veem os livros
  publicados pela equipe, só para leitura. A equipe pedagógica (secretaria ou escola) já entra como gestor da rede ou gestor
  escolar: não há perfil novo. A liberação vale pelo perfil, sem mexer conta por conta. Não podem criar livro
  próprio.
- **R2. Só livro pronto aparece.** Livro com página ainda por gerar, pausado ou com erro não aparece para quem só lê. Página
  vazia nunca chega ao professor.
- **R3. Publicar é um ato da equipe.** Gerar um livro não o publica. O admin escolhe quais livros estão publicados e pode
  despublicar. Livro em revisão fica só com a equipe.
- **R4. Perguntar sobre a página fica, com limite.** Quem lê pode perguntar ao tutor sobre a página. A pergunta conta na mesma
  cota de uso do chat (janela de 5 h e semana) e respeita as mesmas regras da alma (só educação, base primeiro).
- **R5. Aluno fica fora.** A conta de aluno da Prática não vê livros.

### A área de aprendizagem para quem não é admin

- **R6. Mesmo desenho, quatro cartões.** A tela mantém o layout atual com os quatro cartões:
  - **Livros:** ativo.
  - **Trilha de Domínio** e **Leitura imersiva:** visíveis e desabilitados, com o texto "Disponível nos períodos de formação".
  - **Prática:** leva a uma tela de questões (R6a).
- **R6a. Tela genérica de questões.** Lista as questões de `tutor.questoes` filtradas por componente e descritor. Cada questão
  mostra, quando houver sentido, os anos em que pode ser aplicada e as estações em que mais serve. Só leitura; sem IA.
  Os detalhes (de onde vêm os anos e as estações de cada item) ficam para o design.
- **R7. Sem "Nova atividade".** O botão "Nova atividade de aprendizagem" não aparece para quem não é admin.
- **R8. Admin não perde nada.** O admin continua vendo e usando os quatro recursos como hoje, para gerar e testar.

### Primeiro livro

> **Movido em 28/12** para a spec `20261228-0851-acervo-dos-livros` (recursos antes dos livros). R9 e R10 abaixo ficam só como registro.

- **R9. Livro de base do 9º ano, um por componente.** O Thiago gera pela tela do admin, do zero, antes das mudanças desta
  spec, um livro a partir da base `matematica-9ano` e outro da `lingua-portuguesa-9ano`, com um modelo melhor que o do dia a
  dia, focados só no que as provas cobram em LP e MT. O objetivo é conhecer o recurso: tempo, tokens,
  qualidade e como fica exportado. Ele não é publicado até ser revisado (o roteiro de revisão será conversado com o Igor ou
  outro professor experiente).
- **R10. Custo à vista antes de gerar.** Antes de confirmar a geração, registramos a estimativa do upstream (capítulos,
  blocos, tempo) e, ao fim, o gasto real em tokens e em dólar, para planejar os outros anos.

## Fora do escopo

- Abrir e fechar a Trilha de Domínio e a Leitura imersiva por período de formação. Fica para uma spec própria. Aqui os cartões
  só aparecem desabilitados.
- O roteiro de geração e revisão dos livros (a combinar com o Igor).
- Livros dos outros anos (3º, 4º, 5º, 6º, 7º e 8º).
- Exportar em PDF para as redes. A exportação em Markdown já existe; o PDF entra depois do primeiro livro.
- Qualquer mudança no gerador de livros do upstream.

## Critérios de aceite

1. Localmente, uma conta de professor vê o livro publicado, lê, responde o quiz e não vê o livro em revisão.
2. A mesma conta não acha nenhum caminho para gerar, refazer ou aprofundar página: a tela não oferece, e a rota responde
   recusa.
3. Uma pergunta sobre a página aparece no medidor de cota do professor.
4. Trilha de Domínio e Leitura imersiva aparecem desabilitadas com o texto de formação; "Nova atividade" não aparece.
5. A conta de aluno não lista livros.
6. O admin vê e usa os quatro recursos como antes.
7. Os livros do 9º ano (MT e LP) foram gerados, com estimativa e gasto real anotados nesta pasta.

## Decisões (28/12)

1. Prática: tela genérica de questões por componente e descritor, com anos e estações quando fizer sentido (R6a).
2. Um livro por componente.
3. Geração com modelo melhor (é feita uma vez e vira produto).
4. Equipe pedagógica = gestor da rede ou gestor escolar; sem perfil novo.
5. O primeiro uso dos Livros é feito pelo Thiago na tela, do zero, antes da implementação.
