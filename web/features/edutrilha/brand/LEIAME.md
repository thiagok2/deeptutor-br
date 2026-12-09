# Marca do EduTrilha Tutor

A marca é a do EduTrilha. Aqui ficam cópias, não redesenhos.

| Arquivo | Origem (`sis2tea-frontend`) |
|---|---|
| `assets/favicon.svg` | `public/favicon.svg` |
| `assets/logo.svg` | `public/logo.svg` |
| `assets/login-bg.svg` | `public/login-bg.svg` |
| `EduTrilhaMark.tsx` | o mesmo desenho de `favicon.svg`, em React |
| `livro.css` e `LivroCarregando.tsx` | `src/index.css` (`.livro-*`) e `src/components/escola/TrocandoDeEscola.tsx` |

## Se o EduTrilha mudar a marca

1. Copie os três SVGs para `assets/`.
2. Ajuste `EduTrilhaMark.tsx` se o símbolo mudou.
3. Rode, em `web/`: `node scripts/build-brand-images.mjs`. Ele refaz os PNGs e ícones de `public/brand/` e o `public/favicon.svg`.
4. Compare o livro com o do EduTrilha.

O Tutor usa os nomes de arquivo do upstream (`color-logo.png` etc.) para as
telas dele carregarem a marca nova sem edição.
