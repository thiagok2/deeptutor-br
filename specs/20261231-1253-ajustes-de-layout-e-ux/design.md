# Design: ajustes de layout e UX

Status: aprovado pelo Thiago em 31/12/2026, ficando com as propostas das três perguntas. Requisitos aprovados em 31/12/2026 ([requirements.md](requirements.md)).

Premissas:

- **Regra do fork:** a lógica e o estilo ficam em `web/features/edutrilha/` (componentes e `theme.css`). Nos arquivos
  do upstream entra só um atributo `data-et` ou uma chamada, com "fork (EduTrilha)", registrada em
  [como estender](../docs/como-estender-o-fork.md) e com teste de guarda.
- **Só tela.** Sem servidor, sem banco, sem IA.
- **CSS do fork ganha do Tailwind** sem `!important`: o `theme.css` é importado depois do `globals.css`
  (`app/layout.tsx`), e os seletores usam `[data-et-livro] [data-et="…"]` (dois atributos), mais forte que uma classe
  utilitária.

## Correção das medidas dos requisitos

As capturas de 31/12 estão em tela Retina (2×). Em px de CSS: o texto do livro começa a cerca de **290 px** do topo
(não 470), a lista de capítulos tem **232 px** (não 390) e os cartões de ferramenta do gestor têm cerca de **230 px**
de altura (não 390). As metas dos requisitos (primeira linha a até 220 px; cartões perto de 110 px; painel sem rolagem
em 1440 × 900) continuam valendo.

E uma correção de fato: o aviso "Não envie documentos com dados de alunos" **não** aparece na tela da Leitura imersiva
(esse gancho foi cortado na spec 20261229-0144 para facilitar o sync). Ele existe só no cartão. Por isso o D5 mantém
o aviso visível no cartão, em uma linha curta (o R4.2 é ajustado assim).

## O que o código já faz (conferido em 31/12, só leitura)

- **Endereço raiz.** `next.config.js` (upstream) redireciona `/` → `/chat` antes de tudo (os redirecionamentos do Next
  rodam antes do `proxy.ts`). Quem abre o domínio sem sessão vai a `/login?next=/chat` e, depois do login, ao chat:
  `destinoDoLogin` só troca o `next` padrão `/`. A marca da barra lateral (`brandHref = "/"`) cai no mesmo caminho.
- **Início.** `inicioDaConta` (fork) já manda admin, gestor e docente ao painel. O link "Início"
  (`CategoryNavigation`, `useInicio`) aponta para `/chat` enquanto o status não chega.
- **Admin vendo uma pessoa gestora.** O servidor já entrega o painel do gestor certo (`papel_da_tela` dá o papel da
  pessoa vista); só a tela (`eGestorNoStatus`) não reconhece esse caso.
- **Folha das páginas do fork.** `PAINEL_DA_PAGINA` (`brand/painel.ts`) é a folha usada pelos painéis, pela escolha da
  rede e pela lista de professores: `my-8`, `p-6 sm:p-8`, largura `100% - 2rem`. Os títulos `<h1>` são `text-2xl`
  (24 px) em cada tela, escritos à mão.
- **Fundo.** `BrandBackdrop` (fork) desenha as ondas (`.et-fundo-ondas`), a faixa de cor e a assinatura vertical (esta já
  some abaixo de 768 px).
- **Faixa "como gestor".** `FaixaVerComo` (fork, `VerComo.tsx`) quebra em duas linhas no celular.
- **Livro.** Tudo no upstream: `BooksRoute.tsx` monta a barra do gerador (`BookGenerationActivity`, "Esboçar o plano ·
  N capítulos") para qualquer livro aberto, o aviso de livro compartilhado (caixa azul), a lista (`BookSidebar`, 232 px,
  com modo recolhido em coluna de números) e o botão "Chat" (`absolute bottom-4 right-4`, por cima do rodapé).
  `PageReader.tsx` tem o cabeçalho do capítulo (`px-8 py-5`, título 26 px), o corpo (`px-8 py-8`), a folha
  (`max-w-[calc(78ch+8rem)]`, classe do fork `.et-folha-livro` com `padding: 3.5rem 4rem 4rem`) e o rodapé de virar
  página. A folha já encolhe a folga abaixo de 768 px (`theme.css`).

## D1. Um endereço de início: `/inicio`

Página nova do fork, `app/(workspace)/inicio/page.tsx`, que mostra a tela de carregamento (`CarregandoPagina`) e troca
para `inicioDaConta(status, modo)` assim que o status chega (`router.replace`, sem entrada no histórico).

- `next.config.js`: o destino de `/` passa de `/chat` para `/inicio` (**uma linha** do upstream). Assim o domínio, a
  marca da barra lateral e o `next` depois do login caem todos no início certo, logado ou não.
- `destinoDoLogin`: `/` e `/inicio` contam como "sem pedido" e viram o início da conta. Qualquer outro `next` (um livro,
  `/chat?session=…`) continua valendo (R1.5).
- `useInicio()`: enquanto o status não chega, devolve `/inicio` em vez de `/chat`, para o link "Início" nunca levar ao
  chat por engano (R1.6).
- `app/(workspace)/page.tsx` (upstream, `redirect("/chat")`) **não** é tocado: o redirecionamento do `next.config.js`
  roda antes dele.
- Conta sem perfil: `inicioDaConta` continua dando `/chat` (resposta 1).

## D2. Admin vendo uma pessoa gestora

`eGestorNoStatus` passa a reconhecer também o admin que vê uma pessoa com perfil `GESTOR_ESCOLAR` ou `GESTOR_REDE`.
Efeito: o início dele vira o painel do gestor (R1.3), e o menu "Ver como" mostra o item "Painel" nesse caso, como já
mostra no "como gestor da rede". O modo (gestor ou professor) segue a mesma regra do gestor; sem modo guardado, é
"gestor". Os testes atuais que esperam `/chat` nesse caso mudam para `/painel-do-gestor`.

## D3. Padrão único de tela (R3)

Um módulo do fork, `web/features/edutrilha/brand/tela.ts`, com as classes do padrão, e um componente
`CabecalhoDaPagina`:

| Nome | Uso | Celular (< 640) | Computador (≥ 1024) |
|---|---|---|---|
| `FOLHA_DA_PAGINA` | folha branca da página | margem 8 px, `p-4`, `my-3` | `p-8`, `my-6` |
| `TITULO_DA_PAGINA` | `<h1>` | 22 px, negrito | 30 px, negrito |
| `TITULO_DA_SECAO` | `<h2>` | 16 px | 18 px |
| `TITULO_DO_CARTAO` | título de cartão | 15 px | 16 px |
| `ETIQUETA` | rede, período, estado | 12 px, chip pequeno | 13 px |
| `EXPLICACAO` | linha de explicação | 13 px | 13,5 px |
| `CARTAO_COMPACTO` | cartão de ação | `p-3`, ícone 36 px | `p-4`, ícone 40 px, altura mínima ~96 px |

- `PAINEL_DA_PAGINA` vira um apelido de `FOLHA_DA_PAGINA`. Assim a escolha da rede e a lista de professores ganham o
  padrão sem mexer nelas (uniformidade).
- `CabecalhoDaPagina({ titulo, etiquetas, acoes })`: título grande e, na mesma linha ou logo abaixo, etiquetas
  pequenas (a rede vira etiqueta de 13 px, menor que o título do cartão).
- As cores seguem o azul suave atual. Não há degradê novo.
- Os três painéis usam o padrão nesta spec. As outras telas entram quando forem mexidas (R3.4).

## D4. Celular e tablet (R2)

Tudo no CSS do fork (`theme.css`) e em componentes do fork:

- **Fundo:** `.et-fundo-ondas` e a faixa de cor do alto somem abaixo de 768 px. A assinatura vertical já some.
- **Marca "Em desenvolvimento"** na barra do topo do celular (`MarcaDeDesenvolvimento`, fork) some abaixo de 640 px. Ela
  continua no rodapé.
- **Faixa "como gestor"** (`FaixaVerComo`): abaixo de 640 px, uma linha: nome curto da rede ("Maceió": tira "Rede
  Municipal de" e "Rede Estadual de"), ícone ⇄ "Trocar a rede" e ícone ↩ "Voltar à minha tela", com `aria-label` e
  `title`. O "Vendo como Helena · Docente" ganha a mesma forma curta. Acima de 640 px nada muda.
- **Cabeçalho e rodapé no celular** (pergunta do Thiago, 31/12). Hoje, no celular, o rodapé já some (`AppShell`, fork,
  abaixo de 768 px), mas o cabeçalho tem três camadas: a barra do upstream (☰, logo e nome, 44 px), a faixa "como
  gestor" (duas linhas, cerca de 56 px) e a linha do título da página (`.et-topo-linha`, fork, mínimo de 48 px). No
  livro, somam-se a barra do gerador (46 px), o aviso (cerca de 70 px) e o cabeçalho do capítulo: cerca de 310 px de
  moldura numa tela de 700 px, perto de 45%. Ajustes, todos no fork:
  - a barra do upstream fica com 44 px e perde só o selo "Em desenvolvimento" (acima);
  - a faixa "como gestor" fica em uma linha (cerca de 28 px, acima);
  - a linha do título da página fica com 40 px abaixo de 640 px, com título de 15 px e reticências;
  - nada de linha nova: os botões do livro entram na linha do título da página (D6);
  - o rodapé continua escondido no celular, e no tablet fica em uma linha só.

  Meta: no livro, a moldura passa de cerca de 310 px para cerca de 150 px no celular (barra 44, faixa 28, linha do
  título 40, aviso 16 e cabeçalho do capítulo 24, mais as folgas).
- **Sem rolagem lateral:** as folhas usam `w-[calc(100%-1rem)]` e `min-w-0`; as grades já caem para uma coluna.
  Thiago confere de 360 a 1024 px e pede cortes; cada corte vira tarefa (R2.5).

## D5. Painel do gestor compacto (R4)

Em `PainelDoGestor.tsx` e `itens.ts` (fork):

- **Cartões de ferramenta** (Livros, Leitura imersiva, Escrita com IA): ícone, título e **uma** linha de explicação
  (`line-clamp-2`), em `CARTAO_COMPACTO`. Os três com a mesma altura.
- **Exemplos** saem do cartão e vão para uma **dica**: ícone "i" no canto do cartão. Ele é um botão irmão do cartão
  (botão dentro de botão não é HTML válido), como o "i" dos números. A dica abre ao passar o mouse, no foco do teclado e
  ao tocar, e fecha com Esc ou ao tocar fora. Componente novo do fork: `brand/Dica.tsx`.
- **Aviso** da leitura fica **visível** no cartão, em uma linha curta e âmbar: "Sem dados de alunos." A frase inteira
  vai na dica (ver a correção acima).
- **Cartões de parceiro** (os de baixo) usam o mesmo cartão compacto, com a explicação em até duas linhas.
- **Números:** altura mínima de 132 px para cerca de 104 px, e o número de 34 px para 28 px.
- **Cabeçalho:** `CabecalhoDaPagina` com "Painel" em 30 px e a rede como etiqueta.
- **Meta:** em 1440 × 900, ferramentas, números e a primeira linha de parceiros aparecem sem rolar (R4.3). A soma
  estimada é de uns 700 px de conteúdo: cabeçalho 70, ferramentas 100, números 104, linha do alcance 24, "Uso por ano" 60
  e parceiros 96, mais as folgas.
- **Painel do professor e do admin:** recebem `CabecalhoDaPagina` e o cartão compacto onde houver cartão alto (R4.4).

## D6. Leitura do livro (R5)

Ganchos mínimos no upstream e todo o estilo no `theme.css`:

| Onde (upstream) | Gancho | Para quê |
|---|---|---|
| `BooksRoute.tsx`, div raiz | `data-et-livro` | escopo do CSS do livro (não vaza para o chat nem para a Leitura imersiva, R5.7) |
| `BooksRoute.tsx`, barra do gerador | `&& mostrarAtividadeDoLivro(canEditBook)` e o envoltório `<AtividadeNaLinhaDoLivro>` | some para quem só lê (R5.1); para quem edita vira botão na linha do livro (D6a) |
| `BooksRoute.tsx`, aviso compartilhado | `data-et="livro-aviso"` | vira linha discreta, sem caixa, 12 px (R5.2) |
| `BooksRoute.tsx`, junto do `BookCrumb` | `<BarraDoLivro … />` (ela mesma vai ao lugar de ações da linha do título) | botão "Capítulos" no celular (R5.5) e lugar do botão da atividade (D6a) |
| `BookSidebar.tsx`, `<aside>` aberta e recolhida | `data-et="livro-capitulos"` | 208 px no computador; some no celular |
| `PageReader.tsx`, cabeçalho, corpo e rodapé | `data-et="livro-cabecalho"`, `"livro-corpo"`, `"livro-rodape"` | folgas, largura, espaço do botão "Chat" |

Estilo (`theme.css`, dentro de `[data-et-livro]`):

- **Cabeçalho do capítulo:** `py-5` → 10 px; título 26 px → 22 px no computador e 18 px no celular.
- **Corpo:** `px-8 py-8` → 24 px / 16 px no computador; 8 px / 8 px no celular.
- **Folha (`.et-folha-livro`):** largura máxima `min(100%, 92ch)` (era `78ch + 8rem`); folga `3.5rem 4rem` →
  `2rem 3rem` no computador; no celular 16 px nas laterais, sem a sombra de pilha. As colunas do cabeçalho e do rodapé
  acompanham a largura.
- **Primeira linha do texto:** estimada em cerca de 180 px do topo no computador (meta de até 220 px, R5.3).
- **Celular:** a lista de capítulos some, e `BarraDoLivro` (fork) mostra "Capítulos" na linha do título. O botão
  abre uma gaveta por cima do texto com a mesma lista (título, marcado, visitado). Tocar num capítulo abre o capítulo e
  fecha a gaveta. O rodapé ganha 56 px de folga embaixo para o botão "Chat" não cobrir a navegação (R2.4).
- `mostrarAtividadeDoLivro(podeEditar)` mora em `web/features/edutrilha/livros/` e devolve `podeEditar`.

## D6a. A atividade do gerador vira um botão na linha do livro (pedido de 31/12)

A barra "Esboçar o plano · N/N capítulos" ocupa uma faixa inteira de 46 px. Thiago pediu outra forma de apresentação,
também para quem edita: "algo junto, por exemplo um botão perto dessa solução dos capítulos".

O que o upstream já faz: a barra só aparece com geração rodando, pausada ou interrompida, e some com o livro pronto. O
livro pronto da captura mostra a barra, então ele deve estar como "interrompido" (provavelmente porque foi montado pelo
script dos livros). A tarefa 7 confere isso e registra.

Nova forma, só na leitura (`displayView === 'reader'`):

- **Linha do título da página** (a do topo, que já mostra "Livros / título do livro"): o upstream tem nela um lugar
  para ações da página (`PageBarSlot name="actions"`, `components/layout/PageChrome.tsx`), o mesmo que o título do livro
  já usa (`BookCrumb` vai ao lugar `instance`). O componente do fork `BarraDoLivro` vai a esse lugar de ações, à
  direita, **sem criar linha nova**: no celular, o botão **"Capítulos"** (D6); para quem edita, o
  **botão da atividade** ao lado dele.
- **Botão da atividade:** 32 px, o indicador (bolinha), o rótulo curto ("Esboçar o plano", até cerca de 22 caracteres,
  com reticências), a contagem ("22/22") e Pausar ou Retomar como ícone. No celular, só a bolinha e a contagem.
- **Clicar no botão** abre a mesma camada de detalhes do upstream, presa à direita, com 32 rem de largura.
- **Sem faixa própria:** a área do livro não perde altura.
- **Nas outras telas do gerador** (criar, estrutura), a barra fica como no upstream, porque lá ela é o assunto da tela.
- **Quem só lê** não vê o botão (D6, `mostrarAtividadeDoLivro`).

Como, sem editar o componente do upstream nem copiar as propriedades dele:

- Em `BooksRoute.tsx`, o bloco atual da barra fica onde está, só envolvido por
  `<AtividadeNaLinhaDoLivro naLeitura={displayView === 'reader'}>…</AtividadeNaLinhaDoLivro>` (fork): duas linhas.
- `BarraDoLivro` (no lugar de ações da linha do título) cria um lugar marcado; `AtividadeNaLinhaDoLivro` desenha a barra nesse lugar com
  um portal do React quando `naLeitura` e o lugar existe. Fora da leitura, ou sem o lugar, desenha onde sempre esteve.
  O portal mantém os cliques, Pausar e Retomar ligados ao `BooksRoute` como hoje.
- O estilo compacto (`.et-atividade-na-linha` no `theme.css`): sem borda, largura automática, altura 32 px (a altura
  de 46 px do upstream vem em `style`, então essa regra precisa de `!important`, presa ao seletor do fork) e a camada
  de detalhes alinhada à direita.

## D7. Arquivos do upstream tocados

| Arquivo | Mudança | Guarda |
|---|---|---|
| `web/next.config.js` | destino de `/` = `/inicio` | teste lê o arquivo e acha `destination: "/inicio"` |
| `web/app/(workspace)/learning/books/BooksRoute.tsx` | `data-et-livro`, condição e envoltório da barra, `data-et` no aviso, `<BarraDoLivro>` | teste lê o arquivo e acha os 4 ganchos |
| `.../books/components/BookSidebar.tsx` | `data-et="livro-capitulos"` nas duas `<aside>` | idem |
| `.../books/components/PageReader.tsx` | 3 `data-et` | idem |

Todos entram na lista de [como estender](../docs/como-estender-o-fork.md). Um teste só,
`web/tests/edutrilha-layout-ganchos.spec.ts`, confere os ganchos, para que um sync que os apague acenda vermelho.

## D8. Testes (sem IA)

- `inicioDaConta`, `destinoDoLogin` e `useInicio`: `/inicio` conta como padrão; o admin vendo uma pessoa gestora vai ao
  painel do gestor; a conta sem perfil vai ao chat; o `next` explícito vale.
- Página `/inicio`: carregando, depois `replace` para o início (status simulado).
- `nomeCurtoDaRede`; faixa curta no celular com `aria-label`.
- `Dica`: abre no foco e no clique, fecha com Esc; o cartão mostra o aviso curto e não mostra a lista de exemplos.
- `mostrarAtividadeDoLivro`; `BarraDoLivro` ("Capítulos" abre, escolhe e fecha); `AtividadeNaLinhaDoLivro` desenha no lugar na leitura e no lugar de sempre fora dela.
- Ganchos do upstream (D7).
- Suítes atuais do fork (vitest) e `tsc` verdes, exceto as falhas que já existiam (sidebar-lazy-history 1, chat-messages 2).
- **Conferência na tela pelo Thiago** em 1440 × 900, tablet (768) e celular (390): parada própria em `tasks.md`.

## Perguntas

1. **Aviso da leitura:** fica visível no cartão como "Sem dados de alunos." (curto, âmbar), com a frase inteira na dica.
   Pode ser, ou prefere só na dica?
2. **Largura da folha do livro:** 92ch é perto de 15 a 17 palavras por linha, o limite confortável. Pode ser, ou quer
   mais larga?
3. **Barra do gerador para o admin:** continua aparecendo para quem edita (admin), já que é útil enquanto o livro é
   gerado. Pode ser? (Respondida em 31/12: a barra perde muita altura; virou um botão na linha do livro, ao lado de "Capítulos", D6a.)

## Respostas (Thiago, 31/12/2026)

Design aprovado sem resposta específica às perguntas: valem as propostas (aviso curto "Sem dados de alunos." no
cartão, com a frase inteira na dica; folha de 92ch; barra do gerador continua para quem edita).
Depois, sobre a pergunta 3: "essa barra perde muita altura, melhor outra forma de apresentação" → D6a. E em
seguida: "algo junto, por exemplo como um botão perto dessa solução dos capítulos" → botão na linha do livro.
