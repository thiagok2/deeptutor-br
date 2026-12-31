# Tarefas: ajustes de layout e UX

Status: aprovado pelo Thiago em 31/12/2026. Design aprovado em 31/12/2026 ([design.md](design.md)), com as propostas das
perguntas 1 e 2; a 3 virou um botão na linha do livro, ao lado de "Capítulos" (D6a).

Regras desta rodada:
- Só local; nada de commit, push ou deploy sem ok.
- Só tela: sem servidor, banco ou IA.
- Lógica e estilo no fork (`web/features/edutrilha/`, `theme.css`); no upstream só `data-et`, uma chamada ou uma linha,
  com "fork (EduTrilha)", registrados em `como-estender-o-fork.md` e com guarda.
- Cores no azul suave atual, sem degradê novo.
- Pontos de parada para você: tarefas 4, 8 e 12 (conferência na tela, no computador, no tablet e no celular).

## Bloco A: início

- [x] 1. Página `/inicio` e endereço raiz (D1)
  - `app/(workspace)/inicio/page.tsx` (fork) com `IrParaOInicio` em `features/edutrilha/painel/`: tela de carregamento
    (`CarregandoPagina`) e `router.replace(inicioDaConta(status, modo))` quando o status chega.
  - `inicio.ts`: `TELA_DO_INICIO = "/inicio"`; `destinoDoLogin` trata `/` e `/inicio` como padrão; `useInicio()`
    devolve `/inicio` enquanto o status não chega.
  - `web/next.config.js`: destino de `/` = `/inicio`, com "fork (EduTrilha)".
  - Testes: `destinoDoLogin` (`/`, `/inicio`, `next` explícito); `useInicio` antes do status; página `/inicio` faz
    `replace` para o painel certo de cada perfil; conta sem perfil vai ao chat.
  - _Requirements: R1.1, R1.2, R1.4, R1.5, R1.6, R6.2 · Design: D1_
  - Feito 31/12: `painel/IrParaOInicio.tsx` e `app/(utility)/inicio/page.tsx` (desvio pequeno do D1: no grupo
    `(utility)`, o mesmo dos três painéis, em vez de `(workspace)`). `inicio.ts`: `TELA_DO_INICIO`,
    `PEDIDOS_DO_INICIO` (`/` e `/inicio`) em `destinoDoLogin`, `useInicio()` devolve `/inicio` enquanto o status não
    chega. `next.config.js`: `/` → `/inicio` (uma linha, com "fork (EduTrilha)"). `CaminhoDeVolta` não aparece em
    `/inicio`. Testes: `web/tests/edutrilha-inicio.spec.tsx` (10, com a guarda do `next.config.js`); vizinhos (admin,
    gestor, professor, caminho de volta, rodapé) verdes, 72 ao todo; `build-wrapper.test` do upstream 7/7; `tsc` ok.
    No Tutor local: `/` → 307 `/inicio`; sem sessão, `/inicio` → `/login?next=%2Finicio`.

- [x] 2. Admin vendo uma pessoa gestora (D2)
  - `eGestorNoStatus`: admin com `ver_como.conta_id` e perfil `GESTOR_ESCOLAR` ou `GESTOR_REDE` conta como gestor.
  - Atualizar os testes que esperavam `/chat` nesse caso (`edutrilha-painel-do-gestor.spec.tsx`); conferir o menu "Ver
    como" (item "Painel" aparece).
  - _Requirements: R1.3 · Design: D2_
  - Feito 31/12: `eGestorNoStatus` reconhece o admin vendo pessoa `GESTOR_ESCOLAR` ou `GESTOR_REDE` (vendo pessoa sem
    perfil continua no chat). O modo segue a regra do gestor (modo professor → painel do professor). Testes atualizados
    em `edutrilha-painel-do-gestor.spec.tsx` e `edutrilha-painel-do-professor.spec.tsx` (esperavam `/chat`); dois
    novos do menu "Ver como" em `edutrilha-painel-do-admin.spec.tsx` (pessoa gestora vê "Painel" → `/painel-do-gestor`
    e "Voltar"; docente não vê). vitest do fork 393/393 (43 arquivos), com os 12 avisos de `act` que já existiam; `tsc`
    ok.

## Bloco B: padrão único e painéis

- [x] 3. Padrão único de tela (D3)
  - `features/edutrilha/brand/tela.ts`: `FOLHA_DA_PAGINA`, `TITULO_DA_PAGINA`, `TITULO_DA_SECAO`, `TITULO_DO_CARTAO`,
    `ETIQUETA`, `EXPLICACAO`, `CARTAO_COMPACTO` (com as medidas de celular e computador do D3).
  - `PAINEL_DA_PAGINA` vira apelido de `FOLHA_DA_PAGINA` (escolha da rede e lista de professores ganham o padrão).
  - `CabecalhoDaPagina({ titulo, etiquetas, acoes })` em `brand/`.
  - `brand/Dica.tsx`: botão "i" com dica que abre no mouse, no foco e no toque, e fecha com Esc ou toque fora.
  - Testes: `Dica` (abre, fecha com Esc, `aria-describedby`); `CabecalhoDaPagina` renderiza `<h1>` e etiquetas.
  - _Requirements: R3.1, R3.2, R3.3 · Design: D3_
  - Feito 31/12: `brand/tela.ts` (`FOLHA_DA_PAGINA`, `TITULO_DA_PAGINA` 22→26→30 px, `TITULO_DA_SECAO` 16/18,
    `TITULO_DO_CARTAO` 15/16, `ETIQUETA` 12/13 e `ETIQUETA_SUAVE`, `EXPLICACAO`, `CARTAO_COMPACTO` 76/88 px,
    `ICONE_DO_CARTAO` 36/40 px); `brand/painel.ts`: `PAINEL_DA_PAGINA = FOLHA_DA_PAGINA` (a ficha, a lista de
    professores, a escolha da rede e os três painéis já ganham a folha menor no celular); `brand/CabecalhoDaPagina.tsx`
    (`CabecalhoDaPagina` e `Etiqueta`); `brand/Dica.tsx` (abre com o mouse por cima e com o foco do teclado; clique ou
    toque fixa; Esc ou toque fora fecha; o foco que vem do clique não abre, ref `peloPonteiro`, porque o jsdom não dá
    `:focus-visible`). Testes: `web/tests/edutrilha-padrao-de-tela.spec.tsx` (7). vitest do fork 400/400 (44 arquivos);
    `tsc` ok.

- [ ] 4. Painéis no padrão, e parada para conferência (D3, D5)
  - Painel do gestor: `CabecalhoDaPagina` ("Painel" + rede como etiqueta + período); ferramentas em `CARTAO_COMPACTO`
    com uma linha de explicação, aviso curto "Sem dados de alunos." e exemplos na `Dica`; números com altura e fonte
    menores; parceiros no cartão compacto.
  - `itens.ts`: `AVISO_CURTO_DA_LEITURA`; a frase inteira vai para a dica.
  - Painel do professor e painel do admin: `CabecalhoDaPagina` e cartão compacto onde houver cartão alto.
  - Testes: o cartão mostra o aviso curto e não mostra a lista de exemplos; a dica mostra os exemplos e a frase
    inteira; os testes atuais dos três painéis verdes.
  - **Parada:** Thiago confere os painéis em 1440 × 900 (tudo sem rolar no gestor), em 768 e em 390.
  - _Requirements: R3.4, R4.1–R4.4 · Design: D3, D5_
  - Feito 31/12 (falta a conferência do Thiago): os três painéis com `CabecalhoDaPagina`, cartão compacto
    (`CARTAO_COMPACTO` + `CARTAO_ATIVO`/`CARTAO_FECHADO`, ícone 36/40 px), quadros de número no padrão
    (`QUADRO_DO_NUMERO`, número 24/28 px, altura 88/104 px) e "Uso por ano" com `TITULO_DA_SECAO`. Gestor: exemplos e a
    frase inteira do aviso na `Dica` (irmã do botão); aviso curto "Sem dados de alunos." à vista
    (`AVISO_CURTO_DA_LEITURA`). Admin: só o padrão; números clicáveis e botões do fim ficam para o pedido 2 abaixo.
    Achados na tela (capturas com Playwright e o Chrome local, contas de demonstração): (a) a `Dica` recebia `relative` e
    `absolute` juntos e o "i" caía para baixo do cartão → `className || "relative"`, com teste; (b) no tablet com a
    barra lateral aberta (folha de ~410 px) as 3 colunas pela janela (`md:`) espremiam os cartões → grades pela largura
    da folha (container query: `.et-folha` e `.et-grade-*` no `theme.css`, constantes `GRADE_*` em `tela.ts`).
    Resultado: 1440 × 900 do gestor mostra ferramentas, números, "Uso por ano" e todos os parceiros sem rolar; o login
    com `next=/` levou o secretário ao painel do gestor e a professora ao painel do professor (tarefa 1 conferida de
    ponta a ponta). Testes: gestor atualizado (aviso curto no cartão, exemplos e frase inteira na dica, sem botão dentro
    de botão); vitest do fork 402/402; `tsc` ok.

## Bloco C: celular e tablet

- [x] 5. Fundo e marca no celular (D4)
  - `theme.css`: `.et-fundo-ondas` e a faixa de cor do alto somem abaixo de 768 px (classe nova na faixa, em
    `BrandBackdrop`, fork).
  - `MarcaDeDesenvolvimento`: some no topo abaixo de 640 px (fica no rodapé).
  - `.et-topo-linha` abaixo de 640 px: 40 px de altura, título de 15 px com reticências. Rodapé: continua escondido no
    celular; no tablet, uma linha só (sem quebra).
  - Testes: nenhum de tela além dos atuais; medir na parada 8 (moldura do livro no celular perto de 150 px).
  - _Requirements: R2.1, R2.2 · Design: D4_
  - Feito 31/12: `et-fundo-faixa` na faixa de 3 px (`BrandBackdrop`) e `display: none` com as ondas abaixo de 768 px;
    `MarcaDeDesenvolvimento` com `max-sm:hidden`. `.et-topo-linha` no celular já mede 0 px (os pedaços dela somem ou
    vão para a página), então a regra de 40 px não foi preciso; no livro o título fica na linha do livro (34 px) e o
    texto começa a 164 px do alto (barra 44, linha 34, aviso 31, cabeçalho 55). Rodapé no tablet: estava em 3 linhas a
    768 px (77 px) e 2 a 900 px; agora uma linha (35 px) por container query (≤ 740 px sai o lema, o "© 2026" e a data
    do build, que fica no `title` do selo). Ganchos `et-rodape*` em `Footer.tsx` (upstream, já do fork). Testes em
    `edutrilha-faixa-curta.spec.tsx`; conferido em captura (gestor no celular e no tablet).

- [x] 6. Faixa "como gestor" curta (D4)
  - `VerComo.tsx`: `nomeCurtoDaRede` ("Rede Municipal de Maceió" → "Maceió"); abaixo de 640 px, uma linha com nome curto,
    ícone ⇄ e ícone ↩ (`aria-label` e `title`); "Vendo como Helena · Docente" na mesma forma curta. Acima de 640 px, igual
    a hoje.
  - Testes: `nomeCurtoDaRede`; os ícones têm nome acessível; a forma longa continua no computador.
  - _Requirements: R2.3 · Design: D4_
  - Feito 31/12: faixa com `data-et-faixa`, `max-sm:flex-nowrap`; nome longo `max-sm:hidden`, curto `sm:hidden`; ações
    com ⇄ (`ArrowLeftRight`), ↩ (`Undo2`) e 🔀 (sortear), texto `max-sm:sr-only` (nome acessível) e dica pelo `Tooltip`
    do upstream (não `title`: o guarda `native-button-title` do upstream recusa `title` nativo). Testes em
    `edutrilha-faixa-curta.spec.tsx`; os antigos (`papel-e-normas`, `home-guiada`) seguem verdes. Sem captura: não há
    senha de admin local para entrar no "ver como".

## Bloco D: leitura do livro

- [x] 7. Ganchos no upstream do livro (D6, D7)
  - `BooksRoute.tsx`: `data-et-livro` na raiz; `&& mostrarAtividadeDoLivro(canEditBook)` e
    o envoltório `<AtividadeNaLinhaDoLivro naLeitura={displayView === 'reader'}>` na barra do gerador (D6a);
    `data-et="livro-aviso"` no aviso compartilhado; `<BarraDoLivro … />` junto do `BookCrumb` (ela se coloca no lugar de ações da linha do título, `PageBarSlot
    name="actions"`, sem linha nova).
  - `BookSidebar.tsx`: `data-et="livro-capitulos"` nas duas `<aside>`.
  - `PageReader.tsx`: `data-et="livro-cabecalho"`, `"livro-corpo"`, `"livro-rodape"`.
  - `features/edutrilha/livros/`: `mostrarAtividadeDoLivro(podeEditar)`; `BarraDoLivro` (botão "Capítulos" só abaixo
    de 768 px, com gaveta da lista, marcado e visitado, e tocar abre o capítulo e fecha; e o lugar do botão da
    atividade); `AtividadeNaLinhaDoLivro` (portal para esse lugar na leitura; no lugar de sempre fora dela).
  - Conferir por que os livros publicados mostram a barra estando prontos (estado "interrompido"?) e registrar aqui.
  - Testes: `mostrarAtividadeDoLivro`; `AtividadeNaLinhaDoLivro` (no lugar na leitura, no lugar de sempre fora dela);
    `BarraDoLivro` ("Capítulos" abre, escolhe e fecha);
    `edutrilha-layout-ganchos.spec.ts`
    acha cada gancho nos 4 arquivos do upstream (com `next.config.js`).
  - _Requirements: R5.1, R5.5, R6.1 · Design: D6, D6a, D7_
  - Feito 31/12: `features/edutrilha/livros/LeituraDoLivro.tsx` (`mostrarAtividadeDoLivro`, `BarraDoLivro`,
    `AtividadeNaLinhaDoLivro`). Ganchos: `BooksRoute.tsx` (import, `data-et-livro`, `<BarraDoLivro>` depois do
    `BookCrumb`, envoltório da barra do gerador, `data-et="livro-aviso"`), `BookSidebar.tsx` (2 `<aside>`),
    `PageReader.tsx` (3 `data-et`). Achado: os livros do script estão `ready` (livro e capítulos), mas sem a
    `proposal` do gerador; o upstream via a etapa "Esboçar o plano" como rodando para sempre (falso "trabalhando").
    Desvios do D6/D6a, vindos dos testes e da tela: (a) a barra não sai da página, fica montada e `hidden` quando
    `mostrar` é falso, porque o teste do upstream `book-deep-link-loading` conta com o componente montado;
    (b) `mostrarAtividadeDoLivro(podeEditar, detail)`: só quem edita, e só com trabalho de fato (livro não pronto,
    geração rodando ou capítulo não pronto); um capítulo sendo refeito num livro pronto continua aparecendo;
    (c) a gaveta de capítulos reaproveita a lista do upstream (CSS `[data-et-capitulos="aberto"]`), sem copiar
    propriedades; fecha ao escolher capítulo, com Esc e tocando fora. Testes:
    `web/tests/edutrilha-leitura-do-livro.spec.tsx` (11, com a guarda dos ganchos).

- [x] 8. Estilo da leitura, e parada para conferência (D6)
  - `theme.css`, dentro de `[data-et-livro]`: aviso como linha discreta de 12 px; cabeçalho do capítulo com folga de
    10 px e título de 22 px (18 px no celular); corpo com 24/16 px (8/8 px no celular); folha `min(100%, 92ch)` com
    folga `2rem 3rem` (16 px nas laterais no celular, sem a sombra de pilha); cabeçalho e rodapé na mesma largura;
    lista de capítulos com 208 px e escondida abaixo de 768 px; rodapé com 56 px de folga embaixo no celular (botão
    "Chat").
  - Botão da atividade na linha do livro (`.et-atividade-na-linha`): 32 px, sem borda, largura automática, rótulo
    curto e contagem; detalhes alinhados à direita (32 rem); no celular só a bolinha e a contagem.
  - Conferir que o chat e a Leitura imersiva não mudam (R5.7).
  - **Parada:** Thiago confere o livro em 1440 × 900 (primeira linha a até cerca de 220 px), em 768 e em 390.
  - _Requirements: R2.4, R5.1, R5.2, R5.3, R5.4, R5.6, R5.7 · Design: D6, D6a_
  - Feito 31/12 (falta a conferência do Thiago): estilo no `theme.css`, preso a `[data-et-livro]`. Desvio do D6: a
    lista vira gaveta abaixo de **1024 px** (não 768): no tablet, a barra lateral do app (~270 px) mais a lista
    (208 px) deixavam ~250 px de texto. O botão "Capítulos" só existe abaixo de 1024 px (`.et-botao-capitulos` com
    `!important`, porque o estilo dos botões da barra do topo do upstream vencia o `md:hidden`). Rodapé com 8 rem à
    direita (≥ 768 px) para o botão "Chat" não cobrir o "Próximo capítulo"; no celular, 3,75 rem embaixo.
    Medido nas capturas (Playwright + Chrome, professora de demonstração): primeira linha do texto a ~170 px do topo
    no computador (meta 220) e no celular; tablet com uma coluna de texto confortável; gaveta abre e fecha.
    Suíte inteira da tela: 2.209 verdes, 3 falhas que já existiam (chat-messages 2, sidebar-lazy-history 1); `tsc` ok.
    Para a conferência (cortes possíveis, R2.5): no celular, a etiqueta "NÍVEL 2 · EDUTRILHA" das questões ocupa uma
    coluna e espreme o enunciado; as barrinhas ↑ ↓ dos blocos ficam por cima do texto; no computador, o título do
    livro na barra do topo encosta no logo central quando a janela não é larga.

## Bloco E: fechamento

- [x] 9. Registro no fork
  - `specs/docs/como-estender-o-fork.md`: os arquivos do upstream (`next.config.js`, `BooksRoute.tsx`,
    `BookSidebar.tsx`, `PageReader.tsx` e, pelo corte 11d, `BlockRenderer.tsx` e `QuizBlock.tsx`), com o motivo e o
    teste de guarda.
  - Um parágrafo sobre o padrão de tela (`brand/tela.ts`): tela nova do fork usa o padrão; tela antiga passa a usar
    quando for mexida (R3.4).
  - _Requirements: R3.4, R6.1 · Design: D3, D7_
  - Feito 31/12: 7 linhas na tabela (next.config, BooksRoute, BookSidebar, PageReader, BlockRenderer, QuizBlock,
    Footer) e o parágrafo "Padrão de tela" antes do inventário de rotas.

- [x] 10. Suítes e tipos
  - vitest do fork e `tsc` verdes, exceto as falhas que já existiam (sidebar-lazy-history 1, chat-messages 2).
  - _Design: D8_
  - Feito 31/12: vitest inteiro 2217 de 2220 (as 3 de antes); `tsc` 0; `npm run test:node` 1440 de 1443: os 3 guardas
    do upstream (`architecture-contracts` storage e tooltip, `native-button-title`) já falhavam por arquivos antigos
    do fork; esta spec somava 2 casos (o `role="tooltip"` da `Dica` virou `data-et="dica"`; os `title` da faixa
    viraram `Tooltip`) e ficou sem nenhum caso novo. Os avisos de `act` (contexto, home do gestor, gestor-professor) já
    existiam no HEAD. Limpar os casos antigos dos guardas fica para outra spec.

- [ ] 11. Cortes pedidos na conferência
  - Cada corte que Thiago pedir nas paradas 4 e 8 vira um item aqui antes de ser feito (R2.5).
  - _Requirements: R2.5_
  - Parada 4 (31/12), pedidos do Thiago:
    - [x] a. Números clicáveis nos painéis. Admin: Usuários → `/admin/users`, Ativos em 7 dias → `/professores`, Bases
      → `/knowledge-bases`, Questões → `/banco-de-questoes`, Parceiros → `/partners` (`destino` em `WIDGETS`). Gestor:
      os quatro números → Equipe e cota (`/professores`), só quando `acoes.equipe`. Link que cobre o quadro
      (`LINK_QUE_COBRE`, `QUADRO_CLICAVEL` em `tela.ts`), com o "i" do gestor por cima (`z-10`), sem botão dentro de
      link. Testes nos dois painéis.
    - [x] b. Painel do admin sem os botões do fim ("Ver como … sorteado", "Administração"): o "ver como" segue no menu
      do usuário. (Era o pedido 2 abaixo.)
    - [x] c. Painel do professor: "Para o dia a dia" no topo, antes dos especialistas (conferido na captura).
    - [x] d. Livro no celular: o nível da questão ("Nível 2 · EduTrilha") sobe para acima do enunciado,
      que fica com a largura toda (`data-et="questao-topo"` em `QuizBlock.tsx`); a barrinha ↑↓ deixa de
      aparecer para quem só lê (`BooksRoute.tsx` passa mover/trocar tipo só com `canEditBook`; antes passava
      funções vazias) e, para quem edita, entra no fluxo acima do bloco (`data-et="bloco-acoes"` em
      `BlockRenderer.tsx`). Guardas em `edutrilha-leitura-do-livro.spec.tsx`; 444/444 (fork + book),
      tsc 0; os 12 avisos de `act` (contexto, home do gestor, gestor-professor) já existiam no HEAD.
      Conferido na captura do celular (professora).
    - [x] e. Livro (conferência em prod, 31/12): o aviso "Livro compartilhado (somente leitura)…" sai do alto e vira um
      "i" ("Sobre este livro", `Dica`) na linha do livro, ao lado de "Capítulos" (`BarraDoLivro` recebe `compartilhado`
      e `podeEditar`; a faixa do upstream fica no código, escondida pelo `theme.css`). No celular o "Chat" flutua por
      cima do texto, logo acima do rodapé (`data-et="livro-chat"` em `BooksRoute.tsx`), e o rodapé perde a folga de
      3,75 rem. O texto do capítulo começa a 129 px do alto (antes 164) e o corpo ganha cerca de 90 px. Testes em
      `edutrilha-leitura-do-livro.spec.tsx` (455 de 455 com os do livro), `tsc` 0; conferido em captura.
    - Leitura imersiva: fica para depois (pedido do Thiago); nada dela nesta spec além do cartão do painel.
    - Livros: ainda sem mudança visível; é o bloco D (tarefas 7 e 8).
    - vitest do fork 404/404; `tsc` ok.

- [ ] 12. Conferência final e commit (com ok)
  - Thiago confere o conjunto no computador, no tablet e no celular.
  - Commit só desta spec (sem `livros/` nem os `tasks.md` de outras specs), com ok. Push e deploy em passos separados,
    cada um com ok.
  - Commit 670a196cc feito 31/12 com ok do Thiago (só os arquivos desta spec); push e deploy feitos 31/12 (rollback-20261231). Falta: conferência final em prod (livro, faixa
    curta com login de admin).

## Próximos pedidos (31/12, depois da tarefa 4)

Pedidos do Thiago com captura de tela, para decidir o caminho (esta spec ou uma nova) quando a tarefa 4 terminar:

1. **Equipe e cota:** buscar no EduTrilha (pelo banco) **todos** os professores, não só quem tem conta no Tutor, e
   destacar, em ordem, quem já acessou o Tutor. Hoje a lista mostra só as contas do Tutor (4 na rede de Maceió).
2. **(Feito 31/12, tarefa 11a e 11b.)** **Painel do admin:** os números (Usuários, Ativos em 7 dias, Bases de conhecimento, Questões no banco, Parceiros)
   viram links para as áreas deles, e saem os botões do fim ("Ver como professor sorteado", "Ver como gestor
   sorteado", "Administração").
