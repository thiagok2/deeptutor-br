# Design: aba inicial do lugar

## Backend
- `app/observatorio/inicio.py`, `do_lugar(nivel, codigo_ibge, local)`: uma consulta por número, a última edição com valor.
  - Ideb e Saeb (proficiência de LP e MT): `ideb_do_municipio` / `ideb_do_territorio` (nivel UF), rede MUNICIPAL ou ESTADUAL.
  - Aprovação: `aprovacoes_do_municipio` / `aprovacoes_do_territorio`, série 0 (a etapa inteira).
  - Matrículas e professores: `contexto_municipio` / `contexto_uf` (`matriculas_{etapa}_{rede}`, `docentes_basica_{rede}`).
  - Técnicos: `comparacao_territorio.tecnicos_total_por_100` e o número aproximado (por 100 × alunos ÷ 100).
  - Etapas: anos iniciais e finais no município; mais o ensino médio na UF.
  - Fontes: lista fixa com o link de cada uma.
- Rotas: `GET /municipios/{ibge}/inicio` e `GET /ufs/{sigla}/inicio` (nome, uf e os números).

## Frontend
- `paginas/InicioDoLugar.tsx` no endereço do lugar (`/municipio/:codigo`, `/uf/:codigo`). Resultados fica em `/resultados`
  (a rota já existia). `ABAS` ganha "Início" na frente.
- Cabeçalho em quatro grupos (Aprendizado, Fluxo, Dinheiro pelo resultado, A rede), cada número com o ano; o que falta é "—".
- VAAR: do plano da rede (`usePlanoDaRede`, mesma chave das abas), com o mesmo cálculo do panorama.
- Mapa das abas: cartão inteiro clicável (stretched link), panorama primeiro; texto de cada aba em `DAS_ABAS`.
- Fontes no fim, links externos com aviso de nova aba.

## Ajuste junto (pedido de 25/12)
- Os avisos grandes do Financiamento ("Atenção: o que estes números cobrem" e "Dinheiro que depende de resultado") abrem
  fechados, só com o título; um clique abre.
