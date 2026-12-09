# Implementation Plan: identidade visual do EduTrilha Tutor

> Status: aprovado e implementado em 09/12/2026, falta a conferência visual (8.2). Documentos: [requirements](requirements.md) e [design](design.md).

## Overview

Da base para a superfície: primeiro a fonte única da marca e as imagens, depois
o nome e o idioma, as cores, o livro e, por fim, a entrada e a página "Sobre".
Cada tarefa leva os testes dela. Os arquivos do upstream alterados entram na
lista de [Como estender o fork](../docs/como-estender-o-fork.md) à medida que
são tocados.

## Tasks

- [x] 0. Preparação
  - [x] 0.1 Criar a branch `custom/identidade-visual` a partir da `custom/login-edutrilha`
  - [x] 0.2 Anotar a linha de partida: `typecheck`, `test:node`, `test:unit`, `architecture:check` e `build` (1 falha conhecida na barra lateral)

- [x] 1. Fonte da marca
  - [x] 1.1 Copiar `favicon.svg`, `logo.svg` e `login-bg.svg` do `sis2tea-frontend` para `web/features/edutrilha/brand/assets/`
    - Escrever o `LEIAME.md` da pasta: de onde vêm, como atualizar
    - _Requirements: 2.1, 5.2_
  - [x] 1.2 `EduTrilhaMark.tsx`: o símbolo em SVG, usado pelo `Logo`
    - Teste de renderização
    - _Requirements: 2.1_
  - [x] 1.3 `scripts/build-brand-images.mjs`: gera os PNGs de `public/brand/` e os ícones com o `sharp`
    - Claro e escuro; `color-*`, `black-*`, favicons 16 e 32, `apple-touch-icon`
    - Teste: os arquivos existem e têm o tamanho esperado
    - _Requirements: 2.1, 2.2_
  - [x] 1.4 Rodar o script, trocar `public/favicon.svg` e remover `logo-observatorio.svg`
    - Teste: nada do Observatório em `public/brand/` nem no código
    - _Requirements: 2.3_

- [x] 2. Nome e idioma
  - [x] 2.1 Overlay: trocar "DeepTutor" e "Meu Tutor EPT" por "EduTrilha Tutor" nos valores
    - Revisar à mão as frases que ficarem estranhas
    - Teste: nenhum valor do overlay contém os nomes antigos (exceto o crédito)
    - _Requirements: 1.1, 1.2_
  - [x] 2.2 `layout.tsx`: título, descrição em português, ícones, `lang="pt-BR"`
    - _Requirements: 1.1_
  - [x] 2.3 `TracePresentation.tsx` e `AnswerModeMenu.tsx`: nome padrão do agente; os `alt` das imagens nos 5 arquivos
    - _Requirements: 1.1, 1.2_
  - [x] 2.4 Idioma fixo: `language.ts`, `settings/store.ts`, seletor desabilitado em `SettingsOverview.tsx`
    - Teste: com `en` guardado, a interface sai em português; o idioma das respostas da IA não muda
    - _Requirements: 1.2_

- [x] 3. Checkpoint
  - Testes, tipos e `architecture:check` sem falhas novas em relação à 0.2
  - Arquivos do upstream tocados já estão na lista de como estender o fork

- [x] 4. Cores
  - [x] 4.1 `theme.css` com os quatro temas, importado no `layout.tsx` depois do `globals.css`
    - Teste: contraste de pelo menos 4,5:1 entre `--primary` e `--primary-foreground` em cada tema
    - _Requirements: 3.1, 3.2, 3.3_
  - [x] 4.2 Trocar o terracota e o roxo escritos direto em `ThemePreviewCard`, `ContextBudgetChip` e `PartnerAvatar` por variáveis
    - _Requirements: 3.2_

- [x] 5. Marca na interface
  - [x] 5.1 `Logo.tsx`: símbolo novo e "EduTrilha" com "Tutor" em azul
    - Teste: mostra os dois textos nos temas claro e escuro
    - _Requirements: 1.1, 2.1, 2.2_
  - [x] 5.2 `Footer.tsx`: sem redes sociais, texto novo, modo `onDark`
    - Teste: nenhum link com `href="#"`
    - _Requirements: 1.1, 4.2_

- [x] 6. O livro
  - [x] 6.1 `LivroCarregando.tsx` e `livro.css`, portados do EduTrilha
    - Teste: texto de status (`role="status"`) e sem animação com `prefers-reduced-motion`
    - _Requirements: 1.1, 2.1_
  - [x] 6.2 Usar o livro em `SessionLoadingView.tsx` e na verificação de sessão
    - Manter cancelar, dica de demora e erro com tentar de novo
    - _Requirements: 2.1_

- [x] 7. Entrada e "Sobre"
  - [x] 7.1 `(auth)/layout.tsx`: fundo `login-bg.svg`, cartão claro, título e rodapé brancos; remover o `Watermark`
    - Vale para login e cadastro
    - _Requirements: 4.1, 2.3_
  - [x] 7.2 `about/page.tsx`: texto novo, sem marca-d'água, com o crédito "baseado no DeepTutor"; remover `Watermark.tsx`
    - Teste: a página contém o crédito; o `LICENSE` continua
    - _Requirements: 1.1, 5.1_

- [x] 8. Checkpoint final
  - [x] 8.1 `typecheck`, `test:node`, `test:unit`, `lint`, `architecture:check`, `contracts:check`, `i18n:parity` e `build` sem falhas novas
    - _Requirements: 5.3_
  - [ ] 8.2 Conferência visual, por você, no navegador: login, cadastro, barra lateral, chat vazio, carregamento, "Sobre", configurações e os quatro temas
    - Eu subo o Tutor local e aponto o que olhar
  - [ ] 8.3 Atualizar o README do workspace (a lista de [Como estender o fork](../docs/como-estender-o-fork.md) e este arquivo já estão em dia)

## Notes

- Mudanças em relação ao plano, a pedido do Thiago em 09/12/2026: o livro também aparece **depois do login**, por cerca de 5 s (`EntrandoNoAmbiente`); o foco do produto é **SAEB e IDEB** (nada de ENEM); e os links do upstream (GitHub, documentação, parceiro) ficam escondidos.
- O tempo do livro depois do login é de apresentação: turmas e estudantes ainda não chegam ao Tutor. O texto não afirma números.

- Nenhum commit, push ou deploy sem confirmação.
- Antes de refazer um PNG, confirmar que o `sharp` roda neste computador (a 1.3 mostra).
- A fonte continua a do Tutor; a diferença para o EduTrilha só será reavaliada na 8.2.
- A publicação (login e identidade juntos) é a etapa 7 do [login](../20261208-2340-login/tasks.md).

## Task Dependency Graph

```json
{
  "waves": [
    ["0.1", "0.2"],
    ["1.1"],
    ["1.2", "1.3"],
    ["1.4", "2.1", "2.2", "2.4", "4.1"],
    ["2.3", "4.2", "5.1", "5.2", "6.1"],
    ["3"],
    ["6.2", "7.1", "7.2"],
    ["8.1"],
    ["8.2"],
    ["8.3"]
  ]
}
```
