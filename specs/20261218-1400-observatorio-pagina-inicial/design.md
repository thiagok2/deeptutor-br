# Design
- API: `GET /api/observatorio/v1/panorama` → `{fontes, indicadores, municipios, escolas, anos:{de,ate}, lista_fontes:[{nome,anos,resumo}]}`, lido de `observatorio.dicionario` e das tabelas de contexto; cache em memória (muda só a cada carga).
- Frontend: `paginas/Inicio.tsx`, chave `panorama` em `chaves.ts`; `caminhoDoNivel('BRASIL')` → `/brasil`; rota `index` → `Inicio`, `brasil` → `Explorar`.
- Texto de posicionamento em `textos.ts` (uma constante).
- Fontes em `<details>` (divulgação progressiva); cartões de área viram links para a busca/Brasil.
