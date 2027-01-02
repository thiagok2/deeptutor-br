# Regiões das escolas de Maceió: design

> Status: rascunho, aguardando ok do Thiago (02/01/2027). Requisitos: [requirements.md](requirements.md).

## 1. Fonte

- **Malha de bairros do IBGE, Censo 2022**, por UF:
  `geoftp.ibge.gov.br/.../censo_2022/bairros/shp/UF/AL_bairros_CD2022.zip` (shapefile, SIRGAS 2000, longitude e
  latitude). Atributos úteis: `CD_BAIRRO` (10 dígitos), `NM_BAIRRO`, `CD_MUN`, `CD_SUBDIST`, `NM_SUBDIST`
  ("Primeira Região" … "Oitava Região").
- Conferido em 02/01: 50 bairros de Maceió, e o subdistrito de cada um é a região da imagem do Thiago.
- Sem biblioteca nova: o `.shp` de polígonos (tipo 5) e o `.dbf` são lidos por um leitor curto no próprio script (o
  `.venv` do backend não tem `pyshp` nem `shapely`, e não vale a dependência para um arquivo por UF).

## 2. Banco

### 2.1 Staging (a fonte como veio)

`staging.ibge_bairro` (prefixo `ibge_` já permitido em `comum.PREFIXOS`), pela função `gravar` de sempre:

| coluna | tipo | |
|---|---|---|
| codigo_bairro | bigint | `CD_BAIRRO`, chave com `ano_referencia` |
| codigo_ibge | int | `CD_MUN` |
| uf | text | |
| atributos | jsonb | todos os campos do `.dbf`, como vieram |
| geometria | jsonb | GeoJSON do polígono, coordenadas completas |

Carrega AL inteira (todos os municípios com bairro no IBGE); outros estados pela mesma linha de comando, quando preciso.

### 2.2 Observatorio (consolidado)

**`observatorio.bairro`**, um por bairro do IBGE:

| coluna | tipo | |
|---|---|---|
| codigo_bairro | bigint | chave (com `ano_referencia`) |
| codigo_ibge | int | município |
| nome | text | como no IBGE ("Tabuleiro do Martins") |
| nome_busca | text | sem acento, maiúsculo, para casar com o Censo Escolar |
| codigo_regiao | bigint | `CD_SUBDIST`; nulo onde o município não tem subdistrito |
| regiao | text | nome da região como no IBGE ("Segunda Região"); genérico, vale para qualquer município com subdistritos |
| regiao_sigla | text | apelido local, opcional: em Maceió "R1" … "R8" (como a rede chama); nulo onde o município não tem apelido |
| poligonos | jsonb | lista de polígonos, anéis de [lon, lat] com **4 casas** (~10 m; as 3 casas do mapa do estado, ~100 m, deformam bairro pequeno) |

**`observatorio.regiao_contorno`**, o contorno de cada região, calculado na carga: as arestas dos bairros que não são
compartilhadas por dois bairros da mesma região (a divisa interna some, fica a borda). Guardado como lista de
linhas [lon, lat]. Se a malha tiver arestas que não batem vértice a vértice, a tela cai no contorno dos bairros com
traço mais grosso (ver 3.2), sem erro.

**`observatorio.instituicoes` ganha colunas de localização** (pedido do Thiago, 02/01: a localização é do cadastro
da instituição). Todas nulas por padrão; preenchidas pelo script de 2.5, para toda escola do município no Censo
Escolar mais recente:

| coluna nova | tipo | |
|---|---|---|
| endereco | text | `ds_endereco` + `nu_endereco` do Censo Escolar |
| cep | char(8) | `co_cep` |
| bairro_no_censo | text | o bairro como a escola informou, para conferência |
| codigo_bairro | bigint | bairro do IBGE (`observatorio.bairro`); nulo = sem bairro |
| bairro | text | nome do bairro do IBGE |
| codigo_regiao | bigint | subdistrito do IBGE; nulo onde o município não tem regiões |
| regiao | text | nome da região ("Segunda Região") |
| regiao_sigla | text | apelido local ("R2" em Maceió); nulo se não houver |
| localizacao_caminho | text | como o bairro foi achado: `NOME`, `VARIACAO`, `CEP`, `CORRECAO` (à mão), `SEM` |
| localizacao_ano | int | ano do Censo Escolar usado |

`bairro` e `regiao` repetem o que está em `observatorio.bairro`, de propósito, para a leitura ser direta (tela, .md,
Tutor); quem grava é só o script, sempre a partir do bairro. Se um bairro mudar de região, rodar o script de novo
acerta todas as escolas.

A coluna `localizacao` que já existe (URBANA/RURAL) fica como está; os nomes novos não colidem com ela.

**Cuidado com a carga completa:** `06_carga.sql` faz `TRUNCATE observatorio.instituicoes CASCADE`. As colunas novas
continuam, mas voltam vazias; depois de uma carga completa, rodar o script de 2.5 de novo (fica escrito no README e no
fim do `06_carga.sql` como lembrete). Por isso as duas tabelas abaixo **não têm chave estrangeira** para
`instituicoes` (o `CASCADE` as apagaria).

**`observatorio.regiao_apelido`**, o apelido local de cada região (`codigo_ibge`, `codigo_regiao`, `sigla`, `fonte`).
Começa só com as 8 de Maceió (R1 … R8, lista do Thiago de 02/01/2027). O script lê dessa tabela; não deriva "R" do
número ordinal. Município sem linha aqui fica só com o nome do IBGE.

**`observatorio.escola_bairro_variacao`**, variações de escrita do Censo Escolar → bairro do IBGE (por município). Começa
com as 7 do script de 19/12 (Tabuleiro, Benedito Bentes I/II, Antares I, Trapiche, Cidade Univertaria, Ch da Jaqueira),
todas apontando para um bairro que está na lista da imagem (a confirmar junto com as tarefas).

**`observatorio.escola_bairro_correcao`**, correção à mão (`codigo_inep`, `codigo_bairro`, `motivo`, `quem`, `quando`).
Nenhuma carga apaga essa tabela; a correção vale por cima dos outros caminhos.

### 2.3 Ordem para casar a escola (R1.2)

1. Correção à mão, se houver.
2. `nome_busca` do bairro = bairro do Censo Escolar normalizado (sem acento, maiúsculo, espaços juntos).
3. Tabela de variações.
4. CEP: o bairro das outras escolas já casadas com o mesmo CEP, se for um só; se o CEP é só dela, o começo do CEP
   (5 dígitos) quando um bairro tem 80% ou mais de pelo menos 5 escolas casadas; senão, sem bairro.
5. Sem bairro: `localizacao_caminho = 'SEM'` e aparece na lista de conferência.

Esperado em Maceió (conferido no banco local em 02/01): 158 de 158 escolas municipais do EduTrilha (157 pelo nome ou
variação, 1 pelo CEP); todas as redes, perto das 515 de 517 de 19/12.

### 2.4 No cadastro da rede (R1.6)

`identidade.escolas` não ganha coluna. Quem precisar da região da escola da rede (painéis, Tutor) liga por
`identidade.escolas.codigo_inep = observatorio.instituicoes.codigo_inep`. **Decisão para o Thiago:** se quiser a
região visível também na tela de cadastro do EduTrilha, isso é uma mudança no módulo da rede (fora do Observatório) e
fica para outra spec.

### 2.5 Script

`sis2tea-backend/scripts/observatorio/contexto/ibge_bairros.py <pasta> [UF...]`, no molde de `ibge_malha.py`: baixa o
zip uma vez para `<pasta>/ibge_bairros/`, grava staging e `observatorio.bairro`/`regiao_contorno`, preenche as colunas novas de `instituicoes` e imprime o resumo (quantas por
caminho, lista das sem bairro). Pode rodar de novo sem perder correções. Dicionário (`dicionario_textos.py`) ganha as
tabelas novas.

## 3. Observatório web

### 3.1 Backend (só leitura, `app/observatorio/`)

- `GET /municipios/{ibge}/regioes`: `{disponivel, ano, largura, altura, bairros: [{codigo, nome, regiao, caminho}],
  contornos: [{regiao, caminho}], regioes: [{regiao, nome, bairros, escolas_municipais, escolas_todas, matriculas,
  ideb: {ANOS_INICIAIS, ANOS_FINAIS}, escolas_com_ideb}], sem_bairro: n}`. Projeção igual à de `malha.py`
  (longitude × cos da latitude do meio), caixa de 1000 de largura. `disponivel: false` em município sem região.
- Ideb da região: média das escolas municipais da região com Ideb na última edição, **ponderada pelas matrículas**
  (`comparacao_escola.alunos`), com o número de escolas que entraram. Mesma fonte de `listas_da_rede.ideb_escolas`.
- `GET /instituicoes/{inep}/na-regiao`: as escolas municipais da região da escola, com os indicadores do bloco R5 e as
  medianas da região e do município; `disponivel: false` se a escola não tem região. Mesmo SQL que abastece a tabela por
  região, para os números baterem.
- `GET /municipios/{ibge}/regioes/{regiao}/escolas`: as escolas da região (todas as redes), com rede, bairro, caminho,
  alunos e Ideb.
- `GET /instituicoes/{inep}` passa a trazer `endereco`, `cep`, `bairro` e `regiao` (nulos onde não houver).
- Tudo em módulo novo `regioes.py`, no padrão de `malha.py`; `rotas.py` só registra.

### 3.2 Frontend (`src/observatorio/`)

- `paginas/Regioes.tsx` exporta `RegioesDoMunicipio`, posto no Início do município depois do quadro das abas, só quando
  `disponivel` (ajuste de 02/01; antes, página própria). A rota `municipio/:codigo/regioes` redireciona para o Início em
  `#regioes`, que rola até o bloco.
- `MapaDasRegioes.tsx`, no molde de `MapaDosMunicipios.tsx`: SVG com um `path` por bairro (traço branco fino) e o
  contorno da região por cima (traço escuro). Duas pinturas, num seletor:
  - **Por região** (padrão): 8 cores claras, uma por região, tons suaves para combinar com o resto do Observatório
    (pedido de cartões claros); a cor de cada região repete a da imagem, mais clara.
  - **Pelo Ideb** (anos iniciais / anos finais): faixa pela média do Brasil (`FAIXAS_DA_MEDIA`), como nos municípios.
- Dica (mouse e toque): bairro, região, escolas municipais / todas, Ideb da região.
- Legenda = lista das regiões ao lado (uma legenda só), que também filtra (as outras ficam apagadas), como no mapa do
  estado.
- Tabela por região (R3.5); clicar abre a lista das escolas da região, com link para `escola/:inep`.
- Página da escola: linha "Bairro: Prado · Segunda Região" (com o apelido ao lado onde houver: "Segunda Região (R2)").
- **Rótulo da região na tela**: sempre o nome do IBGE; o apelido local entra entre parênteses quando existe. Nenhum
  texto da tela ou do código usa "R" fixo; o "R1"… só aparece porque está gravado como apelido de Maceió.
- **Página da escola, bloco "Escolas da mesma região" (R5):** `NaRegiao.tsx`, abaixo de "entre as parecidas". Tabela das escolas
  municipais da região (nome com link, bairro, alunos, Ideb AI e AF, INSE, formação adequada, distorção, infraestrutura),
  a escola da página destacada, ordenação por coluna (começa pelo Ideb da etapa da escola), e no rodapé a mediana da
  região e a do município. No celular, as colunas viram cartões como em `EntreParecidas`. Cada linha com "Comparar com
  esta" (leva à spec 20270102-0039; até ela existir, o link não aparece).
- Rodapé: "Bairros e regiões: IBGE, Censo 2022. Bairro da escola: Censo Escolar {ano}." e, se houver, "N escolas sem
  bairro não aparecem no mapa; estão na tabela."
- Testes: `Regioes.test.tsx` (mapa, troca de pintura, tabela, lista), e o de `isolamento.test.ts` continua valendo.

## 4. .md próprio das regiões para o gestor de Maceió (R4)

- Arquivo novo `conhecimento/gestor/maceio/2704302-maceio-regioes.md` (+ `.anotacao.yaml`), gerado por
  `deeptutor-br/specs/20270102-0013-regioes-das-escolas-de-maceio/scripts/md_regioes.py 2704302 Maceió SAIDA.md` (psql no
  banco local, como os geradores da base de achados), lendo só o banco (as colunas novas de `instituicoes`,
  `comparacao_escola`, `ideb_da_instituicao`). Seções:
  1. **Como ler**: o que é região (subdistrito do IBGE = regiões administrativas), de onde vem o bairro da escola,
     edição do Censo e do Ideb, número de escolas por região.
  2. **As regiões em números**: a tabela de R3.5 (bairros, escolas municipais, alunos, Ideb AI e AF ponderado, escolas
     com Ideb), com link para a página de Regiões.
  3. **O que difere entre as regiões**: para cada indicador por escola, teste de permutação (Kruskal-Wallis sobre os
     postos, 5.000 sorteios, semente fixa), só regiões com 3 ou mais escolas, limite 0,05 dividido pelo número de
     indicadores. Passou: frase com a maior e a menor região, os dois números e o n. Não passou: lista curta "sem
     diferença clara". Um parágrafo de cuidado (correlação não é causa; região com poucas escolas).
  4. **Destaques dentro de cada região**: por região, a escola de maior e a de menor Ideb (por etapa), com a mediana da
     região ao lado. Só com 3 ou mais escolas com Ideb na região.
  5. **Bairros de cada região**: a lista, para o parceiro responder "em que região fica o bairro X?".
     Com as escolas municipais de cada região (nome, INEP, bairro), para "em que região fica a escola X?".
  Ajuste depois do teste no gpt-4.1-mini (tarefa 20): cada região em "Dentro de cada região" repete os números da tabela,
  há uma frase direta de maior e menor Ideb por etapa (com e sem as regiões de 1 ou 2 escolas) e um resumo no alto de
  "O que difere": a busca devolve pedaços, e cada pedaço precisa trazer a resposta inteira.
- Sem pacote novo: o teste é feito em Python puro (o `.venv` não tem `scipy`), como na prévia de 02/01.
- `2704302-maceio-escolas-municipais.md` ganha só uma linha apontando para o arquivo das regiões.
- `2704302-maceio-censo-bairros-vagas.md`: a correspondência "a confirmar" passa a dizer "conferida com a lista de
  regiões (02/01/2027)"; o resto fica como está.
- Publicar a base em produção só com ok, como as outras.

## 5. Produção e deploy

- Local primeiro (banco `edutrilha` local). Em produção: criar as tabelas e rodar o script **só com ok**; DDL antes do
  deploy do backend.
- Sem deploy intermediário: um deploy do sis2tea ao fim das tarefas (imagem no Docker Hub, troca no Coolify, com o
  Carlos).
- Volta atrás: apagar as 6 tabelas novas (staging.ibge_bairro, bairro, regiao_contorno, regiao_apelido, variacao, correcao), tirar as 10
  colunas novas de `instituicoes` e voltar a imagem anterior desfaz tudo. Nada que já existe muda de valor.

## 6. Riscos

- **Bairro errado no Censo Escolar**: a escola informa o bairro à mão. Mitigação: o caminho fica gravado, a página
  mostra o bairro informado e a correção à mão vence.
- **Afundamento do solo** (Pinheiro, Mutange, Bebedouro, Bom Parto): bairros quase vazios hoje; escolas fechadas saem
  pelo Censo mais recente. O mapa mostra o bairro (ele existe no IBGE), com dica "0 escolas".
- **Tamanho**: 50 bairros com 4 casas ficam na casa de dezenas de KB; cacheado como a malha do estado.
