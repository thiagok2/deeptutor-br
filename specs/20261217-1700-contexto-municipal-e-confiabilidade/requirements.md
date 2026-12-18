# Requisitos: confiabilidade do Ideb e contexto do município

## Objetivo
Antes de explicar o sucesso de uma escola ou de um município, saber **se o Ideb é confiável** e **em que contexto ele foi
obtido**. A base guarda do município só código, nome e UF. Esta spec traz dados públicos, com folga, para decidir depois o
que entra na análise. Alimenta a rodada por município (spec 20261217-0930).

## Onde os dados ficam
| Camada | O que é |
|---|---|
| `staging` | o dado como a fonte entrega, amplo. Só tabelas **novas**, com prefixo da fonte (`ibge_`, `fnde_`, `tesouro_`, `mds_`, `inep_`) |
| `observatorio` | só o que for escolhido para análise ou tela, já limpo, com ano e fonte |

As tabelas que já existem em `staging` não são lidas para escrita, alteradas nem apagadas.

## Amplo, mas não tudo
O banco tem limite (hoje cerca de 4 GB). Entra o tema que tiver uma ligação plausível com aprender, frequentar a escola ou manter a rede. Dentro do tema, entram as
variáveis e os recortes por idade e sexo ou cor, sem escolher agora.

**Fica de fora:** religião, nacionalidade, migração, entorno urbanístico, recortes exclusivos por setor censitário,
agropecuária e cadastro de empresas, e qualquer dado que identifique pessoa.

## Etapas (na ordem aprovada)

### 1. Confiabilidade do Ideb
| Dado | Grão | Fonte | Situação (arquivos abertos em 17/12) |
|---|---|---|---|
| Aprovação, reprovação e abandono por série | escola | Inep, taxas de rendimento 2025 | **viável** |
| Participação no Saeb: atingiu 80%? (sim ou não) | rede do município | FNDE, Portaria 1.068/2026 (VAAR, condicionalidade II) | **viável:** 5.569 municípios; 155 não atingiram, nenhum em Alagoas |
| Participação no Saeb: percentual | UF | microdados do Saeb 2023, `TS_ESCOLA` | por escola e município **não está nos arquivos abertos** (códigos mascarados) |
| Alunos por nível de proficiência | município, rede e localização | Inep, planilha municipal do Saeb 2019, 2021, 2023 e 2025 | **viável:** carregado |

### 2. Contexto do município, gasto e programas sociais
| Tema | Exemplos | Fonte | Situação |
|---|---|---|---|
| **Gasto por aluno** (prioridade) | despesa liquidada em educação ÷ matrículas da rede municipal | Tesouro, Siconfi + Censo | **viável:** 101 dos 102 de AL em 2024 |
| Outros dados de gasto | aplicação mínima, Fundeb, professor por aluno, despesa por subfunção | FNDE, SIOPE | **viável:** 102 de AL |
| Regras do Fundeb (VAAR) | diretor escolhido por mérito, redução de desigualdade, currículo | FNDE, mesma Portaria | **viável** |
| **VAAR recebido** (dinheiro por resultado) | complementação por rede: apurada de 2023 a 2025, prevista para 2026 | FNDE | **viável:** carregado |
| Despesa por função | saúde, assistência | Tesouro, Siconfi | **viável** |
| **Programas sociais** (prioridade) | famílias no Bolsa Família e no CadÚnico, BPC, condicionalidade de educação | MDS | **viável:** 509 campos por município e mês |
| População | total, urbana e rural, idade, cor ou raça, indígena e quilombola, densidade | IBGE, Censo 2022 | publicado por município |
| Crianças e escola | frequência por idade | IBGE | idem |
| Escolaridade dos adultos | alfabetização, nível de instrução | IBGE | idem |
| Renda e trabalho | renda por pessoa, desigualdade, ocupação | IBGE | idem |
| Casa | água, esgoto, lixo, banheiro, internet, bens, moradores | IBGE | idem |
| Família | responsável pelo domicílio, mães jovens, presença dos pais | IBGE | idem |
| Deslocamento, deficiência e autismo, favelas | | IBGE | idem |
| Economia | PIB por habitante e por setor | IBGE, PIB dos Municípios (até 2023) | idem |

### 3. Novos indicadores do Inep
| Dado | Grão | Fonte | Situação |
|---|---|---|---|
| Horas de aula por dia, esforço docente, alunos por turma, professores com curso superior | escola | indicadores educacionais 2025 | **viável** |
| Vínculo do professor (efetivo, temporário, terceirizado, CLT), por etapa e rede | município | Sinopse Estatística 2024, abas 2.x | **viável**; não há por escola |

O alunos por turma do Inep difere do nosso (27013928: 38,3 contra 35,2): a conta é outra. A tela continua com a nossa,
e a do Inep entra em `staging` com o nome da fonte.

### 4. Rede e questionários do Saeb
| Dado | Grão | Situação |
|---|---|---|
| Questionário do **secretário municipal de educação** (provimento do diretor, formação continuada, material, currículo, metas) | município | **viável:** código verdadeiro; 99 dos 102 de Alagoas preencheram |
| Questionários de diretor e de professor | só UF | código de escola e município mascarado: servem só para retrato estadual |

Não se tenta descobrir qual escola está por trás de um código mascarado.

**Perfil do secretário** (sexo, escolaridade, se ligada à educação, funções já exercidas e experiência): entra para a
análise do Brasil. Como há um por município, a resposta individual fica só no `staging` e o `observatorio` recebe totais
por estado e do país. Idade, cor, deficiência e textos livres não entram.

## Requisitos
1. **Alcance:** dados de município para os 5.570 municípios do Brasil, menos o **gasto (Siconfi e SIOPE), só Alagoas nesta
   rodada**. Dados de escola: Brasil no ano mais recente e
   Alagoas de 2019 a 2025.
2. **Série:** gasto e programas sociais por ano, de 2019 ao mais recente disponível; Censo 2022 é uma foto.
3. **Ligação:** código IBGE do município e código Inep da escola. O que não casar é contado e listado.
4. **Origem:** cada linha diz fonte, tabela de origem, ano de referência e data da carga.
5. **Sem dado:** fica vazio, nunca zero. Valor suprimido pela fonte é marcado como suprimido.
6. **Repetível:** um script por fonte, que pode rodar de novo sem duplicar e sem tocar em outras tabelas.
7. **Dado declarado:** gasto do SIOPE e do Siconfi é informado pelo próprio ente. Valores fora do razoável são sinalizados,
   não apagados.
8. **Dicionário:** um arquivo que diz o que é cada variável carregada, em linguagem simples.
9. **Banco local.** Produção só com confirmação.
10. **Volume sob controle:** o banco não vai para dezenas de gigas. Cada carga informa o tamanho das tabelas, e o banco
    inteiro fica abaixo de 10 GB. Arquivos baixados não entram nele.

## Gasto por aluno: qual número usar
O "investimento por aluno do ensino fundamental" do SIOPE **não é comparável entre municípios** (conferido em AL, 2024):
- na mediana, ele é a despesa da subfunção 361 (ensino fundamental) ÷ matrículas do fundamental;
- onde há muito gasto lançado como "administração geral", ele fica bem maior, o que indica que essa parte entra na
  conta. É inferência pelos números: o FNDE publica só "despesa com MDE no âmbito do ensino fundamental ÷ matrículas";
- Maceió é o município de AL com a maior parte em administração geral (29%) e aparece com R$ 18.705.

Os três são gravados em campos separados, e a escolha para a análise fica para depois:
`gasto_aluno_siope_fundamental`, `gasto_aluno_tesouro_liquidado` e `gasto_aluno_tesouro_empenhado`.
Maceió 2024: R$ 18.705, R$ 12.031 e R$ 13.692.

## Cuidados na análise
- Gasto, programas sociais, renda e escolaridade são **contexto**: servem para comparar municípios parecidos.
- Gasto é da rede, não da escola.
- A despesa do Siconfi exclui a intraorçamentária (entre órgãos do próprio município).
- A regra dos 80% é sim ou não; não serve para comparar municípios de AL, todos cumpriram.
- Bolsa Família mede pobreza mais do que efeito do programa; não dizer que "melhora" ou "piora" o Ideb.
- Censo 2022 descreve um momento; não explica mudança ao longo dos anos.

## Fora desta spec
- **ICMS educacional** (política nacional, EC 108/2020; em Alagoas, índice IQEAL): investigação à parte, a partir dos
  índices da SEFAZ e da norma estadual.
- Calcular relações com o Ideb (fica na spec 20261217-0930, com a lista de fatores escrita antes).
- Telas.

## Critérios de aceite
1. Maceió tem gasto por aluno e famílias no CadÚnico conferidos contra o site de cada fonte.
2. A escola 27013928 tem aprovação, reprovação e abandono conferidos.
3. Cobertura informada por tabela: quantos municípios e escolas, por ano.
4. Rodar duas vezes dá o mesmo conteúdo.
5. Todo item "a confirmar" termina como carregado ou como não disponível, com o motivo.
