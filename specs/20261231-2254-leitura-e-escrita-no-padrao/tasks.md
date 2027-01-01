# Tarefas: Leitura imersiva e Escrita com IA no padrão de tela do fork

Status: aprovado pelo Thiago em 01/01/2027 ("aprovado, pode seguir com as tarefas até o final"), com o [design.md](design.md). Requisitos aprovados em 31/12.

Regras desta rodada:
- Só local. Commit só com os arquivos desta spec e com ok. Sem deploy no meio: um deploy só, ao fim, com ok.
- CSS do fork primeiro (`web/features/edutrilha/theme.css`, `web/overlays/pt-BR.json`). No upstream, só a entrada do
  menu (`page-sections.ts`), com "fork (EduTrilha)", registro no guia e teste de guarda.
- Nenhuma IA nos testes. Dados de exemplo só no local (conta do secretário demo: coleção
  `rw_387dfaa1bf5249f58fbbd9a348edf9c3` e página `336bb08b6524`).
- Cada tarefa termina com captura a 1440, 768 e 390 px da tela que mudou.

## Bloco A: defeito e nome

- [x] 1. Fundo fora do leitor e do editor (D2)
  - `theme.css`: as ondas e a assinatura somem com `[data-reading-workspace]` e `.dt-note-workspace`; ficam a 0,3 nas
    listas.
  - Teste de guarda em `web/tests/edutrilha-leitura-e-escrita.spec.ts`.
  - Conferência: PDF e página da escrita sem onda por cima.
  - _Requirements: R6.1 · Design: D2_
  - Feito 01/01: regras na seção nova do `theme.css`; PDF e texto da escrita sem onda (capturas t1). Guardas em `edutrilha-leitura-e-escrita.spec.ts`.

- [x] 2. "Escrita com IA" no nome e no menu (D8)
  - `overlays/pt-BR.json`: "Learning notebook" e "Co-Writer" → "Escrita com IA"; a descrição → "Páginas para escrever
    e estudar com o Edu.".
  - `components/sidebar/page-sections.ts`: `/co-writer` em "Aprendizagem", depois da Leitura imersiva, com o filtro de
    política e o comentário do fork.
  - Registro em `specs/docs/como-estender-o-fork.md`. Testes: overlay e seção do menu; ajustar o teste do upstream de
    `page-sections`, se houver.
  - _Requirements: pergunta 1 · Design: D8_
  - Feito 01/01: overlay (Co-Writer, Learning notebook, descrição, "Nenhuma página ainda", "Voltar à Escrita com IA", "Página sem título"); `lib/navigation.ts` (`categoryForPath`) e `page-sections.ts` no upstream, registrados no guia; `CaminhoDeVolta` (fork) "Escrita com IA". Testes do upstream ajustados com nota (`navigation-records`, `sidebar-lazy-history`, que segue com a falha antiga de "Settings").

## Bloco B: letra, títulos e cartões

- [x] 3. Cabeçalho com título no computador e estados vazios sem serifa (D3)
  - Desfazer o recorte do cabeçalho só em `.reading-v2` e na lista da escrita; `<h1>` na escala do padrão; descrição
    em 14 px; `.reading-v2 .font-serif` na fonte do padrão.
  - _Requirements: R2.1, R2.4 · Design: D3_
  - Feito 01/01: recorte desfeito em `.reading-v2`, folga de 24 px no alto, `<h1>` 22/26/30 px azul e descrição 14 px nas duas listas; o nome repetido sai da barra do topo (no tablet cobria "Nova coleção", defeito antigo); serifa fora dos avisos, mantida no texto lido (`[data-reader-unit]`).

- [x] 4. Escada de letra mínima (D4)
  - Mapa das classes `text-[10px]` a `text-[12.5px]` e `text-xs` nos escopos da D1. Mapa das classes de `notes.css`
    ("Salvo", "Nesta página", "Adicionar ícone/capa"). "Salvo" com mais contraste.
  - Conferência por medida (`letras.cjs`): nada visível abaixo de 12 px, e as ações com 13 px no computador e 14 px no
    celular. Registrar no CSS as exceções que apertarem.
  - _Requirements: R1.1, R1.2 · Design: D4_
  - Feito 01/01: mapa das classes do Tailwind nos três escopos + classes da escrita (com `:root` para vencer a folha do upstream, que carrega depois); botões pequenos ("Recente"/"Nome") em 13 px; "Salvo" mais visível. Medida: nada abaixo de 12 px nas quatro telas; 12 px só em contagens e datas; fora do escopo só o rodapé e o caminho do topo (globais).

- [x] 5. Cartões do padrão (D5)
  - Coleções, biblioteca de materiais e páginas da escrita em cartões claros; grade `auto-fill` (mínimo 200 px); pasta
    sem cor no azul do fork (atributo `data-et` no `FolderGlyph` só se o CSS não alcançar).
  - _Requirements: R3.1–R3.3 · Design: D5_
  - Feito 01/01: coleções em cartões (ícone à esquerda, nome 15 px azul, grade `minmax(220px)`), pasta sem cor em azul (`--folder-default` só em `.reading-v2`); páginas da escrita com as cores do padrão. Ajuste do R3.2: a biblioteca de materiais é uma tabela (nome, tipo, tamanho) e fica como lista, só com a letra maior da D4.

## Bloco C: leitor e escrita

- [x] 6. Escrita: fonte, escala e largura (D6)
  - `--font-serif` redefinida no editor e na lista da escrita; escala 32/24/20/17 e corpo 16 px (celular 24/21/18/17);
    `--note-measure` 880 px; margem lateral de 16 px no celular.
  - No celular, o nome da página na barra não é cortado quando há espaço.
  - _Requirements: R1.3, R2.3, R4.1, R5.1 · Design: D6_
  - Feito 01/01: `--font-serif` → `--font-sans` na escrita; título 32 px azul, blocos 24/20/17, corpo 16 px (entrelinha 1,7), coluna 880 px; no celular título 24 px, margem 16 px, folga de cima 16 px, "Perguntar ao Edu" só ícone e "Salvo" parado escondido: o nome da página cabe inteiro na barra.

- [x] 7. Leitor: nomes na barra e folha no celular (D7)
  - Nome da coleção até 360 px e nome do material com o espaço livre; folha do celular sem margem, borda e sombra
    (coluna ≥ 90% da largura); PDF com a largura ganha.
  - _Requirements: R2.2, R4.2, R4.3, R5.3 · Design: D7_
  - Feito 01/01: chip "Leitura imersiva" fora da barra do leitor (repetia o caminho do fork), coleção até 360 px: no computador "Ideb e avaliação na escola / Ideb para o professor" inteiros; "/" solta escondida; no celular folha com 4 px de margem e 14 px de recuo, sem sombra: coluna de 302 → 354 px (91%).

- [x] 8. Leitor no celular: uma barra no topo (D7)
  - A fileira de ajustes (−, +, Aa, largura, tema, ‹ ›) fixa no rodapé do leitor no celular; a primeira linha a no
    máximo cerca de 160 px do topo (medida). Companheiro conferido (aberto cobre, fechado não reserva altura).
  - _Requirements: R5.1, R5.2, R5.4 · Design: D7_
  - Feito 01/01: fileira de ajustes no rodapé do leitor no celular (`order: 2`, só CSS); a primeira linha foi de 224 para 146 px do topo. Companheiro conferido: aberto cobre a tela, fechado não reserva altura. As setas Voltar/Avançar do topo ficam: são o histórico de dentro do leitor (citações), e o upstream as manteve no celular de propósito; sem espaço, o nome do material fica no ícone e segue no menu do material (R2.2).

## Bloco D: fechamento

- [ ] 9. Suítes, capturas finais e commit
  - vitest (edutrilha e completo), `tsc`, `npm run test:node` (só as falhas antigas conhecidas), capturas antes/depois
    nas três larguras, conferência pelo Thiago.
  - Commit só com os arquivos desta spec, com ok. Depois, com ok: push e um deploy só.
  - _Requirements: R7 · Design: D9_
  - Suítes 01/01: vitest do fork 455/455; vitest inteiro 2250/2253 (as 3 falhas antigas: chat-messages 2, sidebar-lazy-history 1); os avisos de `act` são os mesmos sem as mudanças desta spec; `tsc` 0; `test:node` 1440/1443 (os 3 guardas antigos). Guardas desta spec: 22 testes em `edutrilha-leitura-e-escrita.spec.ts`.
  - Capturas finais (scratchpad `capturas/t1`–`t8`, `fim*`): PDF e escrita sem onda; título nas listas; cartões; editor sem serifa; leitor com nomes inteiros no computador; no celular o texto começa a 146 px (antes 224) e a coluna tem 354 de 390 px.
  - Ajuste do R5.3: o leitor de PDF do upstream desconta 48 px fixos da largura (`READER_WIDTH_INSET` em `lib/reading-zoom.ts`), então a página do PDF no celular continua com 24 px de margem. Mudar isso exigiria editar o upstream; o modo "ajustar ao texto" do próprio leitor corta a margem branca do PDF e ganha mais.
  - Falta: conferência do Thiago e commit (com ok); depois push e um deploy só (com ok).
