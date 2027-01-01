# Design: Leitura imersiva e Escrita com IA no padrão de tela do fork

Status: aprovado pelo Thiago em 01/01/2027, com a fileira de ajustes do leitor no rodapé do celular (D7). Requisitos aprovados em 31/12.

## Achados no código (01/01)

1. **Título escondido no computador.** O layout "modern" do upstream dobra o cabeçalho da página na barra do topo
   quando a barra mostra o nome exato da página. A regra fica em `features/ui-layout/modern/modern.css`:
   `main:has(.dt-page-bar[data-exact]) [data-page-header][data-level="1"] > :first-child` é recortada para 1 px.
   Por isso a Leitura imersiva perde ícone, título e descrição no computador. No celular a barra não aparece, e o
   cabeçalho volta. A lista da escrita não tem o nome exato na barra, então o cabeçalho dela aparece.
2. **PDF "transparente".** A página do PDF é branca (`PdfPage.tsx`, `bg-white`). O que aparece por cima é a camada de
   ondas do fundo do fork (`BrandBackdrop`, `.et-fundo-ondas`: `absolute inset-0 z-[5] mix-blend-multiply`), que fica
   acima da área central. O mesmo acontece na escrita: a onda passa sobre o texto. No livro e na conversa o fork só
   reduz a opacidade das ondas (`theme.css`), e a leitura e a escrita ficaram de fora.
3. **Letras pequenas.** São tamanhos fixos do Tailwind nos componentes do upstream (`text-[10.5px]` a
   `text-[12.5px]`: cerca de 190 ocorrências em `components/reading/**`) e nas folhas da escrita (`notes.css`:
   10 px, 11,5 px e 12 px).
4. **Serifa.** Os títulos da escrita usam `var(--font-serif)` (`notes.css`, `note-workspace.css`,
   `.dt-note-page-title`). O estado vazio da leitura usa `font-serif` (`LearningEmptyState`).
5. **Largura da escrita.** A coluna segue `--note-measure: 820px` (`note-workspace.css`), com 46 px de margem de cada
   lado. O corpo do texto tem 15 px.
6. **Barra do leitor.** O nome da coleção é limitado a `max-w-[220px]` (`ReadingBar.tsx`). Abaixo dela há uma
   segunda fileira (`TextUnitView.tsx`: `ReaderDisplayControls` com −, +, Aa, largura, tema, e ‹ ›).
7. **Nome "Caderno".** Vem das chaves "Learning notebook" e "Co-Writer" da tradução. O fork já tem a própria camada de
   tradução, `web/overlays/pt-BR.json`, que vence a do upstream.
8. **Menu lateral.** Em `components/sidebar/page-sections.ts` o `/co-writer` está na seção "Início", e não em
   "Aprendizagem".

## Decisões

### D1. Uma seção de CSS do fork, com escopo nas duas telas

As regras entram em `web/features/edutrilha/theme.css`, numa seção "Leitura imersiva e Escrita com IA (spec
20261231-2254)". Cada regra fica presa a um destes ganchos, que já existem no upstream:

- `.reading-v2` (lista e leitor da Leitura imersiva);
- `[data-reading-workspace]` (leitor);
- `.dt-note-workspace` (editor da escrita);
- a lista da escrita, pelo contêiner de `note-library.css`.

Nenhuma outra tela muda. Os menus e janelas que o upstream abre fora desses contêineres (portais) ficam como estão.

### D2. Fundo: sem ondas sobre o que se lê ou escreve (R6)

- No leitor e no editor, as ondas e a assinatura vertical somem:
  `main:has([data-reading-workspace]) > .et-fundo-ondas` e `main:has(.dt-note-workspace) > .et-fundo-ondas`, com
  `display: none`. Isso resolve o PDF e o texto da escrita.
- Nas listas (coleções, biblioteca, páginas), as ondas ficam com opacidade 0,3, como no livro.

### D3. Cabeçalho visível e com destaque (R2.1, R2.4)

- Nas listas da Leitura imersiva e da Escrita com IA, o recorte do upstream é desfeito só dentro de `.reading-v2` e
  da lista da escrita. Ícone, título e descrição voltam no computador.
- O botão principal continua na barra do topo, como o upstream faz.
- O `<h1>` ganha a escala do padrão (`TITULO_DA_PAGINA`): 22, 26 e 30 px, no azul do fork.
- A descrição fica com 14 px.
- Os estados vazios passam para a fonte sem serifa (`.reading-v2 .font-serif` → fonte do padrão).

### D4. Escada de letra mínima (R1)

Nos escopos da D1, os tamanhos fixos do upstream são remapeados por seletor de classe:

| Classe do upstream | Computador | Celular (≤ 640 px) |
|---|---|---|
| `text-[10px]`, `text-[10.5px]`, `text-[11px]` | 12 px | 12 px |
| `text-[11.5px]`, `text-[12px]`, `text-[12.5px]` | 13 px | 14 px |
| `text-xs` (12 px) | 13 px | 14 px |

- As folhas da escrita (`notes.css`: "Salvo", "Nesta página", "Adicionar ícone") recebem o mesmo mapa por classe.
- "Salvo" ganha contraste (cinza do padrão, não o cinza claro).
- A conferência é por medida, com o script `letras.cjs` do scratchpad: nenhum texto visível abaixo do mínimo nas duas
  telas, a 1440 e a 390 px.

### D5. Cartões do padrão (R3)

Nas coleções, na biblioteca de materiais e nas páginas da escrita, só por CSS, o link de cada item vira o cartão
claro do fork (as cores de `CARTAO_ATIVO`):

- borda azul suave e fundo branco para azul muito claro;
- realce ao passar o mouse;
- nome em 15 a 16 px, seminegrito, no azul do fork;
- linha de detalhe em 12 a 13 px.

A grade usa `auto-fill` com mínimo de 200 px: 2 a 4 por linha no computador e 1 no celular, com o ícone à esquerda e o
texto ao lado. A pasta sem cor escolhida ganha o tom azul do fork no lugar do cinza. Se o desenho da pasta não aceitar
cor por CSS, entra um atributo `data-et` no `FolderGlyph`, marcado e com teste.

### D6. Escrita: títulos, corpo e largura (R1.3, R2.3, R4.1)

- O editor passa a usar a fonte sem serifa do padrão: `--font-serif` é redefinida só dentro de `.dt-note-workspace` e
  da lista da escrita.
- Escala dentro da página:

| Elemento | Computador | Celular |
|---|---|---|
| Título da página | 32 px, negrito, azul do fork | 24 px |
| H1 do bloco | 24 px | 21 px |
| H2 do bloco | 20 px | 18 px |
| H3 do bloco | 17 px | 17 px |
| Corpo | 16 px, entrelinha 1,7 | 16 px |

- A coluna passa de `--note-measure: 820px` para `880px`, com corpo de 16 px (cerca de 80 caracteres por linha).
- No celular, a margem lateral do editor cai de 46 px para 16 px.

### D7. Leitor: nomes, folha e celular (R2.2, R4.2, R4.3, R5)

- **Nomes na barra.** O limite do nome da coleção passa de 220 px para 360 px no computador. O nome do material
  cresce com o espaço livre. O corte só acontece quando falta espaço, e o `title` do upstream segue com o nome
  inteiro.
- **Folha no celular.** A rolagem do leitor (`.dt-reader-scroll`, `px-5 py-6`) e a folha perdem margem. A coluna de
  texto fica com pelo menos 90% da largura, e a borda arredondada e a sombra saem no celular, como no livro do fork.
- **Uma barra no topo (R5.2), com ajuste.** A fileira de ajustes (−, +, Aa, largura, tema, ‹ ›) vai para baixo da
  tela no celular, fixa no rodapé do leitor, e não para dentro do "…".
  - Motivo: levar esses botões para o "…" obriga a reescrever o menu do upstream (`WorkspaceMenu.tsx`). Embaixo, só
    com CSS, o topo fica com uma barra só e os botões continuam a um toque, onde o polegar alcança, com ‹ › para
    passar de seção.
  - No computador nada muda.
  - Pergunta para o Thiago: vale essa troca?
- **Meta de altura.** No celular, a primeira linha do texto fica a no máximo cerca de 160 px do topo (hoje 224).
- **PDF no celular.** Com a folha sem margem, a página ganha cerca de 30 px de largura. O zoom do upstream (+, − e
  pinça) continua.
- **Companheiro.** No celular ele já fica fechado atrás de um botão. A conferência verifica que, aberto, ele cobre a
  tela e não reserva altura fechado. Se reservar, a correção é por CSS.

### D8. Nome e menu (pergunta 1)

- **Nome.** Em `web/overlays/pt-BR.json` (camada do fork, não é upstream):
  - "Learning notebook" e "Co-Writer" → "Escrita com IA";
  - a descrição → "Páginas para escrever e estudar com o Edu.".
  - As outras frases com "Co-Writer" ficam como estão (são de telas fechadas ao gestor ou de configuração).
- **Menu lateral.** Em `components/sidebar/page-sections.ts` (upstream), a entrada `/co-writer` sai de "Início" e
  entra em "Aprendizagem", logo depois da Leitura imersiva, com o mesmo filtro de política.
  - É a única edição em arquivo do upstream desta spec.
  - Recebe o comentário "fork (EduTrilha)", entra na lista de `specs/docs/como-estender-o-fork.md` e ganha um teste de
    guarda.

### D9. Testes e guardas (R7)

- `web/tests/edutrilha-leitura-e-escrita.spec.ts` (vitest) lê o `theme.css` e falha se sumir qualquer um destes:
  - o fundo escondido no leitor e no editor;
  - o cabeçalho devolvido;
  - a escada de letra;
  - a redefinição da fonte;
  - a barra de baixo do leitor no celular.
- O mesmo arquivo verifica o `/co-writer` em "Aprendizagem" (`page-sections`) e as chaves do overlay.
- A suíte do upstream de `page-sections` é ajustada, se quebrar, com a nota do fork.
- Capturas a 1440, 768 e 390 px das duas telas, antes (já feitas em 31/12) e depois, com a medida de letras e da
  altura da primeira linha.
- Nada muda no servidor, nas permissões ou na cota. Não há deploy no meio: o deploy fica para o fim das tarefas, com
  ok (preferência do Thiago, 01/01).

## Riscos

- **Remapear classes do Tailwind** pode apertar algum rótulo em espaço justo (contagens nas abas, botões pequenos).
  A conferência por captura nas três larguras pega esses casos; onde apertar, a exceção fica registrada na seção do CSS.
- **Sync do upstream.** Se o upstream renomear as classes ou os ganchos (`.reading-v2`, `.dt-note-workspace`), as
  regras param de valer em silêncio. Os testes da D9 cobrem a presença das regras no fork, e as capturas cobrem o
  efeito.
