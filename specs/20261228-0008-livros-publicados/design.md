# Design: livros publicados pela equipe e área de aprendizagem por fases

Status: aprovado pelo Thiago em 28/12/2026, com a proposta do cartão Prática (D4). Requisitos aprovados em [requirements.md](requirements.md) (v2).

Premissas:

- **Os livros já existem.** Os 4 livros do 9º ano foram gerados no local (spec `20261228-0851-acervo-dos-livros`), com capa
  (spec `20261228-1625-capa-por-ia`). Gerar não faz parte desta spec. Aqui ficam três coisas: levar o livro à produção
  **sem gasto de IA**, publicar para quem lê e abrir a área de aprendizagem para professores e gestores.
- **Regra do fork:** a lógica fica em `deeptutor/edutrilha/livros/` e `web/features/edutrilha/livros/`. Nos arquivos do
  upstream entra só a chamada, registrada em `specs/docs/como-estender-o-fork.md`, com teste de guarda.

O que o código já faz (conferido em 28/12):

- O livro do admin fica em `data/user/workspace/book/book_<id>/`. Para quem não é admin, a permissão padrão é **nenhuma**
  (`book_permission.py`, `DEFAULT_BOOK_PERMISSION`): um livro copiado para a pasta do admin não aparece para ninguém até
  ser liberado.
- Só que a mesma permissão padrão deixa **criar** livro (`create=True`), o que gasta IA. Hoje isso não acontece porque a
  política do professor (`politica_docente.py`) só libera a superfície `chat`, e as rotas `/api/books` pedem a superfície
  `books`. Ao liberar `books`, é preciso fechar o criar (D2).
- Leitor sem edição não gera, não refaz e não aprofunda: as rotas pedem `edit`. O quiz do livro não chama IA.
- A tela de questões do R6a já existe: `/banco-de-questoes` (spec `20261227-0954-acompanhamento-da-pratica`, D2), com
  filtros por componente, ano, descritor e nível, só leitura e sem IA.

## D1. Levar o livro à produção, sem IA

A pasta do livro tem tudo pronto: `manifest.json`, `spine.json`, `pages/*.json` (texto, quizzes e figuras SVG embutidas),
`capa.webp` e `log.md`. Copiar a pasta basta, sem chamar modelo de texto nem de imagem. Por isso a produção **nem
precisa do perfil de imagem**: a capa vai pronta.

Script `livros/scripts/levar_livros_prod.py`:

| Passo | O que faz |
| --- | --- |
| Plano (padrão, sem `--executar`) | lista os livros escolhidos (por id), o tamanho, se já existem na produção e o que será trocado nos caminhos. Não envia nada |
| Empacotar | copia cada pasta para uma pasta temporária, **sem** `progress.json` (progresso de leitura do admin local) |
| Trocar caminhos | as fontes citadas nas páginas guardam o caminho do Mac (`/Users/…/data/knowledge_bases/<base>/raw/<arquivo>`). Troca pelo da produção (`/app/data/knowledge_bases/<base>/raw/<arquivo>`), em `pages/*.json` e `exploration.json`. O texto do livro não muda |
| Conferir | depois da troca, nenhum arquivo do pacote pode conter `/Users/`; se tiver, para |
| Cópia de segurança | no servidor, `tar` da pasta `book/` da produção em `~/backups/livros-<data>.tgz` antes de mexer |
| Enviar (`--executar`) | pelo ssh no `ampere-oracle` (o mesmo caminho dos backups de 27 e 28/12): envia o pacote, `docker cp` para `/app/data/user/workspace/book/` no contêiner `deeptutor-8nb4pneqce1qnnabblkskzk3` e acerta o dono para `deeptutor` |
| Não sobrescrever | livro que já existe na produção fica como está, a não ser com `--substituir` (que guarda a pasta antiga em `/app/data/user/workspace/livros-anteriores/<data>/`, fora da pasta de livros, para ela não ser listada como livro) |

- Não precisa reiniciar: a lista de livros é lida da pasta a cada pedido.
- O livro chega **escondido**: só o admin vê. Publicar é o D3, feito na produção pela tela.
- As bases citadas (`matematica-9ano`, `lingua-portuguesa-9ano`, `comum`) já estão na produção desde 27/12. A
  `livros-esqueletos` só serviu para gerar e não vai: a fonte citada dela fica só como texto.
- Refazer depois (corrigir um livro no local e levar de novo) é o mesmo script com `--substituir`.

## D2. Quem pode ler e quem pode criar

Uma função do fork decide a permissão de livro de quem tem perfil do EduTrilha, no lugar do cadastro conta por conta (R1):

`deeptutor/edutrilha/livros/publicacao.py` → `permissao_do_perfil(user) -> BookPermission | None`

| Perfil | Criar | Ler |
| --- | --- | --- |
| `DOCENTE`, `GESTOR_ESCOLAR`, `GESTOR_REDE` | não | só os livros publicados (D3) e prontos (R2) |
| `ALUNO` | não | nenhum (R5) |
| conta sem perfil do EduTrilha | — (devolve `None`: segue o upstream) | — |

- **Chamada no upstream:** em `multi_user/book_permission.py`, `permission_for_user`, antes de ler o cadastro:
  `if (p := permissao_do_perfil(user)) is not None: return p`. Admin não passa por aqui (continua com tudo, R8).
- **Superfície:** `politica_docente.py` (do fork) passa a liberar `["chat", "books"]` para os três perfis de professor e
  gestor. O aluno continua só com `pratica`.
- **Prévia do admin (28/12, pedido do Thiago):** no "ver como" (pessoa ou rede), o admin lê os livros como o perfil
  visto: só os publicados e prontos, sem criar e sem editar. Fora da prévia, continua com tudo. Chamadas em
  `multi_user/book_access.py` (`can_create_book`, `resolve_book`, `accessible_books`).
- **Livro pronto (R2):** um livro publicado só entra na lista de quem lê se o `status` for `ready` e nenhuma página estiver
  por gerar ou com erro. Se o admin mexer no livro depois e ele sair de `ready`, some de quem lê até voltar.

## D3. Publicar e despublicar (R3)

- **Onde fica:** `data/user/settings/edutrilha_livros_publicados.json`, `{"livros": {"<id>": {"publicado_em": …}}}`. É um
  arquivo à parte, e não o `metadata` do livro, para que copiar a pasta (D1) **nunca** publique sozinho.
- **Rotas do fork** (só admin), no `deeptutor/edutrilha/livros/api.py`:
  - `GET /api/edutrilha/livros/publicados` → a lista de ids.
  - `PUT /api/edutrilha/livros/{id}/publicacao` com `{"publicado": true|false}`. Recusa publicar (409) livro que não está
    pronto, com o motivo ("2 páginas por gerar").
- **Tela:** no modal da ficha (da vitrine), uma seção "Publicação" (`PublicacaoNaFicha.tsx`), ao lado da "Capa": um
  interruptor "Publicado para professores e gestores", com o aviso de quantas páginas faltam quando não dá. Na estante, o
  admin vê o selo "Publicado" sobre a capa (`LivroNaPrateleira`). Quem só lê não vê selo nenhum.

## D4. A área de aprendizagem para professores e gestores (R6, R7)

- **Menu:** hoje o fork esconde a categoria "Aprendizagem" de quem tem a home guiada (`CategoryNavigation.tsx`, linha do
  fork). Ela passa a aparecer quando a pessoa tem a superfície `books`. É a mesma linha do fork, trocada.
- **Quatro cartões** (`CaminhosDoProfessor.tsx`, no topo de "Toda a aprendizagem", só para quem não vê tudo):

| Cartão | Estado | Leva a |
| --- | --- | --- |
| Livros | ativo | `/learning/books` (a estante) |
| Prática | ativo | `/banco-de-questoes` (a tela que já existe) |
| Trilha de Domínio | desabilitado, "Disponível nos períodos de formação" | — |
| Leitura imersiva | desabilitado, "Disponível nos períodos de formação" | — |

  Os cartões do upstream (`LearningWays`) ficam como estão para o admin.
- **Sem "Nova atividade" (R7):** o `LearningCreateMenu` da página vai dentro de `<SoAdmin>`. Na estante, o botão de novo
  livro já some sozinho, porque `can_create` vem falso da rota (D2).
- **Lixeira:** quem só lê não vê a lixeira (`can_delete` falso, a estante já respeita).
- **Banco de questões sem turma:** a tela recusa quem não tem turma ("O banco de questões é para quem tem turma"). O gestor
  da rede costuma não ter. **Decidido (28/12):** por ora o cartão Prática aparece desabilitado para quem não tem turma, com o texto
  "Para quem tem turma". Abrir o banco ao gestor fica para depois, se você quiser.

## D5. Perguntar sobre a página (R4)

- A pergunta abre uma conversa normal do chat, ligada à página (`/api/books/page-chat-session`). Ela passa pelo mesmo
  caminho do chat, então já conta na cota do professor (janela de 5 h e semana) e segue a alma.
- Nada novo a construir. Fica um teste: uma pergunta sobre a página de um livro publicado aparece no medidor de cota.
- **Achado na tarefa 9 (28/12):** o contexto da página (`book/context.py`) só lia o acervo da própria conta, e o tutor
  respondia sem ver a página do livro publicado. Corrigido com uma chamada do fork (`acervo_compartilhado`), que usa a
  mesma regra de permissão do leitor.

## D6. Chamadas nos arquivos do upstream

| Arquivo | Mudança |
| --- | --- |
| `deeptutor/multi_user/book_permission.py` | `permission_for_user` chama `permissao_do_perfil` antes do cadastro (D2) |
| `web/components/sidebar/CategoryNavigation.tsx` | a linha do fork que esconde "Aprendizagem" passa a olhar a superfície `books` (D4) |
| `web/components/learning/LearningDashboard.tsx` | `<CaminhosDoProfessor />` no topo e `LearningCreateMenu` dentro de `<SoAdmin>` (D4) |

`politica_docente.py`, `api.py`, `FichaDoLivro.tsx` e `LivroNaPrateleira.tsx` já são do fork.

## D7. Testes

- **Backend** (`tests/multi_user/test_edutrilha_livros_publicacao.py`):
  - professor vê só o livro publicado e pronto; livro só copiado não aparece; livro publicado que sai de `ready` some;
  - professor não cria livro (403) e não edita (rota de bloco recusa);
  - aluno não lista livros; conta sem perfil segue o cadastro (upstream);
  - publicar livro não pronto dá 409; publicar e despublicar só admin;
  - guarda de sync da chamada em `book_permission.py`.
- **Script** (`tests/multi_user/test_edutrilha_levar_livros.py`): o pacote não leva `progress.json`, troca todos os caminhos,
  para se sobrar `/Users/` e, sem `--executar`, não chama o ssh.
- **Front** (`web/tests/edutrilha-livros-publicacao.spec.tsx`): os quatro cartões com dois desabilitados; sem "Nova
  atividade" para o professor; o interruptor de publicação na ficha; guardas de sync do `CategoryNavigation` e do
  `LearningDashboard`.

## D8. Ordem na produção

1. Deploy do código (esta spec, a vitrine e a capa), com ok.
2. Levar os 4 livros (D1): plano primeiro, depois `--executar`, com ok.
3. Você confere como admin na produção: 4 livros com capa na estante, ninguém mais vê.
4. Publicar pela ficha, livro a livro, quando a revisão estiver ok (o roteiro de revisão com o Igor segue fora desta spec).
5. Conferir com "ver como" um professor: lê, responde o quiz e não acha como criar.

## Riscos

- **Caminho do contêiner:** o nome do contêiner e a pasta `/app/data` foram conferidos em 28/12. O script confere de novo no
  plano e para se não achar.
- **Livro grande demais:** hoje são 3 MB os quatro. Não pesa.
- **Edição em produção:** se alguém refizer um bloco do livro na produção, o `--substituir` de uma nova cópia apaga a
  mudança. Regra: livro se corrige no local e vai de novo.
- **Cota:** só a pergunta sobre a página gasta, e já está na cota (D5).
