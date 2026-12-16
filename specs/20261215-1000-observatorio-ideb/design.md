# Observatório Ideb — Design (rascunho para aprovação)

Parte de [requirements.md](requirements.md). **Chave de tudo que é escola = `nu_inep`** (decisão de 15/12/2026): Censo em staging (`co_entidade`), `tb_instituicao_sgp2`, `tb_instituicao` e os fatos de escola; `co_instituicao` do SGP2 é só atributo. Banco: EduTrilha Postgres, **local primeiro**. Sem Alembic: scripts manuais numerados. Não toca `trilhas.*` nem `identidade.*`.

## 1. Visão geral do fluxo

```
SGP2 (leitura) ──\copy──> staging.tb_instituicao_sgp2              (escolas com INEP)
SGP2 (leitura) ──\copy──> staging.tb_unidade_ensino_censo_inep     (Censo 2025, país)
SGP2 endereco.tb_uf/tb_municipio ─> observatorio.tb_uf/tb_municipio
ideb2025/*.xlsx ──Python──> observatorio.tb_ideb_* (direto, já tratado; sem staging)
staging (censo + instituicao_sgp2) + planilhas ──> observatorio.tb_instituicao
```

Os dados do Ideb já nascem tratados (longo, tipado), por isso vão direto ao `observatorio`. O `staging` só recebe cópias brutas do SGP2.

## 2. Scripts (pasta nova `scripts/observatorio/`, na raiz do workspace, ao lado de `mcp/`)

| Arquivo | O que faz |
|---|---|
| `01_esquema.sql` | cria esquema `observatorio`, dimensões e fatos vazios, comentários |
| `02_staging_sgp2.sql` | cria `staging.tb_instituicao_sgp2` |
| `03_copiar_sgp2.sh` | `psql \copy` de leitura no SGP2 → arquivo temporário → `\copy` no EduTrilha (Censo 2025, instituições, UF, município) |
| `04_dimensoes.sql` | carrega `tb_regiao`, `tb_uf`, `tb_municipio`, `tb_rede`, `tb_etapa` |
| `05_carregar_ideb.py` | lê as planilhas (`uv run --with openpyxl --with psycopg`), passa a longo, grava fatos e `tb_instituicao` |
| `06_visoes.sql` | visões de consulta |
| `07_conferir.sql` | contagens e relatório de ligações |

Cada script de carga roda dentro de uma transação, com `TRUNCATE` da tabela-alvo antes de recarregar (rodar duas vezes dá o mesmo resultado). Credenciais de leitura do SGP2 vêm de variável de ambiente, nunca gravadas nos scripts.

## 3. Ponte `staging`

### 3.1 `staging.tb_unidade_ensino_censo_inep`
Já existe (427 colunas). Troca as 3.322 linhas de Alagoas pelas 214.192 de 2025 do país, copiadas de `institucional.tb_unidade_ensino_censo_inep` do SGP2 (`nu_ano_censo = 2025`). Depois do passo 2.2, `co_instituicao` é preenchido por INEP.

### 3.2 `staging.tb_instituicao_sgp2` (nova, desnormalizada)
Só **escolas** (`co_tipo_instituicao = 3`) **com `nu_inep`** (~227 mil; as ~214 mil de 2025 mais escolas de anos anteriores já com INEP).

| Coluna | Origem no SGP2 |
|---|---|
| `nu_inep` char(8) **PK** | `tb_instituicao.nu_inep` (zeros à esquerda) |
| `co_instituicao` bigint único | `tb_instituicao.co_instituicao` (o código do SGP2 é só atributo) |
| `no_instituicao` | idem |
| `co_instituicao_pai` | idem |
| `co_uf`, `sg_uf`, `no_uf` | `tb_instituicao.co_uf` + `endereco.tb_uf` |
| `co_municipio`, `no_municipio` | idem + `endereco.tb_municipio` |
| `co_dependencia_administrativa`, `no_dependencia_administrativa` | `tb_dependencia_administrativa` |
| `co_situacao_funcionamento`, `no_situacao_funcionamento` | `tb_situacao_funcionamento` |
| `nu_ano_censo`, `ds_origem` | `tb_instituicao` |
| `dt_carga` | data da cópia |

Fora: secretarias e as ~217 mil escolas sem INEP (ver requisitos §2.3 e §7).

> **Vocabulário (16/12/2026):** no `observatorio` o nome é *instituição*, como no SGP: `tb_instituicao`, `tb_ideb_instituicao`, `tb_aprovacao_instituicao`, `no_instituicao`. A leitura de ausência (linha com valores / linha ND sem valores / sem linha) está em `scripts/observatorio/LEIAME.md` e nos comentários das tabelas.

> **Nomes (16/12/2026, decisão final):** o `observatorio` segue o padrão do EduTrilha, não o do SGP. O mapa vigente (substitui os nomes `tb_*`, `co_*`, `nu_*`, `vl_*` das seções abaixo) está em `scripts/observatorio/LEIAME.md` e em `01_esquema.sql`: `regioes`, `ufs`, `municipios`, `redes_de_ensino`, `etapas`, `instituicoes` (`id` uuid + `codigo_inep` único), fatos `ideb_da_instituicao`, `aprovacoes_da_instituicao`, `ideb_do_municipio`, `aprovacoes_do_municipio`, `ideb_do_territorio`, `aprovacoes_do_territorio` com chave natural composta (sem uuid). Colunas: `rendimento`, `proficiencia_mt`, `proficiencia_lp`, `nota_padronizada`, `ideb`, `meta_ideb`, `nota_de_avaliacao_estadual`, `motivo_sem_divulgacao`, `serie`, `aprovacao`, `edicao`, `etapa` (`ANOS_INICIAIS`...), `rede` (`MUNICIPAL`...). Só o `staging` mantém nomes livres.

## 4. Esquema `observatorio` (nomes antigos, ver nota acima)

Convenção do SGP2: prefixo `tb_`, `co_` código, `no_` nome, `nu_` número, `vl_` valor, `sg_` sigla. Toda tabela e coluna com `COMMENT` em português.

### 4.1 Dimensões
| Tabela | Colunas | Fonte |
|---|---|---|
| `tb_regiao` | `co_regiao` smallint PK, `no_regiao` | 5 linhas fixas (Censo: `co_regiao`/`no_regiao`) |
| `tb_uf` | `co_uf` smallint PK, `sg_uf` char(2) único, `no_uf`, `co_regiao` FK | SGP2 `endereco.tb_uf`; região pelo Censo |
| `tb_municipio` | `co_municipio` int PK, `no_municipio`, `co_uf` FK | SGP2 `endereco.tb_municipio` |
| `tb_rede` | `co_rede` smallint PK, `no_rede`, `ds_nivel` | Federal 1, Estadual 2, Municipal 3, Privada 4 (códigos do Censo, `tp_dependencia`); mais as redes agregadas da planilha: Pública, Total |
| `tb_etapa` | `co_etapa` char(3) PK, `no_etapa` | AI, AF, EM, EMI (Ensino Médio integrado) |

### 4.2 `tb_instituicao` (uma linha por INEP)
| Coluna | Observação |
|---|---|
| `nu_inep` char(8) PK | `ID_ESCOLA` da planilha preenchido com zeros à esquerda |
| `no_escola` | Censo; se não houver, nome da planilha |
| `co_municipio` FK | |
| `co_rede` FK | do Censo (`tp_dependencia`); senão do texto `REDE` da planilha |
| `tp_localizacao`, `tp_situacao_funcionamento` | do Censo, nulos se a escola não estiver nele |
| `co_instituicao_sgp2` bigint | de `staging.tb_instituicao_sgp2` por INEP, nulo se não achar |
| `in_censo_2025`, `in_ideb` boolean | de onde a escola veio |

Universo: união do Censo 2025 (214 mil) com as escolas que aparecem só no Ideb (fechadas ou antigas).

### 4.3 Fatos (normalizados: um ano novo é uma linha nova, nunca uma coluna nova)

Na planilha cada edição (2005…2025) é um bloco de colunas, e a aprovação de cada série é outro bloco. No banco **nenhum ano nem série vira coluna**: ambos viram linhas.

**`tb_ideb_instituicao`** — o resultado da escola numa etapa e edição. PK (`nu_inep`, `co_etapa`, `nu_edicao`); FK para `tb_instituicao` e `tb_etapa`.

**`tb_aprovacao_instituicao`** — a taxa de aprovação por série. PK (`nu_inep`, `co_etapa`, `nu_edicao`, `nu_serie`); FK para `tb_instituicao` e `tb_etapa` (não para `tb_ideb_instituicao`, porque uma escola pode ter aprovação sem Ideb numa edição). `nu_serie`: 1 a 5 (AI) ou 1 a 4 (AF e EM, séries da etapa); `0` = total da etapa. Colunas: `vl_aprovacao` (%).

As mesmas duas tabelas existem para os outros níveis, com a chave do território no lugar do INEP:
- `tb_ideb_municipio` e `tb_aprovacao_municipio`: chave (`co_municipio`, `co_rede`, `co_etapa`, `nu_edicao`[, `nu_serie`]).
- `tb_ideb_territorio` e `tb_aprovacao_territorio`: UF, região e Brasil; chave (`ds_nivel` {BRASIL, REGIAO, UF}, `co_territorio`, `co_rede`, `co_etapa`, `nu_edicao`[, `nu_serie`]).

Colunas de `tb_ideb_*` (nulo onde a fonte traz `-`):

| Coluna | Planilha (`VL_...` com o ano) | Escala |
|---|---|---|
| `vl_indicador_rendimento` | `INDICADOR_REND` | 0–1 (P) |
| `vl_nota_matematica`, `vl_nota_portugues` | `NOTA_MATEMATICA`, `NOTA_PORTUGUES` | proficiência |
| `vl_nota_media` | `NOTA_MEDIA` | média padronizada |
| `vl_ideb_observado` | `OBSERVADO` | 0–10 |
| `vl_ideb_projecao` | `PROJECAO` | meta/projeção |
| `in_nota_estadual` | `(*)`: valor com asterisco, ex. `202,97*` | média calculada com avaliações estaduais (provas extraviadas); o valor é gravado |
| `ds_motivo_nd` | `ND`, `ND*`, `ND**`, `ND***` | não divulgado: participantes insuficientes / a pedido (portaria) / a pedido da secretaria ou escola / material extraviado |
| `ds_fonte`, `dt_carga` | arquivo e aba; data | |

Regras de leitura confirmadas na planilha real (fase 3): `-` = não se aplica (sem linha); `ND...` = existe mas não foi divulgado (**gera linha**, com o motivo e indicadores nulos); valor com `*` = número válido, com a marca. Nenhum outro texto aparece. `vl_nota_media` e `vl_indicador_rendimento` têm 6 casas (o ruído de ponto flutuante da fonte é arredondado); aprovação tem 1 casa na fonte.

Mapa da aprovação para `nu_serie`: em **AI**, `APROVACAO_YYYY_SI_4` → 0 (total 1º ao 5º), `_SI` → 1, `_1` → 2, `_2` → 3, `_3` → 4, `_4` → 5. Em **AF e EM**, `_SI_4` → 0 (total) e `_1`…`_4` → 1 a 4. O leitor confere isso com a linha de rótulos (9) e falha se não bater.

**Staging como mesa de trabalho (opcional):** se a transformação ficar difícil de depurar em Python, grava-se a planilha como está (larga, texto) em `staging.ideb_*_larga` e o SQL faz o desdobramento. A **tabela final é sempre a normalizada** em `observatorio`. Começo direto em Python, sem tabela larga; se algo não bater, uso a larga.

### 4.4 Visões
- `vw_instituicao_ideb`: escola + município + UF + região + rede + todos os indicadores (uma linha por escola, etapa e edição).
- `vw_instituicao_ideb_atual`: a última edição com Ideb não nulo de cada escola e etapa.
- `vw_instituicoes_do_municipio`: lista de escolas por município/UF, com `co_instituicao_sgp2`.

### 4.5 Índices
`tb_instituicao(co_municipio)`, `tb_instituicao(co_instituicao_sgp2)`, `tb_ideb_instituicao(co_etapa, nu_edicao)`, `tb_aprovacao_instituicao(nu_inep, co_etapa, nu_edicao)`, `tb_municipio(co_uf)`.

## 5. Leitura das planilhas (`05_carregar_ideb.py`)
1. Abre cada `.xlsx` em modo somente leitura (`openpyxl`, 490 MB no total; uma aba por vez).
2. Acha a linha de códigos (a primeira com `VL_*`: linha 10) e a de rótulos (linha 9).
3. Chaves nas colunas fixas; indicadores pela expressão `VL_<indicador>_<ano>`. Cada ano vira uma linha.
4. `-` e células vazias = não se aplica. Linha sem nenhum indicador **e sem motivo ND** não é gravada.
5. UF/região/Brasil: as primeiras colunas não têm código; o nome (Norte, Rondônia, Brasil) é mapeado para `co_territorio` por `tb_uf`/`tb_regiao`. Notas de rodapé como `Privada (1)` e `Total (3)(4)` são limpas por expressão regular, e o texto original fica em `ds_rede_original`.
6. Ignora a pasta duplicada `... 2/`.
7. Escreve em lote por `COPY`.

## 6. Conferência (`07_conferir.sql`)
- Linhas por etapa e edição iguais às da planilha (contagem independente em Python).
- 20 escolas sorteadas comparadas, valor a valor, com a planilha.
- 214.192 escolas no Censo em staging; 0 `nu_inep` repetidos.
- Relatório: escolas do Ideb sem Censo, escolas do Censo sem Ideb, escolas sem `co_instituicao_sgp2`.

## 7. Riscos e decisões
- **~217 mil escolas do SGP2 sem INEP nem ano de Censo** (carga inicial de 28/02/2024): ficam de fora. Só 25 têm turma, nenhuma tem vínculo de sistema. O código de dependência delas é suspeito: "Escola Municipal" aparece com dependência 4 e "Escola Estadual" com 3, ou seja, um mapeamento legado diferente. Por isso a rede vem **sempre do Censo**, nunca dessas linhas.
- **Município do Ideb × SGP2:** só conferimos por código IBGE; nomes podem diferir em acento.
- **AF municipal:** não há planilha de município para Anos Finais na pasta. Fica fora; pedir ao Inep se necessário.
- **Sem FK para `identidade.escolas`:** a ligação com o app, no futuro, é por `nu_inep`, em outro pedido.
- **Acesso:** a conexão de leitura do SGP2 usa a credencial do projeto `sgp-db-migrationsb`; copiar o dado só para staging/observatório, nada é gravado no SGP2.
