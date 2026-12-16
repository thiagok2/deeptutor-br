# Observatório: Ideb por escola, município e UF — Requisitos (rascunho)

Status: **aguardando aprovação dos requisitos** (design e tasks ainda não aprovados).

## 0. Decisões do usuário (15/12/2026, resposta à 1ª versão)

- Tudo entra primeiro em `staging`; o dado definitivo vai para o esquema `observatorio` (novo).
- Acesso ao `postgres-sgp2-dev` liberado (somente leitura).
- Censo: trazer **todo o Censo 2025, país inteiro**, copiando de `institucional.tb_unidade_ensino_censo_inep` do SGP2 (a mesma origem da tabela de Alagoas), só o ano 2025.
- **Sem Alembic**: scripts SQL/Python manuais, trabalho pontual, fora do levantamento do sistema.
- Carga no Brasil inteiro.
- **Não usar nem alterar** `trilhas.resultados_oficiais`, `trilhas.metas_da_escola` e `trilhas.rendimentos_da_escola` nesta tarefa. O `observatorio` é independente delas.

## 1. Pedido

Criar no Postgres do EduTrilha o esquema definitivo `observatorio`, com os dados do Ideb 2025 e todo o histórico (2005–2025), **na granularidade escola**, ligados às instituições do SGP2 e navegáveis por município e UF. O que já nasce tratado vai direto para `observatorio`; `staging` só serve de ponte.

## 2. Avaliação do que existe

### 2.1 Fonte: pasta `ideb2025/` (488 MB)

| Arquivo | Linhas de dados | Observação |
|---|---|---|
| anos_iniciais_escolas | ~66 mil | 135 colunas, 2005–2025 |
| anos_finais_escolas | ~48 mil | 124 colunas |
| ensino_medio_escolas | ~22 mil | 58 colunas, só 2017–2025 |
| anos_iniciais_municipios | ~14,5 mil | por município e rede |
| ensino_medio_municipios | ~11,8 mil | |
| regioes_ufs | 3 abas (AI, AF, EM) | UF e região, ~150 linhas cada |
| brasil | 3 abas | rede, ~30 linhas |
| EM integrado (Brasil e UFs) | 2 arquivos | só nível Brasil e UF, 2017/2019–2025 |

Problemas a tratar na leitura:
- Formato **largo**: cada edição repete ~11 colunas (aprovação por série, indicador de rendimento P, nota de Matemática, de Português, média padronizada, Ideb observado, projeção). Cabeçalho em 2 níveis; a linha com os códigos (`VL_...`) é a 10ª.
- Células com `-`, e possivelmente `--`, para "sem dado": viram nulo.
- Pasta duplicada `divulgacao_ensino_medio_escolas_2025 2/` (cópia): ignorar.
- Não há ficheiro de municípios para Anos Finais, e há município só para AI e EM: **conferir** se AF municipal está faltando na pasta.
- A fonte traz só código e nome do município e a sigla da UF. Não traz código da UF nem região.

### 2.2 Destino: Postgres do EduTrilha

- `staging.tb_unidade_ensino_censo_inep`: 3.322 escolas, só **Alagoas**, só Censo 2025, `co_instituicao` **todo nulo** (a ligação com o SGP2 ainda não foi feita). Já traz `co_uf`, `sg_uf`, `no_uf`, `co_regiao`, `co_municipio`, `no_municipio`, `tp_dependencia`.
- Já existem tabelas de Ideb dentro do app: `trilhas.resultados_oficiais` (0 linhas), `trilhas.metas_da_escola` (6), `trilhas.rendimentos_da_escola` (6), `trilhas.parametros_do_ideb`. Elas pertencem a escolas de `identidade.escolas` (uuid; 4 escolas, 2 com INEP).
- Não existem tabelas de UF nem de município no EduTrilha.

### 2.3 Origem das tabelas de apoio (SGP2) — lido em 15/12/2026

Banco `sgp2_etl` do SGP2 dev, lido por `psql` somente leitura (credencial do `.mcp.json` do projeto `sgp-db-migrationsb`, não copiada para cá).

- `endereco.tb_uf` (27): `co_uf`, `no_uf`, `sg_uf`. Não tem região.
- `endereco.tb_municipio` (5.571): `co_municipio`, `no_municipio`, `co_uf`.
- `institucional.tb_instituicao` (456.684 linhas, nenhuma apagada): `co_instituicao` (bigint), `no_instituicao`, `nu_inep`, `co_municipio`, `co_uf`, `co_tipo_instituicao`, `co_dependencia_administrativa`, `co_situacao_funcionamento`, `co_instituicao_pai`, `co_endereco`, `nu_ano_censo`, e-mail/telefone.
- **Quem tem e quem não tem INEP:** 229.735 instituições não têm `nu_ano_censo` (vieram do SGP1, fora do Censo atual) e a maioria não tem INEP: 5.570 secretarias municipais (tipo 2) e ~240 mil escolas de dependência 4 e 5 antigas. As 214.174 com `nu_ano_censo` 2025 **todas têm INEP** (728 federais, 33.569 estaduais, 128.117 municipais, 51.760 privadas). O Ideb só cobre escolas públicas com resultado; a ligação com a ponte será por INEP.
- Dependência no SGP2: 1 Federal, 2 Estadual, 3 Municipal, 4 Privada, 5 Sistema S, 10/1001–1005 variantes de MEC. Tipo: 1 MEC, 2 Secretaria, 3 Escola, 4 Conselho. Situação: 1 Em funcionamento, 2 Paralisada, 3 Inativada.
- **Censo no SGP2:** `institucional.tb_unidade_ensino_censo_inep` tem 2023 (217.625), 2024 (215.545) e 2025 (214.192) escolas, 2,2 GB nos 3 anos. Em 2025 `co_instituicao` está nulo (preenchido em 2023/2024); preenchemos por INEP via `tb_instituicao_sgp2`.
- Auxiliares a desnormalizar: `tb_tipo_instituicao`, `tb_situacao_funcionamento`, dependência administrativa, UF, município. Dependência: `institucional.tb_dependencia_administrativa`.

## 3. Decisões propostas (a confirmar)

1. **Chave de ligação = código INEP da escola** (`ID_ESCOLA` no Ideb = `co_entidade` no Censo = `codigo_inep` do EduTrilha). Nenhuma FK para `identidade.escolas` (outro ciclo de vida, uuid); a junção é por INEP, em visão.
2. **Escopo: Brasil inteiro**, não só Alagoas. A fonte já vem completa e o custo é pequeno (~140 mil escolas-etapa, ~11 edições). Alagoas fica como filtro, não como carga.
3. **Modelo longo** em `observatorio`: uma linha por escola × etapa × edição (mesma forma de `trilhas.resultados_oficiais`), não 135 colunas.
4. **Dimensões** em `observatorio`: `tb_regiao`, `tb_uf`, `tb_municipio`, `tb_rede` (federal, estadual, municipal, privada, pública), `tb_etapa`, `tb_instituicao` (INEP, nome, município, rede, `co_instituicao_sgp2` quando houver).
5. **Fatos**: `tb_ideb_instituicao`, `tb_ideb_municipio`, `tb_ideb_uf`, `tb_ideb_brasil` (mesmas colunas de indicadores, mais a chave do nível).
6. **`staging.tb_instituicao_sgp2`**: cópia desnormalizada de `tb_instituicao` do SGP2, com UF, município e demais auxiliares já em colunas. Serve de ponte para preencher `co_instituicao_sgp2` e para o `co_instituicao` do Censo.
7. **Independente do app**: `trilhas.*` fica intocado (decisão do usuário, 15/12/2026). Qualquer ligação futura com ele é outro pedido.
8. **Dados públicos e agregados por escola**: sem dado de aluno; nada de proteção especial. O papel `tutor_app` lê só por visões.

## 4. Requisitos

1. Existe o esquema `observatorio`, criado por migração versionada e repetível.
2. Existem `tb_regiao`, `tb_uf`, `tb_municipio` carregadas (27 UFs, ~5.570 municípios), com códigos IBGE.
3. Para toda escola do Ideb há uma linha em `tb_instituicao`, ligada ao município e à rede.
4. Os indicadores de Anos Iniciais, Anos Finais e Ensino Médio de **todas as edições 2005–2025** estão em `tb_ideb_instituicao`, com `nulo` onde a fonte diz `-`.
5. Municípios, UFs, regiões e Brasil (incluindo EM integrado) estão nas tabelas de seu nível.
6. Dá para consultar "todas as escolas de um município/UF" e "série histórica de uma escola" com um SELECT simples; há visões prontas para isso.
7. A carga é **idempotente** (rodar duas vezes não duplica) e registra a fonte (arquivo, data da carga).
8. Escolas de Alagoas presentes no Censo e no Ideb ligam por INEP; relatório de quantas não ligam.
9. Conferência: totais por etapa e edição batem com as planilhas (contagem de linhas e uma amostra de Ideb).
10. Cada tabela e coluna do esquema tem comentário (padrão do banco: descrição em português).

## 5. Fora do escopo

- Saeb por aluno, microdados do Censo além do que já está em staging, Saveal, IQEAL.
- Telas ou API do observatório.
- Alterar `trilhas.*` ou `identidade.*`.

## 6. Perguntas em aberto

1. **Acesso ao SGP2**: ligo o `postgres-sgp2-dev` aqui, ou você roda a extração a partir do projeto `sgp-db-migrationsb`? (Eu preciso ler `tb_uf`, `tb_municipio` e `tb_instituicao`.)
2. **Município e UF**: aceita que `tb_uf`/`tb_municipio` venham do SGP2 (como pediu), com conferência contra os códigos IBGE do Censo em staging?
3. **Brasil inteiro ou só Alagoas** na primeira carga? (recomendo Brasil.)
4. **Como versionar a criação do esquema**: o EduTrilha usa Alembic (`alembic_version`). Recomendo scripts SQL próprios numa pasta do observatório, com tabela de versão própria, para o Alembic do `sis2tea-backend` não tentar apagar o que desconhece. Ok? Ou prefere uma migração Alembic no backend (repo de outra frente)?
5. **Local da carga**: primeiro no banco local (`edutrilha-db-local`) e só depois no remoto?

## 8. Metas do Ideb estimadas (pesquisa de 16/12/2026)

Fontes lidas: Nota informativa do Ideb 2025 e Nota Técnica nº 2 (metas intermediárias, 2007), ambas do Inep.

- O **Inep não tem metas** para 2023 e 2025 ("excepcionalmente, as edições do Ideb 2023 e 2025 não possuem metas estipuladas"). O ciclo de metas acabou em 2021. A Portaria Inep 26/2024 criou um Grupo Técnico, e a Portaria 188/2024 uma Comissão para atualizar o Ideb **e pactuar um novo plano de metas**. O novo PNE (Lei 15.388/2026) não cita o Ideb; a estratégia 5.9 prevê um "índice similar". Ou seja, não há fórmula oficial nova.
- A **metodologia original** (Nota Técnica nº 2) é pública: trajetória logística. `ideb(t) = 10 / (1 + exp(-(ln(ideb0/(10-ideb0)) + γ·t)))`, com `γ = [ln(meta/(10-meta)) - ln(ideb0/(10-ideb0))] / T`. Brasil: meta 6,0 (AI 2021, T=16; AF 2025, T=20; EM 2028, T=23) a partir do Ideb 2005 (3,8; 3,5; 3,4); o tempo de convergência λ (anos até 9,9) sai do γ do Brasil (91, 102 e 113 anos). Cada UF, município, rede e escola usa o seu Ideb 2005 e a meta 9,9 em λ. Taxa de aprovação mínima 65% no Ideb inicial. Suavização nos primeiros anos. A trajetória continua depois de 2021, então dá para calcular 2023, 2025, 2027 etc. por esse método.
- **Teste de reprodução** contra as metas publicadas 2007–2021 (Anos Iniciais: 85,7% das metas de escola iguais na 1ª casa; Anos Finais: 82,3%; resto com diferença de 0,1): a nota fala em suavização de 4 e 8 anos, mas o que bate é 5 (AI) e 9 (AF), o que indica que as séries do ensino de 9 anos entraram. Ou seja, **dá para aproximar o Inep, não reproduzi-lo exatamente**.
- Tabelas criadas (vazias): `metas_da_instituicao`, `metas_do_municipio`, `metas_do_territorio`, com `versao_formula` e `parametros` (jsonb). Script `09_metas_estimadas.sql`.

### 8.1 Adaptação da base (16/12/2026)
Decisão do usuário: unidades sem Ideb em 2005 não ficam sem meta. Partem da **primeira edição com nota e rendimento**, rumo à mesma convergência (9,9 em 2005 + λ). Cobertura da meta de 2025 entre quem tem Ideb em 2025: instituições AI 96,9%, AF 97,2%, EM 87,9%; municípios 99,8% (AI), 99,8% (AF), 98,8% (EM). Sobram os que só têm edição 2025 (sem ano de partida anterior). **Aviso:** numa amostra de 22 mil instituições dos anos iniciais com 2005 e 2013, trocar a base de 2005 para 2013 muda a meta de 2025 em média 0,48 ponto (p90 1,0; máximo 3,7). Metas de base adaptada servem para o experimento, mas não comparam com as de base 2005; `parametros.ano_inicial` as distingue.

### 8.2 Anos Finais por município
A planilha `divulgacao_anos_finais_municipios_2025` entrou na carga (148.807 linhas de Ideb e 707.068 de aprovação). Conferida célula a célula em contagem contra a planilha (7 de 7 indicadores).
