# Design: os municípios do estado como ponto de partida

Status: aprovado pelo Thiago em 25/12/2026 ("pode seguir com a implementação").

## Backend (`sis2tea-backend/app/observatorio/`)

- **`municipios_do_estado.py`**, `do_estado(uf: dict) -> dict`: uma consulta, todos os municípios da UF, rede MUNICIPAL.
  - Ideb: `ideb_do_municipio`, etapas ANOS_INICIAIS e ANOS_FINAIS; por etapa, a última edição com valor e a anterior
    (`row_number()` por município e etapa, o mesmo padrão de `_ULTIMAS`).
  - Matrículas: `contexto_municipio`, `matriculas_anos_iniciais_municipal` e `matriculas_anos_finais_municipal`, último ano.
  - Escolas com Ideb: `instituicoes` com `consta_no_ideb` e rede MUNICIPAL, por município.
  - Resposta:
    ```json
    { "nome": "Alagoas", "uf": "AL", "ano_matriculas": 2025, "ultima_edicao": 2025,
      "itens": [ { "codigo": 2704302, "nome": "Maceió", "escolas": 98,
        "etapas": { "ANOS_INICIAIS": { "ideb": 5.6, "edicao": 2025, "anterior": 5.4, "matriculas": 30810 },
                    "ANOS_FINAIS":   { "ideb": 4.3, "edicao": 2025, "anterior": 4.1, "matriculas": 7800 } } } ] }
    ```
  - Ordem por nome. Sem nada a calcular na tela além das faixas.
- **Rota** `GET /ufs/{sigla}/municipios` em `rotas.py` (404 se a UF não existe), com o cache público de 10 minutos de sempre.
- **Teste** `tests/test_observatorio_municipios_do_estado.py` (pula sem `OBSERVATORIO_TESTE_URL`): AL tem 102 municípios;
  Maceió tem Ideb e matrículas nas duas etapas; um estado de fora (SP) também responde; UF inexistente dá 404.

## Frontend (`sis2tea-frontend/src/observatorio/`)

- `api.ts`: tipos `MunicipiosDoEstado` e `MunicipioDoEstado`. `chaves.ts`: `municipiosDoEstado(uf)`.
- **`MunicipiosDoEstado.tsx`** (bloco novo, só na UF), com um estado local: a etapa (iniciais de partida) e a faixa escolhida.
  1. **Cabeçalho do bloco**: "Os municípios de {estado}", uma frase ("Rede municipal. Clique num município para abrir."),
     botão Fonte (Inep: Ideb; Inep: Censo Escolar) e o seletor de etapa (`aria-pressed`, como na Governança).
  2. **Mapa de calor**: o `MapaDeCalor` que já existe, com `FAIXAS_DO_IDEB` e `faixaDoIdeb`. Peso = matrículas da etapa;
     dica com Ideb da edição, o da anterior e as matrículas; link para `/municipio/{codigo}` (o Início do município).
     Município sem matrícula na etapa não entra no mapa (fica na tabela, com "—").
  3. **Resumo por faixa**: uma barra por faixa (rótulo da faixa + nº de municípios + % dos alunos), com barra proporcional
     aos alunos. Cada linha é um botão (`aria-pressed`) que filtra a tabela; clicar de novo limpa. Ícone + texto + cor.
  4. **Tabela**: busca (`type="search"`), colunas Município (link) · Matrículas · Ideb · Edição anterior (variação com o
     `Variacao` de `ui.tsx`) · Escolas com Ideb. Cabeçalhos clicáveis ordenam (`aria-sort`); partida por nome. Números à
     direita com `tabular-nums`. Feita com o `ListaNoCliente` (busca sem acento, ordem por coluna, 20 por página, nome fixo à
     esquerda e rolagem lateral no celular, em vez de esconder colunas); ganhou a opção `crescente` para começar pelo nome. Ideb antigo demais segue a regra de `antigo()` de `series.ts`. As contas ficam em `contasDosMunicipios.ts`.
- **`paginas/InicioDoLugar.tsx`**: na UF, `<MunicipiosDoEstado sigla={codigo} nome={data.nome} />` logo depois de
  `AbasDoTerritorio`, antes dos grupos de números. O subtítulo do estado passa a dizer "Os municípios do estado e os números
  da rede estadual". Consulta separada: o bloco carrega sozinho e não segura os números da rede estadual.
- **`glossario.ts`**: `FONTES_DE_CARTAO.municipiosDoEstado = [INEP_IDEB, CENSO]`.

## Testes do frontend

- `MunicipiosDoEstado.test.tsx`: monta com três municípios falsos; confere título, mapa (rótulo acessível com as contagens),
  resumo por faixa, filtro pela faixa, troca de etapa sem nova consulta, busca, ordenação e link para o município;
  `nadaExtrapola` e `esperarSemViolacoes`.
- `InicioDoLugar.test.tsx`: na UF o bloco aparece antes dos números; no município, não.

## Riscos

- Estados grandes (MG, 853 municípios): o mapa fica com quadrados pequenos. O `MapaDeCalor` já mostra o nome só onde cabe e
  o resto vai na dica; a tabela continua sendo o caminho principal. Conferir à mão em MG e SP.

## Ajuste de 25/12 (página própria e cor pela média do Brasil)

- Backend: a resposta ganha `brasil` = `{etapa: {edição: Ideb}}` (`ideb_do_territorio`, nível BRASIL, rede MUNICIPAL).
- `contasDosMunicipios.ts`: `FAIXAS_DA_MEDIA` (verde `#047857`, azul `#0369a1`, amarelo `#fcd34d` com texto escuro, cinza),
  `MARGEM = 0,2`, `faixaPelaMedia`; cada linha leva a média da mesma edição e a diferença.
- `MunicipiosDoEstado.tsx`: `PaginaDosMunicipios` (rota `uf/:codigo/municipios` em `Observatorio.tsx`; h1, migalhas, etapa e
  Fonte no alto; cartão do mapa + faixas; cartão da tabela, 25 por página) e `ChamadaDosMunicipios` (no Início da UF, mesma
  chave de consulta: abrir a página não consulta de novo).
- O mapa da Governança continua com as faixas antigas (`FAIXAS_DO_IDEB`).

## Mapa do estado (25/12)

- Carga `scripts/observatorio/contexto/ibge_malha.py <pasta>` (entrou no `rodar_tudo.sh` depois de `ibge`): API de malhas v3
  do IBGE, um pedido por UF, `qualidade=minima`, `periodo=2022`. Grava `staging.ibge_malha_municipio` (GeoJSON como veio) e
  `observatorio.malha_do_municipio` (`poligonos` jsonb, coordenadas com 3 casas), chave `codigo_ibge, ano_referencia`, índice
  por `uf`. No banco local: 5.570 municípios, 5,5 MB; só Boa Esperança do Norte (MT, criada em 2023) fica sem contorno.
- Rota `GET /ufs/{sigla}/malha` (`malha.py`): projeta (longitude × cos da latitude do meio) numa caixa de 1000 de largura e
  devolve um caminho SVG por município. AL 18 KB, MG 250 KB.
- `MapaDosMunicipios.tsx`: SVG que só pinta (cores de `FAIXAS_DA_MEDIA`), dica igual à do mapa de calor, clique navega. O
  teclado e o leitor de tela usam a tabela; o SVG é `role="img"` com o resumo das faixas no rótulo. Consulta própria, com
  `staleTime: Infinity` (o desenho não muda).
- Página: cartão "O mapa do estado" (mapa + faixas, que destacam no mapa e filtram a tabela) acima do cartão do mapa de calor,
  que passa a se chamar "O Ideb de cada rede municipal, pelo tamanho".
