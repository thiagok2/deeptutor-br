# Desenho: confiabilidade do Ideb e contexto do município

## Caminho do dado
```
fonte pública -> arquivo baixado (fora do git) -> staging.<fonte>_* (amplo) -> observatorio.* (escolhido, com ano e fonte)
```
Só a segunda seta carrega; a terceira é uma consulta SQL, que pode ser refeita sem baixar de novo.

## Scripts
Em `sis2tea-backend/scripts/observatorio/contexto/`, um por fonte, todos com `DESTINO=<url>` como os atuais.

| Arquivo | Faz |
|---|---|
| `comum.py` | baixar (com cópia local e conferência de tamanho), ler zip/xlsx/csv, gravar lote |
| `fontes.py` | endereço, ano e data de cada arquivo, num lugar só |
| `inep_escola.py` | rendimento |
| `inep_municipio.py` | níveis do Saeb |
| `inep_indicadores.py` | HAD, IED, ATU, DSU por escola |
| `inep_vinculo.py` | vínculo dos professores (Sinopse) |
| `inep_secretario.py` | questionário do secretário |
| `fnde.py` | Portaria do VAAR |
| `fnde_valor.py` | VAAR em reais por rede |
| `siope.py` | indicadores e despesa por subfunção declarados ao FNDE |
| `tesouro.py` | Siconfi |
| `mds.py` | Bolsa Família, CadÚnico, BPC |
| `ibge.py` | Censo 2022 e PIB |
| `publicar.sql` | monta o `observatorio` a partir do `staging` |

## Como gravar no staging
- Cada carga apaga e regrava **só o próprio recorte** (fonte + ano), numa transação: rodar de novo não duplica.
- Colunas fixas em toda tabela: `fonte`, `tabela_origem`, `ano_referencia`, `carregado_em`.
- Tabela larga (nomes originais) quando a fonte é um arquivo de colunas estáveis (Inep, MDS).
- Tabela longa (`codigo`, `variavel`, `recorte`, `valor`, `situacao`) quando são muitos recortes (IBGE, Siconfi, SIOPE).
- `situacao`: `ok`, `suprimido`, `sem_dado`. Valor só existe quando `ok`; nunca zero no lugar de vazio.
- Nada de `staging` já existente é alterado. Os scripts só criam e gravam tabelas com os cinco prefixos.

## Tabelas no observatorio
Uma tabela por fonte, para cada uma poder ser recarregada sozinha e cada linha dizer de onde veio.

| Tabela | Chave | Conteúdo |
|---|---|---|
| `rendimento_da_instituicao` | código Inep, ano | aprovação, reprovação e abandono por etapa (Brasil no ano mais recente, AL nos anteriores) |
| `indicadores_de_contexto_da_instituicao` | código Inep, ano | HAD, IED, ATU, DSU |
| `contexto_municipio` | código IBGE, ano, indicador | gasto, programas sociais, IBGE, vínculo, VAAR |
| `saeb_do_municipio` | código IBGE, ano, rede, série, componente | média e percentual de alunos por nível (2019 a 2025) |
| `rede_municipio` e `rede_municipio_pergunta` | código IBGE, ano, pergunta | respostas do secretário sobre a rede |
| `perfil_secretario` | UF ou BR, ano, pergunta, resposta | sexo, formação e experiência, somados |
| `dicionario` | indicador | nome simples, unidade, fonte, como se calcula, cuidado de leitura |

As tabelas de escola são gravadas pelo próprio script da fonte; o `staging` guarda o detalhe (todas as séries) de AL.

O dicionário sai também como `conhecimento/dicionario.md`.

## Volume (estimativa, a medir a cada carga; banco inteiro abaixo de 10 GB)
| Fonte | O que se guarda | Estimativa |
|---|---|---|
| Indicadores do Inep por escola | `staging` só AL; `observatorio` Brasil, uma linha por escola e ano | 100 MB |
| Siconfi | só educação (com subfunções), saúde, assistência e total | 150 MB |
| IBGE | cerca de 200 variáveis escolhidas, não as tabelas inteiras | 150 MB |
| MDS | dezembro de cada ano, colunas escolhidas | 20 MB |
| Saeb (níveis), SIOPE, VAAR, secretário | tudo o que foi escolhido | 80 MB |

Cada carga informa o tamanho das tabelas. As estimativas não são teto: o recorte é revisto se o banco chegar perto de 10 GB.

## Contas próprias
- **Gasto por aluno**, em três campos: SIOPE (fundamental, como publicado) e Siconfi DCA anexo I-E, função 12, sem
  intraorçamentárias, liquidada e empenhada, ÷ matrículas da rede municipal no Censo do mesmo ano. Sem matrícula ou sem
  declaração: vazio.
- **Sinal de valor estranho:** gasto por aluno abaixo da metade ou acima do dobro da mediana da UF. Sinaliza, não apaga.
- **Programas sociais:** foto de dezembro de cada ano (ou o último mês), em número e em % da população. Média de meses
  fica fora, para não misturar mudança de regra do programa.

## Campos em dinheiro (para a correção pela inflação)
Todos estão em **reais do ano** (`ano_referencia`), sem correção. Depois entra um campo novo, já corrigido, ao lado do
original. Cada carga nova com dinheiro acrescenta sua linha aqui.

| Tabela | Campo | O que é dinheiro |
|---|---|---|
| `observatorio.contexto_municipio` | `valor` | só os indicadores `despesa_*`, `gasto_aluno_tesouro_liquidado`, `gasto_aluno_tesouro_empenhado`, `gasto_aluno_siope_*`, `gasto_professor_por_aluno_siope`, `vaar_valor`, `vaar_valor_previsto`, `transferencia_renda_valor_medio`, `bpc_valor_mes`, `renda_domiciliar_per_capita_*`, `pib_mil_reais` (em milhares de R$) |
| `staging.tesouro_despesa_funcao` | `valor` | todas as linhas |
| `staging.fnde_siope_subfuncao` | `empenhada`, `liquidada`, `paga` | todas as linhas |
| `staging.fnde_siope_indicador` | `valor` | códigos 2.10, 4.1 a 4.11, 4.14, 4.15, 7.x e 8.x; os demais são percentuais |
| `staging.fnde_vaar_valor` | `valor`, `ja_repassado` | todas as linhas |
| `staging.mds_programas_municipio` | `pbf_vlr_medio_benef_f`, `pab_valor_medio_d`, `pab_valor_pago_d`, `bpc_val_f` | todas as linhas |

| `staging.ibge_municipio` | `valor` | variáveis 13431 e 13534 (renda) e 37 (PIB, em milhares) |

Percentuais e marcas 0 ou 1 (como `gasto_aluno_tesouro_valor_estranho`) não se corrigem.

## Fontes que pedem cuidado
- **VAAR:** PDF de 138 páginas; lido com `pypdf`. A carga falha se não vierem 5.569 municípios e 27 UFs.
  A Portaria não cita a edição do Saeb. O ciclo 2027 usa o Saeb 2025, conferido pelos dados: entre os 155 municípios que
  não atingiram os 80%, 13% ficaram sem Ideb municipal dos anos iniciais em 2025, contra 0,08% dos demais.
- **Siconfi:** uma chamada por município e ano (cerca de 39 mil para 2019 a 2025). Roda em segundo plano, com pausa de
  1 s (umas 15 horas), guardando o recorte de cada resposta para continuar de onde parou. A demora é o número de
  chamadas, não o volume. Antes do Brasil, testar o arquivo anual consolidado do Tesouro (FINBRA).
- **SIOPE:** filtro por município não funciona; baixar a UF inteira.
- **QEdu:** recusa acesso automático; não é usado.

## Ordem e ambiente
Alagoas primeiro, para conferir; depois o Brasil. Tudo no banco local. Produção só com confirmação.
Dependências novas (`openpyxl`, `pypdf`) ficam num `requirements.txt` da pasta; Dockerfile e deploy não mudam.

## Testes
Só das contas e das leituras que podem errar em silêncio: parser do VAAR, supressão vira vazio, gasto por aluno,
repetir a carga sem duplicar.

## Dados dos planos de educação (PME e PEE)
Objetivo: ter na base os dados que os municípios e o estado citam no diagnóstico, nas metas e no monitoramento dos planos,
para apoiar a construção. Base de comparação: as 20 metas do PNE 2014–2024 (que os planos municipais copiaram) e as
metas do PNE 2026–2036 (Lei 15.388/2026). Os indicadores oficiais por meta do novo PNE (prazo do Inep: ~out/2026) não
foram encontrados publicados; conferir de novo antes de fechar a lista.

| Tema do plano | Dado citado | Situação na base | O que falta e fonte provável |
|---|---|---|---|
| Demografia | população por idade, sexo, cor, rural/urbana | Censo 2022 carregado (faixas largas) | população por idade simples (0 a 3, 4 e 5, 6 a 14, 15 a 17, 18 a 24): tabela SIDRA do Censo; projeção por idade só existe por UF (IBGE) |
| Demografia | nascimentos (demanda futura de creche) | falta | Sinasc (DataSUS), por município e ano |
| Renda e pobreza | renda, CadÚnico, Bolsa Família, BPC, PIB | carregado | IDH-M (Atlas, só 2010) se o plano citar |
| Metas 1 a 3 (atendimento) | matrículas por etapa e rede; taxa de atendimento | matrículas no Censo Escolar por escola; falta somar por município e dividir pela população da faixa | agregado municipal por etapa + população por idade |
| Meta 4 (inclusão) | matrículas de educação especial, AEE, classes comuns | falta no nível município | Censo Escolar (já baixado por escola); deficiência no Censo 2022 |
| Meta 5 (alfabetização) | crianças alfabetizadas, metas | script pronto (tarefa 7b); analfabetismo 15+ do Censo 2022 já carregado | — |
| Meta 6 (tempo integral) | % de matrículas e escolas em tempo integral | carregado (2025) | série de anos anteriores |
| Meta 7 (Ideb e fluxo) | Ideb, metas, aprovação, Saeb | carregado | — |
| Meta 8 (escolaridade média) | anos de estudo 18 a 29, rural, mais pobres, negros e brancos | só níveis de instrução do Censo 2022 | tabelas SIDRA do Censo por cor e situação |
| Meta 9 e 10 (EJA) | matrículas de EJA, EJA integrada à profissional | falta | Censo Escolar |
| Metas 11 a 14 (técnico, superior) | matrículas, taxas | fora do alcance municipal desta rodada | Censo da Educação Superior, só se o plano pedir |
| Metas 15 a 18 (profissionais) | formação adequada, vínculo, remuneração, plano de carreira | vínculo e indicadores ATU, DSU, ESF carregados | adequação da formação docente (Inep, grupos 1 a 5), salário médio do professor (RAIS/PNAD, só UF), plano de carreira (MUNIC, IBGE) |
| Meta 19 (gestão democrática) | critério de escolha do diretor, conselhos | VAAR e questionário do secretário | MUNIC (IBGE) para conselhos e fórum |
| Meta 20 (financiamento) | gasto por aluno, % da receita em MDE, Fundeb, % do PIB | despesa por função e MDE 2024; PIB | SIOPE de 2019 a 2023 e 2025 (serviço fora do ar), receita do Fundeb, % do PIB calculável (despesa ÷ PIB) |

Prioridade alta (todo plano cita): população por idade simples, matrículas por etapa e atendimento, educação especial,
EJA, formação docente adequada, % do PIB em educação. Prioridade média: Sinasc, escolaridade média por grupo, MUNIC.
O estado precisa dos mesmos dados somados na UF (Censo via IBGE nível UF, Siconfi do ente 27), nunca a média dos municípios.

### Conferência com um relatório real (TCE-AL, Radiografia da Educação Básica 2019 de Maceió)
Único relatório com dados de Maceió achado na web (17/12/2026). Não achamos relatório de monitoramento do PME de Maceió
pela prefeitura nem do PEE-AL (só a Lei 7.795/2016). O que o TCE-AL cita e a situação na base:
carregado: população, renda, matrículas por etapa e rede, docentes por vínculo, horas-aula, Ideb, rendimento, MDE 25%,
Fundeb na remuneração (SIOPE só 2024), atendimento da creche e pré-escola (metas 1).
falta: IDHM e Gini (Atlas e IBGE), IFDM Educação (Firjan), estabelecimentos e turmas por município (Sinopse 3 e 4),
rendimento rural e urbano por município, SIOPE de 2019 a 2023 e 2025 (serviço fora do ar), valor por aluno do Fundeb
(cálculo "perdas do Fundeb": vagas a criar × valor por aluno).

### O que planos de outras cidades e estados citam (pesquisa de 17/12/2026)
Lidos: relatórios de monitoramento do PME de Goiânia (2025), Rio de Janeiro (2025), Maricá (2015–2025), Francisco Beltrão (2024),
Pontal do Araguaia (2024) e dos PEE da Bahia (2025) e de Goiás (2016). Todos seguem os **indicadores oficiais das 20 metas do
PNE 2014–2024** (1A, 1B, 2A … 20B), com dados do Inep (Censo Escolar, Saeb, Ideb), IBGE (Censo, PNAD), SIOPE e Fundeb.
Pouco citam IDH, Gini, Sinasc ou CadÚnico (os de Maceió/TCE-AL citam IDHM e Gini). Francisco Beltrão escreve "Nenhum" nas metas
8, 9, 12 e 13 e diz que não há dado oficial por município para parte delas: é a lacuna que o município sente.
O Inep publica o Painel de Monitoramento do PNE só como painel Power BI (sem planilha); não há API.

Situação por indicador oficial (42): **temos 18**, **parcial 11**, **faltam 13** (7 de ensino superior, fora do escopo).
"Temos" quer dizer variável comparável, não a mesma conta oficial (1A e 1B usam PNAD/Censo; aqui matrícula ÷ população e Censo 2022).
- Temos: 1A, 1B, 3A, 4B, 5A–C (Criança Alfabetizada), 6A, 6B, 7A–C, 8A, 8D, 9A, 11A, 15, 20A.
- Parcial (dá para fechar com fonte já baixada ou tabela do Censo 2022): 2A e 2B (concluintes aos 14 e 16 anos), 3B (15–17 no ensino
  médio), 4A (deficiência que frequenta escola: tabelas 10139 e 10140 do Censo), 4C (AEE: microdados do Censo Escolar),
  10 (EJA integrada à profissional: Censo Escolar), 11B e 11C (expansão da EPT: série de matrículas), 16A e 16B (pós-graduação e
  formação continuada: Censo Escolar, docentes), 20B (Fundeb: valor por aluno).
- Faltam: 8B e 8C (rural e 25% mais pobres, Censo 2022 sem recorte municipal), 9B (analfabetismo funcional), 17 (salário docente,
  só PNAD por UF), 18 (plano de carreira, MUNIC), 19 (gestão democrática, MUNIC e Saeb), 12–14 (superior).
Fontes a acrescentar, por ordem de ganho: (1) Censo Escolar 2024 já baixado: AEE, pós-graduação docente, EJA integrada, tempo
integral, escolas por localização; (2) indicadores do Inep por município: distorção idade-série (citada em quase todos os
relatórios; não carregada); (3) tabelas do Censo 2022 por nível de ensino e deficiência; (4) série de matrículas de anos
anteriores (Sinopse de cada ano); (5) MUNIC do IBGE; (6) SIOPE dos outros anos quando o serviço voltar.

Atualização (tarefa 11): entraram 3B (aproximado, 15 a 17 anos no ensino médio regular ÷ população) e 4A (taxa de escolarização com
e sem deficiência), mais distorção idade-série, estabelecimentos, turmas e docentes. Com isso: **temos 20**, **parcial 9**, faltam 13.
16A e 16B (pós-graduação e formação continuada de docentes) não têm fonte aberta por município: o microdado aberto do Censo
Escolar só traz a tabela de escolas, e a Sinopse não separa pós-graduação.
