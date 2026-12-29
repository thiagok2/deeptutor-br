# Tarefas: livros publicados pela equipe e área de aprendizagem por fases

Status: aprovado pelo Thiago em 28/12/2026. Design aprovado em 28/12/2026.

Regras desta rodada:

- Lógica só no fork (`deeptutor/edutrilha/livros/`, `web/features/edutrilha/livros/`, `politica_docente.py`). Nos
  arquivos do upstream entra só a chamada, cada uma com teste de guarda e uma linha em
  `specs/docs/como-estender-o-fork.md`.
- **Nenhuma chamada de IA** em nenhuma tarefa: nem para gerar, nem para testar. Os testes de cota usam o modelo simulado.
- Tudo local até a tarefa 11. Produção (deploy, cópia dos livros e publicação) só com ok, passo a passo.
- Nenhum commit sem ok.
- Pontos de parada para você: tarefas 4, 8, 10, 12 e 14.

## Bloco A: quem lê e quem cria (backend)

- [x] 1. Permissão por perfil (D2)
  - `deeptutor/edutrilha/livros/publicacao.py`: `permissao_do_perfil(user)`. Professor e gestores: não criam, leem só
    os publicados e prontos. Aluno: nenhum. Conta sem perfil do EduTrilha: `None` (segue o upstream).
  - "Pronto" (R2): `status` `ready`, nenhuma página por gerar ou com erro.
  - Chamada em `deeptutor/multi_user/book_permission.py` (`permission_for_user`) e uma linha na lista do fork.
  - _Requirements: R1, R2, R5 · Design: D2, D6_

- [x] 2. Superfície `books` para professor e gestores (D2)
  - `politica_docente.py`: `allowed_surfaces` passa a `["chat", "books"]` nos três perfis. O aluno não muda.
  - Conferir que a superfície `books` não abre outra coisa além de `/api/books` e da biblioteca de livros do painel.
  - _Requirements: R1, R5 · Design: D2_

- [x] 3. Publicar e despublicar (D3)
  - Arquivo `data/user/settings/edutrilha_livros_publicados.json` (ler e gravar de forma atômica).
  - Rotas do fork (só admin): `GET /api/edutrilha/livros/publicados` e `PUT /api/edutrilha/livros/{id}/publicacao`.
    Publicar livro não pronto dá 409 com o motivo ("2 páginas por gerar").
  - Testes (`tests/multi_user/test_edutrilha_livros_publicacao.py`):
    - professor vê só o livro publicado e pronto; livro só copiado não aparece; publicado que sai de `ready` some;
    - professor não cria livro (403) e não edita bloco;
    - aluno não lista livros; conta sem perfil segue o cadastro;
    - publicar e despublicar só admin; 409 para livro não pronto;
    - guarda de sync da chamada em `book_permission.py`.
  - _Requirements: R1–R3, R5, R8 · Design: D2, D3, D7_

  - Feito 28/12 (1–3): `livros/publicacao.py` (permissão por perfil, "pronto" com cache por arquivo, lista de
    publicados), chamada no `book_permission.py`, `books` na política do docente, rotas `GET /publicados` e
    `PUT /{id}/publicacao`. 9 testes novos; o teste antigo que esperava `books` recusado ao docente passou a esperar
    `reading` recusado. Bateria `tests/multi_user` inteira: 1105 passam; testes de livro compartilhado do upstream: 21.

- [ ] 4. **Parada:** mostro os testes passando e, com o backend reiniciado, você confere pelo "ver como" um professor:
  `/api/books` sem livro nenhum (nada publicado ainda) e sem poder criar.

## Bloco B: a tela

- [x] 5. Publicação na ficha (D3)
  - `PublicacaoNaFicha.tsx` no modal da ficha (da vitrine), ao lado da "Capa": interruptor "Publicado para professores
    e gestores" e o motivo quando não dá.
  - Selo "Publicado" sobre a capa na estante, só para o admin (`LivroNaPrateleira`).
  - _Requirements: R3 · Design: D3_
  - 28/12, a pedido: botão "Publicar para professores" na barra lateral do livro (abaixo da ficha, só admin, sincronizado com a ficha) e "Exportar Markdown" escondido de quem não é admin. Testes em `edutrilha-livros-publicacao.spec.tsx`.
  - 28/12, a pedido: título do livro editável na ficha (`book.title`, rota `PUT …/titulo`, só admin, não mexe em revisão) e título inteiro na barra lateral.
  - 28/12, a pedido: "Reconstruir livro" foi para "Opções avançadas" no fim da barra (digitar RECONSTRUIR) e "Forçar nova geração" e o ↻ do bloco pedem confirmação (`AcaoPerigosa.tsx`); barrinha do bloco sempre visível para quem edita. "Alagoas" tirado do título e da abertura do MT e da abertura do LP, à mão (cópia em scratchpad/antes-alagoas); nos livros de questões ficou só como cenário dos textos.

- [x] 6. Área de aprendizagem para professor e gestores (D4)
  - `CaminhosDoProfessor.tsx`: os quatro cartões. Livros ativo; Prática ativo para quem tem turma e desabilitado com
    "Para quem tem turma" para quem não tem; Trilha de Domínio e Leitura imersiva desabilitados com "Disponível nos
    períodos de formação".
  - Chamadas: `CategoryNavigation.tsx` (a linha do fork passa a olhar a superfície `books`) e `LearningDashboard.tsx`
    (`<CaminhosDoProfessor />` no topo e `LearningCreateMenu` dentro de `<SoAdmin>`). Duas linhas na lista do fork.
  - _Requirements: R6, R6a, R7, R8 · Design: D4, D6_

- [x] 7. Testes de front (`web/tests/edutrilha-livros-publicacao.spec.tsx`)
  - quatro cartões com dois desabilitados, e a Prática conforme a turma;
  - sem "Nova atividade" para o professor; admin continua com tudo;
  - interruptor de publicação na ficha (liga, desliga, mostra o motivo do 409);
  - guardas de sync do `CategoryNavigation` e do `LearningDashboard`.
  - _Design: D7_

  - Feito 28/12 (5–7): `publicacao.ts`, `PublicacaoNaFicha.tsx` (no modal da ficha), selo "Publicado" na estante só
    para o admin, `CaminhosDoProfessor.tsx`, `aprendizagemEscondida` (`home-guiada.ts`), chamadas no
    `CategoryNavigation.tsx` e no `LearningDashboard.tsx` (cartões, `LearningCreateMenu` e `LearningWays` dentro de
    `<SoAdmin>`). 8 testes de front novos; o teste da vitrine que pegava a 1ª chamada passou a pegar a da ficha pela
    URL. Front inteiro: 2107 passam; 3 falhas antigas (`chat-messages` e `sidebar-lazy-history`) falham igual sem
    estas mudanças.

  - 28/12, na conferência: o admin no "ver como" via edição (servidor o tratava como admin). Corrigido: na prévia, os
    livros seguem o perfil visto (`permissao_da_previa`, chamadas em `book_access.py`). 3 testes novos; 1441 passam.

- [ ] 8. **Parada:** você publica um livro no local pela ficha e confere pelo "ver como" professor: o menu
  "Aprendizagem", os quatro cartões, a estante só com o publicado, ler, responder o quiz e não achar como criar.

## Bloco C: cota da pergunta sobre a página

- [x] 9. Pergunta sobre a página na cota (D5)
  - Teste com o modelo simulado: uma pergunta sobre a página de um livro publicado, feita por um professor, aparece no
    medidor de cota dele.
  - Se não aparecer, paro e trago o achado antes de mexer em qualquer coisa.
  - _Requirements: R4 · Design: D5_
  - 28/12: **a cota conta** (teste novo: o turno da página passa por `verificar_turno`). **Achado:** o tutor não lê a
    página do livro publicado. `build_book_context` (`deeptutor/book/context.py`) procura o livro só no acervo da
    própria conta (`get_book_storage()`); para o professor, o livro do admin dá `book_not_found` e o contexto vem vazio.
    A pergunta funciona, mas a resposta sai sem a página.
  - Corrigido 28/12 com ok do Thiago: `build_book_context` busca o livro que não está no acervo da conta por
    `acervo_compartilhado` (`livros/publicacao.py`, via `resolve_book`, a mesma regra do leitor). Teste: o professor vê o
    texto da página publicada e continua sem nada do livro escondido; guarda de sync. Uma linha na lista do fork.
    Bateria de multi_user, livros e contexto: 1620 passam; 2 falhas antigas em `test_regenerate.py` (falham igual sem
    a mudança).

## Bloco D: levar os livros à produção (script)

- [x] 10. Script `livros/scripts/levar_livros_prod.py` (D1)
  - Plano por padrão; `--executar` envia; `--substituir` guarda a pasta antiga com sufixo `.anterior-<data>`.
  - Pacote sem `progress.json`; troca `/Users/…/data/knowledge_bases/` por `/app/data/knowledge_bases/` em
    `pages/*.json` e `exploration.json`; para se sobrar `/Users/`.
  - Cópia de segurança da pasta `book/` da produção em `~/backups/livros-<data>.tgz` antes de enviar.
  - Confere no plano o nome do contêiner e a pasta `/app/data`; para se não achar.
  - Testes (`tests/multi_user/test_edutrilha_levar_livros.py`): pacote, troca de caminhos, parada com `/Users/` e plano
    sem chamar o ssh.
  - **Parada:** mostro o plano dos 4 livros do 9º contra a produção (só leitura, nada enviado).
  - _Design: D1, D7_
  - Feito 28/12: script e 6 testes. Plano contra a produção: 0 livros lá; MT série 874 KB (263 caminhos trocados),
    LP série 626 KB (241), MT questões 764 KB, LP questões 525 KB; nenhum `/Users/` sobrando; nada enviado.
    `--substituir` guarda a pasta antiga em `/app/data/user/workspace/livros-anteriores/<data>/` (fora da pasta de
    livros, para não ser listada como livro).
  - **Incidente (28/12):** na 1ª versão, os defaults `executar=subprocess.run` e `acervo=ACERVO_LOCAL` eram fixados na
    definição, e o simulador dos testes não pegava. Os testes pararam antes do ssh (livro "não encontrado no local");
    conferido na produção, só leitura: pasta de livros vazia, nenhum `livros-*.tgz`, nada criado. Corrigido (lidos na
    hora da chamada) e os testes ganharam trava: servidor inexistente e `subprocess.run` que falha.

## Bloco E: fechamento e produção (cada passo com ok)

- [ ] 11. Fechamento local
  - Rodar os testes novos, os da vitrine, da capa e do acervo; tsc sem erro.
  - Lista do fork conferida (três arquivos do upstream).
  - Commit só com o seu ok.
  - _Requirements: critérios de aceite 1–6 · Design: D6, D7_

- [ ] 12. **Parada:** deploy do código (esta spec, a vitrine e a capa), com ok. Antes, o push.

- [ ] 13. Levar os 4 livros do 9º à produção (`--executar`), com ok. Os livros chegam escondidos.

- [ ] 14. **Parada:** você confere como admin na produção (4 livros com capa na estante; ninguém mais vê). A publicação
  vem depois da revisão, livro a livro pela ficha, e a conferência final é pelo "ver como" um professor (D8, passos 4
  e 5).
