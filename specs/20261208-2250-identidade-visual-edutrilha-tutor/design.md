# Design Document: identidade visual do EduTrilha Tutor

> Status: aprovado em 09/12/2026. Requisitos em [requirements](requirements.md).

## Overview

Troca de marca sem mexer em layout, menus ou fonte. Três frentes:

1. **Nome**: "EduTrilha Tutor" em todo texto de tela, com o idioma fixo em português.
2. **Imagens**: símbolo e logotipo do EduTrilha no lugar dos atuais.
3. **Cores**: azul `#2563EB` como cor principal em todos os temas.
4. **Carregamento**: o livro que folheia do EduTrilha, no lugar do círculo girando.

**Mesma identidade nos dois sistemas.** O EduTrilha (`sis2tea-frontend`) é a
fonte de tudo: os SVGs, a paleta e o livro vêm de lá, copiados para
`web/features/edutrilha/brand/` com a origem anotada, e não redesenhados. O
EduTrilha só tem três imagens (`favicon.svg`, `logo.svg`, `login-bg.svg`) e
nenhum GIF; o movimento dele é o livro, feito em CSS. Se o EduTrilha ganhar
mais recursos, o `LEIAME.md` dessa pasta diz como trazê-los.

**Alinhado ao frontend do DeepTutor (`web/`).** Segue o que o `web/AGENTS.md` e
as regras do projeto já exigem: camadas do `dependency-cruiser`, textos pelo
`t()` com a tradução no overlay, contratos gerados, e o mínimo de edições nos
arquivos do upstream.

A regra é a de [Como estender o fork](../docs/como-estender-o-fork.md): o que é
nosso fica em `web/features/edutrilha/` e `web/overlays/`; nos arquivos do
upstream entram só trocas de uma linha, cada uma listada lá.

## Componentes

### Marca

| Arquivo | Mudança |
|---|---|
| `web/features/edutrilha/brand/EduTrilhaMark.tsx` (novo) | símbolo "E" em degraus, em SVG, com o degradê `#1E40AF` → `#3B82F6` (de `sis2tea-frontend/public/favicon.svg`) |
| `web/components/branding/Logo.tsx` | `LogoMark` passa a usar o símbolo novo; `wordmark` padrão vira "EduTrilha", com "Tutor" em azul. O arquivo é da customização anterior do fork, não do upstream |
| `web/components/branding/Footer.tsx` | sem links de redes sociais; texto "EduTrilha Tutor"; aceita `onDark` para o fundo do login |
| `web/components/branding/Watermark.tsx` | removido, junto com `public/brand/logo-observatorio.svg` |
| `web/app/(utility)/about/page.tsx` | texto novo; sai a marca-d'água; entra o crédito "baseado no DeepTutor" (Apache 2.0) |

### Imagens

As telas do upstream carregam `color-logo.png`, `color-word.png` e
`black-logo.png` de `public/brand/`. Em vez de editar cada tela, **troco os
arquivos pelo mesmo nome**:

| Arquivo | Passa a ser |
|---|---|
| `color-logo.png`, `black-logo.png` | símbolo, colorido e em versão para fundo claro/escuro |
| `color-word.png`, `black-word.png` | logotipo "EduTrilha" (peso 900, `#0F172A`; branco no escuro) |
| `color-full.png`, `black-full.png` | símbolo + logotipo |
| `favicon-16x16.png`, `favicon-32x32.png`, `apple-touch-icon.png` | símbolo |
| `public/favicon.svg` | cópia do `favicon.svg` do EduTrilha |

Os PNGs são gerados do SVG com o `sharp`, que o Next já instala, por um
script `web/scripts/build-brand-images.mjs`. Assim a marca tem uma fonte só e
dá para refazer os arquivos.

O texto `alt="DeepTutor"` das telas do upstream (6 linhas em 5 arquivos) passa
a `alt="EduTrilha Tutor"`.

### Nome nos textos

| Onde | Mudança |
|---|---|
| `web/overlays/pt-BR.json` | nos 43 valores com "DeepTutor" e nos 2 com "Meu Tutor EPT", troca por "EduTrilha Tutor". As chaves, em inglês, não mudam |
| `web/app/layout.tsx` | título "EduTrilha Tutor", descrição em português, ícones novos |
| `features/chat/trace/TracePresentation.tsx` | nome padrão do agente "DeepTutor" → "EduTrilha Tutor" |
| `components/chat/home/AnswerModeMenu.tsx` | o filtro `matches("DeepTutor")` acompanha o mesmo nome |

Fica de fora: `co-writer/sampleTemplate.ts` (modelo de exemplo, não é marca) e os
catálogos em inglês e demais idiomas (a pessoa que escolher outro idioma vê o
texto original do upstream, o que o Requisito 1.2 admite).

### Idioma fixo em português

| Arquivo | Mudança |
|---|---|
| `web/features/edutrilha/language.ts` (novo) | `FORCED_LANGUAGE = "pt"` |
| `web/features/settings/store.ts` | a leitura do idioma da interface devolve o idioma fixo, ignorando o que estiver guardado no navegador ou no servidor |
| `web/components/settings/SettingsOverview.tsx` | o seletor "Interface language" fica desabilitado, mostrando só "Português", com a dica "O Tutor está disponível só em português" |
| `web/app/layout.tsx` | `lang="pt-BR"` |

O idioma das respostas da IA (`responseLanguage`) é outra configuração e **não
muda**. Os catálogos dos outros idiomas continuam no código, para o sync com o
upstream não conflitar; só não dá mais para escolhê-los. Isso fecha o
Requisito 1.2 por inteiro: sempre português.

### Carregamento: o livro

O livro de `TrocandoDeEscola` e do `index.css` do EduTrilha (capa que abre,
três folhas que viram em laço, sombra na lombada, `prefers-reduced-motion`).

| Arquivo | Mudança |
|---|---|
| `web/features/edutrilha/brand/LivroCarregando.tsx` (novo) | o desenho (capa, miolo, três folhas), com o logotipo na capa e o símbolo nas páginas |
| `web/features/edutrilha/brand/livro.css` (novo) | as regras `.livro-*`, com as cores em valores fixos (o Tutor não usa as classes `brand-*` do Tailwind do EduTrilha) |
| `web/components/chat/home/SessionLoadingView.tsx` | o logotipo com o círculo girando dá lugar ao livro, em tamanho menor; mantém o botão de cancelar, a dica e o erro |
| `web/app/(auth)/layout.tsx` e a verificação inicial de sessão | o livro, em tamanho grande, enquanto o Tutor confere se a pessoa está entrada |

Textos: "Abrindo o EduTrilha Tutor…" e "Carregando a conversa…", no overlay. O
movimento respeita quem pediu menos animação: o livro fica aberto e parado.
Os outros indicadores pequenos (botões, listas) continuam como estão: o livro
é para esperas que ocupam a tela.

### Cores

Um arquivo novo, `web/features/edutrilha/theme.css`, importado em
`app/layout.tsx` logo depois de `globals.css`. Como não fica dentro de
`@layer`, ele vence o `globals.css` sem editá-lo.

| Tema | Mudança |
|---|---|
| Padrão (`snow`) | neutros slate do EduTrilha: fundo `#F8FAFC`, texto `#0F172A`, bordas slate; primária `#2563EB` |
| Creme (`:root`) | primária terracota → `#2563EB`; `--ring` junto |
| Escuro (`.dark`) | primária → `#3B82F6`, com texto escuro (contraste 5,0:1) |
| Vidro (`.theme-glass`) | roxo → `#3B82F6` |

Contraste: `#FFFFFF` sobre `#2563EB` dá 5,2:1. Os pares de cada tema são
conferidos em teste. Sobram três arquivos com o terracota ou o roxo escritos
direto (`ThemePreviewCard`, `ContextBudgetChip`, `PartnerAvatar`), que eu troco
pelas variáveis.

### Entrada

`app/(auth)/layout.tsx` troca a marca-d'água pelo fundo do login do
EduTrilha (`login-bg.svg`, azul e índigo com ondas, copiado para
`public/brand/`). O cartão do formulário continua claro. O título e o rodapé,
que ficam sobre o fundo escuro, passam a ser brancos. Vale para login e
cadastro, que usam o mesmo layout.

## Testes

- Overlay: nenhum valor contém "DeepTutor" nem "Meu Tutor EPT" (exceto o crédito da página "Sobre").
- `Logo`: mostra "EduTrilha" e "Tutor"; `Footer`: nenhum link com `href="#"`.
- `theme.css`: cada tema tem contraste de pelo menos 4,5:1 entre `--primary` e `--primary-foreground`.
- Nenhum arquivo do Observatório em `public/brand/` e nenhuma referência a ele no código.
- Título da aba e ícones no `layout.tsx`.
- Idioma: com `en` guardado no navegador, a interface sai em português; o seletor está desabilitado.
- Livro: renderiza com o texto de status (`role="status"`) e sem animação quando há preferência por menos movimento.
- Suíte existente, tipos e build sem falhas novas; `architecture:check` e `contracts:check`.
- Conferência visual sua, no navegador: login, barra lateral, chat vazio, "Sobre" e os quatro temas.

## Arquivos do upstream alterados

`app/layout.tsx` (título, ícones, import do CSS), os `alt` em `AppShell.tsx`,
`ClassicSidebarShell.tsx`, `ChatWorkspace.tsx` e `SessionLoadingView.tsx`,
`TracePresentation.tsx`, `AnswerModeMenu.tsx`, `SessionLoadingView.tsx`, `settings/store.ts`, `SettingsOverview.tsx` e os três arquivos de cor acima.
Todos entram na lista de [Como estender o fork](../docs/como-estender-o-fork.md).

## Mudanças durante a implementação

- **Livro depois do login:** `features/edutrilha/EntrandoNoAmbiente.tsx` mostra o livro por cerca de 5 s ("Abrindo o seu ambiente…", "Reunindo as suas turmas…", "Preparando os seus estudantes…", "Quase pronto…"), com o nome da pessoa, e então segue para a tela pedida. Com preferência por menos movimento, dura 1,8 s. O tempo é de apresentação: os dados reais virão com a integração.
- **Tom do produto (ajustado em 09/12/2026):** o foco imediato é a aprendizagem e as **trilhas do saber**; o EduTrilha é parceiro do professor e, de forma discreta, ajuda a rede nos desafios do SAEB e do IDEB. Por isso o SAEB e o IDEB não aparecem soltos (rodapé, título, lateral): só uma frase na página "Sobre". Não há mais ENEM, vestibular nem "Parceiros" de preparação de estudantes no código.
- **Links do upstream escondidos** (`features/edutrilha/upstream-links.ts`): em Configurações › Sobre saem GitHub, documentação e SiliconFlow. O crédito ao DeepTutor continua em texto na página "Sobre" e no `LICENSE`.
- **Cores fixas:** só o `ThemePreviewCard` foi trocado. `ContextBudgetChip` e `PartnerAvatar` usam o roxo e o terracota como cores de série de dados, não como cor do tema, e ficaram como estão.
- **`AnswerModeMenu`:** o filtro `matches("DeepTutor")` é termo de busca e não foi alterado.
- **Overlay:** além dos 43 textos que já existiam, 72 do catálogo `pt` do upstream foram sobrescritos; endereços `HKUDS/DeepTutor` e o agradecimento à SiliconFlow ficaram com o nome original.
- **PNGs:** `black-*` são monocromáticos (as telas do upstream os invertem no tema escuro); `color-word` é azul `#2563EB` para ler nos dois temas.

- **Só o tema claro, por enquanto** (pedido de 09/12/2026): `features/edutrilha/theme.ts` fixa o tema claro do EduTrilha (`snow`). Creme, escuro e vidro continuam no código e não são aplicados nem oferecidos; `FORCED_THEME = null` os reabre. O escuro volta quando a identidade clara estiver consolidada.
- **Rodapé e fundo da marca na área de conteúdo:** `BrandBackdrop` (véu azul no canto, símbolo grande e esmaecido na lateral, "EduTrilha" na vertical na borda direita) e o `Footer` agora ficam no `AppShell`, sob todas as telas.
- **Cartão de patrocínio** (`ModelGoPromoCard`, modelgo.ai) escondido pelo mesmo interruptor dos links do upstream.

- **Mais cor (09/12/2026, depois de ver o resultado no navegador):** o véu e o símbolo esmaecido não apareciam, porque o corpo do chat tem fundo opaco. `BrandBackdrop` agora põe o fundo **por cima** do conteúdo, sem capturar clique e com `mix-blend-multiply`: um brilho e uma onda no estilo do login e, por cima, **uma trilha com estações** (`fundo-claro.svg`: linha sinuosa tracejada com seis paradas, em azul claro), mais uma faixa de cor de 3 px no alto, um véu azul no canto e "EduTrilha Tutor" na vertical, esmaecido, na borda direita. Uma barra lateral escura, que tentei antes, destoava do tema claro e foi tirada. Os painéis laterais que abrem e fecham (visualizador à direita, barra lateral e sua versão recolhida) ganharam a faixa de cor no alto e a borda azul-clara, em `theme.css`. O rodapé da área de conteúdo é uma **faixa azul** (`<Footer brand />`, "EduTrilha Tutor · Trilhas do saber"). A saudação do chat é azul-marinho e o símbolo dela é o colorido.
- **Neutros do tema:** o layout "modern" (`features/ui-layout/modern/modern.css`) redefine o tema claro com cinzas quentes e especificidade maior; por isso o `theme.css` usa `html:root[data-ui-layout].theme-snow`. Lá, `--secondary` (barra lateral) é `#EFF6FF` e `--accent` (item ativo) é `#DBEAFE` com texto `#1E3A8A`.
- **Cache do `next/image`:** o logo do espaço de trabalho e o da barra lateral passam pelo `next/image`, que guarda a cópia em `.next/cache/images`; depois de refazer os PNGs é preciso limpar essa pasta e dar recarga forçada no navegador. Os ícones da raiz de `public/` (favicon, apple-touch) também são refeitos pelo script.

- **Depois de atualizar o frontend do EduTrilha (09/12/2026):** a base da marca não mudou (SVGs e CSS iguais). Entraram a imagem de prévia de link e o slogan "Cada estudante, uma trilha. Cada trilha, uma conquista.". O Tutor adotou: o **slogan no login** (segunda frase em amarelo-claro `#FDE68A`); uma **estação dourada** (a conquista, `#F59E0B`) na trilha do fundo; e uma **imagem de prévia própria** (`public/og-image.jpg`, 1200×630, ~57 KB, gerada pelo `build-brand-images.mjs`) anunciada em `app/layout.tsx` por Open Graph e Twitter. A prévia só é anunciada se a variável `SITE_URL` estiver definida (endereço completo é exigido pelas redes); ela entra na lista de variáveis do Coolify na publicação. A trilha do fundo ficou mais leve para não cansar.
- O EduTrilha tirou o rodapé "Pilares" de todas as telas; o rodapé do Tutor é outro (faixa com a marca) e foi mantido.

## Riscos

- A fonte (Geist e Lora) continua a do Tutor, porque a spec exclui trocá-la. O EduTrilha usa a fonte padrão do sistema; se a diferença incomodar na conferência visual, vira uma decisão à parte.
- Os PNGs do upstream voltam se um sync trouxer imagens novas com o mesmo nome. O teste que confere o hash dos arquivos acusa.
- Trocar "DeepTutor" por "EduTrilha Tutor" em frases como "Verificado pelo DeepTutor Vision Engine" pode soar estranho; revisamos as 43 na conferência visual.
- O terracota ainda aparece em temas guardados na preferência de quem já usou o Tutor. O CSS vale para todos, então eles já veem o azul.
