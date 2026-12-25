# Roteiro: onde cada dado entra na história

Gerado em 25/12/2026 a partir do dicionário do Observatório (829 indicadores) e das seções das abas (`contexto_abas.py`).
Destino: a sessão da página da história (1 a 4), o detalhe de uma aba, ou a miscelânea. Nada é apagado: o que vai para a
história continua também na sua aba.

## Resumo

- Indicadores no dicionário: 829.
- Já aparecem numa seção de alguma aba: 789.
- Sem seção: 40, dos quais 14 são só a referência de comparação ("valor do meio dos municípios"), que aparece junto do número da rede.

## Sessões da história e de onde vem cada conjunto de gráficos

1. **Como está o Ideb.** 1.1 Ideb da rede (plano da rede, Inep) e linha do tempo do município (Maceió, Querido Diário revisado). 1.2 Mapa de calor das escolas pelo Ideb (novo; Inep, Ideb por escola; Censo, alunos).
2. **O que ajuda a explicar o Ideb.** 2.1 Níveis do Saeb da rede municipal (Inep, microdados). 2.2 Aprovação e fluxo (seções transição e distorção). 2.3 Participação no Saeb. 2.4 Quem ensina e a estrutura (formação e vínculo, escolas, questionário do Saeb).
3. **O impacto no dinheiro.** 3.1 VAAR (FNDE; plano da rede) e ICMS pela nota (Sefaz-AL). 3.2 PDDE (FNDE, PDDE Info e Portal da Transparência): mapa das escolas e série da rede. 3.3 Quanto entra (guia das receitas; Fundeb, FNDE, impostos um a um, Siconfi). 3.4 Onde vai (dinheiro da rede por tipo e fonte, MSC do Siconfi; gasto por aluno e por etapa, Siope; por área). 3.5 As regras (mínimos legais). 3.6 Quanto dá para ganhar (plano da rede).
4. **Quem está agindo** (só Governança, nota interna). Compras de soluções de educação e software (PNCP e portal de Maceió) e notícias.
- **Todas as escolas** (fim da página): em quais escolas agir (Saeb por escola) e PDDE escola por escola.

## Seções das abas e destino

- **demografia / Domicílios e deslocamento** (`domicilios`, 21 indicadores): miscelânea da aba Demografia.
- **demografia / Escolaridade e analfabetismo** (`escolaridade`, 33 indicadores): aba Demografia (detalhe).
- **demografia / Faixas de idade da escola** (`faixas`, 5 indicadores): aba Demografia (detalhe).
- **demografia / Frequência à escola e atendimento** (`frequencia`, 25 indicadores): aba Demografia (detalhe).
- **demografia / População por idade** (`idade`, 29 indicadores): aba Demografia (detalhe).
- **demografia / População e território** (`populacao`, 15 indicadores): aba Demografia (detalhe).
- **demografia / Renda e programas sociais** (`renda`, 32 indicadores): aba Demografia (detalhe).
- **financiamento / Despesa em educação e assistência** (`despesa`, 4 indicadores): aba Financiamento (detalhe).
- **financiamento / Com que dinheiro a educação foi paga** (`despesa_fonte`, 17 indicadores): 3.4 Onde vai.
- **financiamento / Despesa com educação por tipo e por item** (`despesa_tipo`, 23 indicadores): 3.4 Onde vai.
- **financiamento / Repasses do FNDE** (`fnde`, 16 indicadores): 3.3 Quanto entra (repasses do FNDE, também por aluno).
- **financiamento / Quanto entrou de Fundeb** (`fundeb`, 7 indicadores): 3.3 Quanto entra.
- **financiamento / Gasto por aluno** (`gasto_aluno`, 4 indicadores): 3.4 Onde vai.
- **financiamento / Para onde vai o gasto** (`gasto_area`, 18 indicadores): 3.4 Onde vai.
- **financiamento / Gasto por aluno em cada etapa** (`gasto_etapa`, 6 indicadores): 3.4 Onde vai (creche: gasto por criança).
- **financiamento / Mínimos legais** (`limites`, 12 indicadores): 3.5 As regras.
- **financiamento / PDDE: dinheiro direto na conta da escola** (`pdde`, 10 indicadores): 3.2 PDDE.
- **financiamento / Educação e a economia local** (`pib`, 3 indicadores): miscelânea da aba Financiamento.
- **financiamento / Receita da prefeitura** (`receita`, 8 indicadores): 3.3 Quanto entra.
- **financiamento / De onde vem o dinheiro: impostos um a um e dinheiro carimbado** (`receita_msc`, 47 indicadores): 3.3 Quanto entra.
- **financiamento / Dinheiro que depende de resultado** (`resultado`, 17 indicadores): 3.1 Dinheiro que depende do resultado.
- **rede / Docentes** (`docentes`, 42 indicadores): aba Rede (detalhe; corpo técnico por 100 alunos fica visível).
- **rede / Escolas** (`escolas`, 18 indicadores): 2.4 Quem ensina e a estrutura.
- **rede / Formação e vínculo dos docentes** (`formacao`, 60 indicadores): 2.4 Quem ensina e a estrutura (temporários).
- **rede / Tempo integral** (`integral`, 80 indicadores): aba Rede (detalhe).
- **rede / Matrículas** (`matriculas`, 62 indicadores): aba Rede (detalhe; matrículas por série ficam visíveis).
- **rede / Escolas e professores, segundo o questionário do Saeb** (`questionarios`, 10 indicadores): 2.4 Quem ensina e a estrutura (diretor).
- **rede / Participação no Saeb** (`saeb_participacao`, 12 indicadores): 2.3 Participação no Saeb.
- **rede / Salário e vínculos (RAIS)** (`salarios`, 83 indicadores): miscelânea da aba Rede.
- **rede / Para onde vão os alunos no ano seguinte** (`transicao`, 12 indicadores): 2.2 Aprovação e fluxo.
- **rede / Turmas** (`turmas`, 42 indicadores): aba Rede (detalhe).
- **resultados / Crianças alfabetizadas** (`alfabetizacao`, 4 indicadores): 1 Como está o Ideb (detalhe na aba Resultados).
- **resultados / Distorção idade-série** (`distorcao`, 12 indicadores): 2.2 Aprovação e fluxo.

## Dados que não passam pelo dicionário (quadros próprios)

- VAAR da rede, condições e perdas (FNDE): 3.1.
- Plano de ganho: alavancas, esforço por aluno, escolas do Saeb: 3.6 e Todas as escolas.
- Dinheiro da rede pela MSC (receita e despesa por tipo e fonte): 3.3 e 3.4.
- Guia das receitas e alerta de cobertura: 3.3.
- PDDE por escola (PDDE Info) e mapa das escolas: 3.2 e Todas as escolas.
- Linha do tempo (Maceió): 1.1.
- Governança: ICMS acima e abaixo da média, PDDE travado, radar, mapa do resultado: Governança, sessão 3.
- Compras de soluções e notícias: Governança, sessão 4.

## Sem seção hoje (vão para a miscelânea, salvo a referência de comparação)

- `aplicacao_mde_percentual_meio_municipios`: Impostos aplicados em ensino (mínimo 25%): valor do meio dos municípios (EduTrilha: valor do meio dos municípios). Destino: referência de comparação.
- `despesa_assistencia_empenhada`: Despesa em assistência (empenhada) (Tesouro Nacional, Siconfi). Destino: miscelânea.
- `despesa_assistencia_empenhada_corrigido_ipca`: Despesa em assistência (empenhada) (R$ de 2025, corrigido pelo IPCA) (IBGE, IPCA aplicado pelo EduTrilha). Destino: miscelânea.
- `despesa_educacao_empenhada`: Despesa em educação (empenhada) (Tesouro Nacional, Siconfi). Destino: miscelânea.
- `despesa_educacao_empenhada_corrigido_ipca`: Despesa em educação (empenhada) (R$ de 2025, corrigido pelo IPCA) (IBGE, IPCA aplicado pelo EduTrilha). Destino: miscelânea.
- `despesa_saude_empenhada`: Despesa em saúde (empenhada) (Tesouro Nacional, Siconfi). Destino: miscelânea.
- `despesa_saude_empenhada_corrigido_ipca`: Despesa em saúde (empenhada) (R$ de 2025, corrigido pelo IPCA) (IBGE, IPCA aplicado pelo EduTrilha). Destino: miscelânea.
- `despesa_saude_liquidada`: Despesa em saúde (liquidada) (Tesouro Nacional, Siconfi). Destino: miscelânea.
- `despesa_saude_liquidada_corrigido_ipca`: Despesa em saúde (liquidada) (R$ de 2025, corrigido pelo IPCA) (IBGE, IPCA aplicado pelo EduTrilha). Destino: miscelânea.
- `fnde_por_aluno_meio_municipios`: Repasses do FNDE por aluno ao ano: valor do meio dos municípios (EduTrilha: valor do meio dos municípios). Destino: referência de comparação.
- `fnde_por_aluno_meio_municipios_corrigido_ipca`: Repasses do FNDE por aluno ao ano: valor do meio dos municípios (R$ de 2025, corrigido pelo IPCA) (IBGE, IPCA aplicado pelo EduTrilha). Destino: referência de comparação.
- `fundeb_percentual_do_gasto_meio_municipios`: Fundeb sobre o gasto declarado com educação: valor do meio dos municípios (EduTrilha: valor do meio dos municípios). Destino: referência de comparação.
- `fundeb_remuneracao_percentual_meio_municipios`: Fundeb em salários da educação (mínimo 70%): valor do meio dos municípios (EduTrilha: valor do meio dos municípios). Destino: referência de comparação.
- `fundeb_sobra_percentual_meio_municipios`: Fundeb que sobrou no ano (máximo 10%): valor do meio dos municípios (EduTrilha: valor do meio dos municípios). Destino: referência de comparação.
- `gasto_aluno_municipios_empenhado`: Gasto em educação por aluno dos municípios somados (empenhado) (EduTrilha: contas sobre dados carregados). Destino: miscelânea.
- `gasto_aluno_municipios_empenhado_corrigido_ipca`: Gasto em educação por aluno dos municípios somados (empenhado) (R$ de 2025, corrigido pelo IPCA) (IBGE, IPCA aplicado pelo EduTrilha). Destino: miscelânea.
- `gasto_aluno_municipios_quantidade`: Municípios incluídos no gasto por aluno somado (EduTrilha: contas sobre dados carregados). Destino: miscelânea.
- `gasto_aluno_siope_basica`: Investimento por aluno publicado pelo SIOPE (básica) (FNDE, SIOPE). Destino: miscelânea.
- `gasto_aluno_siope_basica_corrigido_ipca`: Investimento por aluno publicado pelo SIOPE (básica) (R$ de 2025, corrigido pelo IPCA) (IBGE, IPCA aplicado pelo EduTrilha). Destino: miscelânea.
- `gasto_aluno_siope_fundamental`: Investimento por aluno publicado pelo SIOPE (fundamental) (FNDE, SIOPE). Destino: miscelânea.
- `gasto_aluno_siope_fundamental_corrigido_ipca`: Investimento por aluno publicado pelo SIOPE (fundamental) (R$ de 2025, corrigido pelo IPCA) (IBGE, IPCA aplicado pelo EduTrilha). Destino: miscelânea.
- `gasto_aluno_tesouro_empenhado`: Gasto em educação por aluno (empenhado) (EduTrilha: Siconfi e Censo Escolar). Destino: miscelânea.
- `gasto_aluno_tesouro_empenhado_corrigido_ipca`: Gasto em educação por aluno (empenhado) (R$ de 2025, corrigido pelo IPCA) (IBGE, IPCA aplicado pelo EduTrilha). Destino: miscelânea.
- `gasto_aluno_tesouro_valor_estranho`: Gasto por aluno fora do esperado (EduTrilha: Siconfi e Censo Escolar). Destino: miscelânea.
- `gasto_professor_por_aluno_siope`: Despesa com professores por aluno (FNDE, SIOPE). Destino: miscelânea.
- `gasto_professor_por_aluno_siope_corrigido_ipca`: Despesa com professores por aluno (R$ de 2025, corrigido pelo IPCA) (IBGE, IPCA aplicado pelo EduTrilha). Destino: miscelânea.
- `siope_gasto_aluno_creche_meio_municipios`: Creche: gasto por criança ao ano: valor do meio dos municípios (EduTrilha: valor do meio dos municípios). Destino: referência de comparação.
- `siope_gasto_aluno_creche_meio_municipios_corrigido_ipca`: Creche: gasto por criança ao ano: valor do meio dos municípios (R$ de 2025, corrigido pelo IPCA) (IBGE, IPCA aplicado pelo EduTrilha). Destino: referência de comparação.
- `siope_gasto_aluno_fundamental_meio_municipios`: Fundamental: gasto por aluno ao ano: valor do meio dos municípios (EduTrilha: valor do meio dos municípios). Destino: referência de comparação.
- `siope_gasto_aluno_fundamental_meio_municipios_corrigido_ipca`: Fundamental: gasto por aluno ao ano: valor do meio dos municípios (R$ de 2025, corrigido pelo IPCA) (IBGE, IPCA aplicado pelo EduTrilha). Destino: referência de comparação.
- `siope_gasto_aluno_pre_escola_meio_municipios`: Pré-escola: gasto por criança ao ano: valor do meio dos municípios (EduTrilha: valor do meio dos municípios). Destino: referência de comparação.
- `siope_gasto_aluno_pre_escola_meio_municipios_corrigido_ipca`: Pré-escola: gasto por criança ao ano: valor do meio dos municípios (R$ de 2025, corrigido pelo IPCA) (IBGE, IPCA aplicado pelo EduTrilha). Destino: referência de comparação.
- `vaat_capital_percentual_meio_municipios`: VAAT em obras e equipamentos (mínimo 15%): valor do meio dos municípios (EduTrilha: valor do meio dos municípios). Destino: referência de comparação.
- `vaat_infantil_percentual_meio_municipios`: VAAT na educação infantil: valor do meio dos municípios (EduTrilha: valor do meio dos municípios). Destino: referência de comparação.
- `vinculo_anos_finais_clt_percentual`: Professores clt na rede municipal (anos finais) (Inep, Sinopse Estatística da Educação Básica). Destino: miscelânea.
- `vinculo_anos_iniciais_clt_percentual`: Professores clt na rede municipal (anos iniciais) (Inep, Sinopse Estatística da Educação Básica). Destino: miscelânea.
- `vinculo_basica_clt_percentual`: Professores clt na rede municipal (básica) (Inep, Sinopse Estatística da Educação Básica). Destino: miscelânea.
- `vinculo_creche_clt_percentual`: Professores clt na rede municipal (creche) (Inep, Sinopse Estatística da Educação Básica). Destino: miscelânea.
- `vinculo_medio_clt_percentual`: Professores clt na rede municipal (médio) (Inep, Sinopse Estatística da Educação Básica). Destino: miscelânea.
- `vinculo_pre_escola_clt_percentual`: Professores clt na rede municipal (pré-escola) (Inep, Sinopse Estatística da Educação Básica). Destino: miscelânea.

## Anexo: os 829 indicadores

Indicador | nome | fonte | seção de hoje
--- | --- | --- | ---
`alfabetizacao_alunos_percentual` | Crianças alfabetizadas no 2º ano (rede municipal) | Inep, Criança Alfabetizada | resultados/alfabetizacao
`alfabetizacao_branca` | Alfabetização de 15 anos ou mais (branca) | IBGE | demografia/escolaridade
`alfabetizacao_indigena` | Alfabetização de 15 anos ou mais (indígena) | IBGE | demografia/escolaridade
`alfabetizacao_meta_percentual` | Meta de crianças alfabetizadas no ano | Inep, Criança Alfabetizada | resultados/alfabetizacao
`alfabetizacao_nivel` | Nível Criança Alfabetizada | Inep, Criança Alfabetizada | resultados/alfabetizacao
`alfabetizacao_parda` | Alfabetização de 15 anos ou mais (parda) | IBGE | demografia/escolaridade
`alfabetizacao_participacao_percentual` | Participação na avaliação de alfabetização | Inep, Criança Alfabetizada | resultados/alfabetizacao
`alfabetizacao_preta` | Alfabetização de 15 anos ou mais (preta) | IBGE | demografia/escolaridade
`alfabetizacao_total` | Alfabetização de 15 anos ou mais (total) | IBGE | demografia/escolaridade
`analfabetismo_taxa_18_a_24_anos_branca` | Taxa de analfabetismo, 15 anos ou mais (18 a 24 anos branca) | IBGE | demografia/escolaridade
`analfabetismo_taxa_18_a_24_anos_parda` | Taxa de analfabetismo, 15 anos ou mais (18 a 24 anos parda) | IBGE | demografia/escolaridade
`analfabetismo_taxa_18_a_24_anos_preta` | Taxa de analfabetismo, 15 anos ou mais (18 a 24 anos preta) | IBGE | demografia/escolaridade
`analfabetismo_taxa_18_a_24_anos_total` | Taxa de analfabetismo, 15 anos ou mais (18 a 24 anos total) | IBGE | demografia/escolaridade
`analfabetismo_taxa_60_anos_ou_mais_branca` | Taxa de analfabetismo, 15 anos ou mais (60 anos ou mais branca) | IBGE | demografia/escolaridade
`analfabetismo_taxa_60_anos_ou_mais_parda` | Taxa de analfabetismo, 15 anos ou mais (60 anos ou mais parda) | IBGE | demografia/escolaridade
`analfabetismo_taxa_60_anos_ou_mais_preta` | Taxa de analfabetismo, 15 anos ou mais (60 anos ou mais preta) | IBGE | demografia/escolaridade
`analfabetismo_taxa_60_anos_ou_mais_total` | Taxa de analfabetismo, 15 anos ou mais (60 anos ou mais total) | IBGE | demografia/escolaridade
`analfabetismo_taxa_total_branca` | Taxa de analfabetismo, 15 anos ou mais (total branca) | IBGE | demografia/escolaridade
`analfabetismo_taxa_total_parda` | Taxa de analfabetismo, 15 anos ou mais (total parda) | IBGE | demografia/escolaridade
`analfabetismo_taxa_total_preta` | Taxa de analfabetismo, 15 anos ou mais (total preta) | IBGE | demografia/escolaridade
`analfabetismo_taxa_total_total` | Taxa de analfabetismo, 15 anos ou mais (total total) | IBGE | demografia/escolaridade
`anos_estudo_medio_18_a_24_anos_branca` | Anos de estudo em média (18 a 24 anos branca) | IBGE | demografia/escolaridade
`anos_estudo_medio_18_a_24_anos_parda` | Anos de estudo em média (18 a 24 anos parda) | IBGE | demografia/escolaridade
`anos_estudo_medio_18_a_24_anos_preta` | Anos de estudo em média (18 a 24 anos preta) | IBGE | demografia/escolaridade
`anos_estudo_medio_18_a_24_anos_total` | Anos de estudo em média (18 a 24 anos total) | IBGE | demografia/escolaridade
`anos_estudo_medio_25_a_29_anos_branca` | Anos de estudo em média (25 a 29 anos branca) | IBGE | demografia/escolaridade
`anos_estudo_medio_25_a_29_anos_parda` | Anos de estudo em média (25 a 29 anos parda) | IBGE | demografia/escolaridade
`anos_estudo_medio_25_a_29_anos_preta` | Anos de estudo em média (25 a 29 anos preta) | IBGE | demografia/escolaridade
`anos_estudo_medio_25_a_29_anos_total` | Anos de estudo em média (25 a 29 anos total) | IBGE | demografia/escolaridade
`anos_estudo_medio_25_anos_ou_mais_branca` | Anos de estudo em média (25 anos ou mais branca) | IBGE | demografia/escolaridade
`anos_estudo_medio_25_anos_ou_mais_parda` | Anos de estudo em média (25 anos ou mais parda) | IBGE | demografia/escolaridade
`anos_estudo_medio_25_anos_ou_mais_preta` | Anos de estudo em média (25 anos ou mais preta) | IBGE | demografia/escolaridade
`anos_estudo_medio_25_anos_ou_mais_total` | Anos de estudo em média (25 anos ou mais total) | IBGE | demografia/escolaridade
`aplicacao_mde_percentual` | Impostos aplicados em ensino (mínimo 25%) | FNDE, SIOPE | financiamento/limites
`aplicacao_mde_percentual_meio_municipios` | Impostos aplicados em ensino (mínimo 25%): valor do meio dos municípios | EduTrilha: valor do meio dos municípios | sem tela
`area_km2` | Área do município | IBGE | demografia/populacao
`atendimento_creche_matriculas_percentual` | Matrículas na creche sobre a população da faixa | EduTrilha: contas sobre dados carregados | demografia/frequencia
`atendimento_pre_escola_matriculas_percentual` | Matrículas na pré-escola sobre a população da faixa | EduTrilha: contas sobre dados carregados | demografia/frequencia
`autismo_percentual` | População com diagnóstico de autismo | IBGE | demografia/populacao
`bolsa_familia_frequencia_acompanhada_percentual` | Crianças do Bolsa Família com frequência escolar acompanhada | MDS, dados de programas sociais por município | demografia/renda
`bolsa_familia_pessoas_7_a_17` | Pessoas de 7 a 17 anos no Bolsa Família | MDS, dados de programas sociais por município | demografia/renda
`bpc_beneficiarios` | Beneficiários do BPC | EduTrilha: soma dos municípios; MDS, dados de programas sociais por mu | demografia/renda
`bpc_beneficiarios_deficiencia` | Beneficiários do BPC com deficiência | MDS, dados de programas sociais por município | demografia/renda
`bpc_beneficiarios_percentual_populacao` | Bpc beneficiarios em relação à população | EduTrilha: MDS e Censo 2022; EduTrilha: soma dos municípios | demografia/renda
`bpc_valor_mes` | Valor pago de BPC no mês | MDS, dados de programas sociais por município | demografia/renda
`bpc_valor_mes_corrigido_ipca` | Valor pago de BPC no mês (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | demografia/renda
`cadunico_familias` | Famílias no Cadastro Único | EduTrilha: soma dos municípios; MDS, dados de programas sociais por mu | demografia/renda
`cadunico_familias_ate_meio_salario` | Famílias no Cadastro Único (até meio salário) | MDS, dados de programas sociais por município | demografia/renda
`cadunico_familias_pobreza` | Famílias no Cadastro Único (pobreza) | MDS, dados de programas sociais por município | demografia/renda
`cadunico_pessoas` | Pessoas no Cadastro Único | EduTrilha: soma dos municípios; MDS, dados de programas sociais por mu | demografia/renda
`cadunico_pessoas_percentual_populacao` | Cadunico pessoas em relação à população | EduTrilha: MDS e Censo 2022; EduTrilha: soma dos municípios | demografia/renda
`densidade` | Densidade demográfica | IBGE | demografia/populacao
`deslocamento_trabalho_ate_cinco_minutos` | Ida ao trabalho: até cinco minutos | IBGE | demografia/domicilios
`deslocamento_trabalho_de_seis_minutos_ate_quinze_minutos` | Ida ao trabalho: de seis minutos até quinze minutos | IBGE | demografia/domicilios
`deslocamento_trabalho_mais_de_duas_horas_ate_quatro_horas` | Ida ao trabalho: mais de duas horas até quatro horas | IBGE | demografia/domicilios
`deslocamento_trabalho_mais_de_meia_hora_ate_uma_hora` | Ida ao trabalho: mais de meia hora até uma hora | IBGE | demografia/domicilios
`deslocamento_trabalho_mais_de_quatro_horas` | Ida ao trabalho: mais de quatro horas | IBGE | demografia/domicilios
`deslocamento_trabalho_mais_de_quinze_minutos_ate_meia_hora` | Ida ao trabalho: mais de quinze minutos até meia hora | IBGE | demografia/domicilios
`deslocamento_trabalho_mais_de_uma_hora_ate_duas_horas` | Ida ao trabalho: mais de uma hora até duas horas | IBGE | demografia/domicilios
`despesa_assistencia_empenhada` | Despesa em assistência (empenhada) | Tesouro Nacional, Siconfi | sem tela
`despesa_assistencia_empenhada_corrigido_ipca` | Despesa em assistência (empenhada) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | sem tela
`despesa_assistencia_liquidada` | Despesa em assistência (liquidada) | Tesouro Nacional, Siconfi | financiamento/despesa
`despesa_assistencia_liquidada_corrigido_ipca` | Despesa em assistência (liquidada) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa
`despesa_educacao_custeio` | Despesa com educação: custeio (o dia a dia) | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_tipo
`despesa_educacao_custeio_corrigido_ipca` | Despesa com educação: custeio (o dia a dia) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_tipo
`despesa_educacao_divida` | Despesa com educação: juros e amortização de dívida | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_tipo
`despesa_educacao_divida_corrigido_ipca` | Despesa com educação: juros e amortização de dívida (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_tipo
`despesa_educacao_empenhada` | Despesa em educação (empenhada) | Tesouro Nacional, Siconfi | sem tela
`despesa_educacao_empenhada_corrigido_ipca` | Despesa em educação (empenhada) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | sem tela
`despesa_educacao_entidades` | Despesa com educação: repasses a entidades sem fins lucrativos | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_tipo
`despesa_educacao_entidades_corrigido_ipca` | Despesa com educação: repasses a entidades sem fins lucrativos (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_tipo
`despesa_educacao_equipamentos` | Despesa com educação: equipamentos e material permanente | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_tipo
`despesa_educacao_equipamentos_corrigido_ipca` | Despesa com educação: equipamentos e material permanente (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_tipo
`despesa_educacao_fonte_convenios_uniao` | Despesa com educação: paga com convênios com a União | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_fonte
`despesa_educacao_fonte_convenios_uniao_corrigido_ipca` | Despesa com educação: paga com convênios com a União (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_fonte
`despesa_educacao_fonte_estado` | Despesa com educação: paga com dinheiro do Estado (convênios e programas) | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_fonte
`despesa_educacao_fonte_estado_corrigido_ipca` | Despesa com educação: paga com dinheiro do Estado (convênios e programas) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_fonte
`despesa_educacao_fonte_fnde_programas` | Despesa com educação: paga com programas do FNDE (PDDE, merenda, transporte e outros) | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_fonte
`despesa_educacao_fonte_fnde_programas_corrigido_ipca` | Despesa com educação: paga com programas do FNDE (PDDE, merenda, transporte e outros) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_fonte
`despesa_educacao_fonte_fundeb` | Despesa com educação: paga com o Fundeb | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_fonte
`despesa_educacao_fonte_fundeb_corrigido_ipca` | Despesa com educação: paga com o Fundeb (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_fonte
`despesa_educacao_fonte_outras` | Despesa com educação: paga com outras fontes | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_fonte
`despesa_educacao_fonte_outras_corrigido_ipca` | Despesa com educação: paga com outras fontes (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_fonte
`despesa_educacao_fonte_precatorios` | Despesa com educação: paga com precatórios do Fundef e do Fundeb | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_fonte
`despesa_educacao_fonte_precatorios_corrigido_ipca` | Despesa com educação: paga com precatórios do Fundef e do Fundeb (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_fonte
`despesa_educacao_fonte_propria` | Despesa com educação: paga com recursos livres da prefeitura | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_fonte
`despesa_educacao_fonte_propria_corrigido_ipca` | Despesa com educação: paga com recursos livres da prefeitura (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_fonte
`despesa_educacao_fonte_propria_percentual` | Parte da despesa com educação paga com recursos livres da prefeitura | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_fonte
`despesa_educacao_fonte_salario_educacao` | Despesa com educação: paga com o salário-educação | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_fonte
`despesa_educacao_fonte_salario_educacao_corrigido_ipca` | Despesa com educação: paga com o salário-educação (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_fonte
`despesa_educacao_investimento` | Despesa com educação: obras, equipamentos e inversões | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_tipo
`despesa_educacao_investimento_corrigido_ipca` | Despesa com educação: obras, equipamentos e inversões (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_tipo
`despesa_educacao_liquidada` | Despesa em educação (liquidada) | Tesouro Nacional, Siconfi | financiamento/despesa
`despesa_educacao_liquidada_corrigido_ipca` | Despesa em educação (liquidada) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa
`despesa_educacao_material` | Despesa com educação: material de consumo | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_tipo
`despesa_educacao_material_corrigido_ipca` | Despesa com educação: material de consumo (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_tipo
`despesa_educacao_obras` | Despesa com educação: obras e instalações | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_tipo
`despesa_educacao_obras_corrigido_ipca` | Despesa com educação: obras e instalações (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_tipo
`despesa_educacao_percentual_pib` | Despesa liquidada em educação sobre o PIB do município | EduTrilha: contas sobre dados carregados | financiamento/pib
`despesa_educacao_pessoal` | Despesa com educação: pessoal e encargos | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_tipo
`despesa_educacao_pessoal_corrigido_ipca` | Despesa com educação: pessoal e encargos (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_tipo
`despesa_educacao_pessoal_percentual` | Parte da despesa com educação que vai para pessoal | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_tipo
`despesa_educacao_servicos_empresas` | Despesa com educação: serviços contratados de empresas | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_tipo
`despesa_educacao_servicos_empresas_corrigido_ipca` | Despesa com educação: serviços contratados de empresas (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_tipo
`despesa_educacao_temporarios` | Despesa com educação: contratos por tempo determinado | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_tipo
`despesa_educacao_temporarios_corrigido_ipca` | Despesa com educação: contratos por tempo determinado (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_tipo
`despesa_educacao_terceirizados` | Despesa com educação: mão de obra terceirizada | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis) | financiamento/despesa_tipo
`despesa_educacao_terceirizados_corrigido_ipca` | Despesa com educação: mão de obra terceirizada (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/despesa_tipo
`despesa_saude_empenhada` | Despesa em saúde (empenhada) | Tesouro Nacional, Siconfi | sem tela
`despesa_saude_empenhada_corrigido_ipca` | Despesa em saúde (empenhada) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | sem tela
`despesa_saude_liquidada` | Despesa em saúde (liquidada) | Tesouro Nacional, Siconfi | sem tela
`despesa_saude_liquidada_corrigido_ipca` | Despesa em saúde (liquidada) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | sem tela
`distorcao_idade_serie_anos_finais_estadual_percentual` | Distorção idade-série (anos finais, rede estadual) | Inep, Indicadores Educacionais (distorção idade-série) | resultados/distorcao
`distorcao_idade_serie_anos_finais_municipal_percentual` | Distorção idade-série (anos finais, rede municipal) | Inep, Indicadores Educacionais (distorção idade-série) | resultados/distorcao
`distorcao_idade_serie_anos_finais_total_percentual` | Distorção idade-série (anos finais, rede total) | Inep, Indicadores Educacionais (distorção idade-série) | resultados/distorcao
`distorcao_idade_serie_anos_iniciais_estadual_percentual` | Distorção idade-série (anos iniciais, rede estadual) | Inep, Indicadores Educacionais (distorção idade-série) | resultados/distorcao
`distorcao_idade_serie_anos_iniciais_municipal_percentual` | Distorção idade-série (anos iniciais, rede municipal) | Inep, Indicadores Educacionais (distorção idade-série) | resultados/distorcao
`distorcao_idade_serie_anos_iniciais_total_percentual` | Distorção idade-série (anos iniciais, rede total) | Inep, Indicadores Educacionais (distorção idade-série) | resultados/distorcao
`distorcao_idade_serie_fundamental_estadual_percentual` | Distorção idade-série (fundamental, rede estadual) | Inep, Indicadores Educacionais (distorção idade-série) | resultados/distorcao
`distorcao_idade_serie_fundamental_municipal_percentual` | Distorção idade-série (fundamental, rede municipal) | Inep, Indicadores Educacionais (distorção idade-série) | resultados/distorcao
`distorcao_idade_serie_fundamental_total_percentual` | Distorção idade-série (fundamental, rede total) | Inep, Indicadores Educacionais (distorção idade-série) | resultados/distorcao
`distorcao_idade_serie_medio_estadual_percentual` | Distorção idade-série (médio, rede estadual) | Inep, Indicadores Educacionais (distorção idade-série) | resultados/distorcao
`distorcao_idade_serie_medio_municipal_percentual` | Distorção idade-série (médio, rede municipal) | Inep, Indicadores Educacionais (distorção idade-série) | resultados/distorcao
`distorcao_idade_serie_medio_total_percentual` | Distorção idade-série (médio, rede total) | Inep, Indicadores Educacionais (distorção idade-série) | resultados/distorcao
`docentes_anos_finais_estadual` | Docentes: anos finais (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_anos_finais_federal` | Docentes: anos finais (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_anos_finais_municipal` | Docentes: anos finais (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_anos_finais_privada` | Docentes: anos finais (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_anos_finais_rural` | Docentes: anos finais (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_anos_finais_total` | Docentes: anos finais (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_anos_iniciais_estadual` | Docentes: anos iniciais (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_anos_iniciais_federal` | Docentes: anos iniciais (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_anos_iniciais_municipal` | Docentes: anos iniciais (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_anos_iniciais_privada` | Docentes: anos iniciais (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_anos_iniciais_rural` | Docentes: anos iniciais (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_anos_iniciais_total` | Docentes: anos iniciais (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_basica_estadual` | Docentes: básica (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_basica_federal` | Docentes: básica (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_basica_municipal` | Docentes: básica (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_basica_privada` | Docentes: básica (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_basica_rural` | Docentes: básica (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_basica_total` | Docentes: básica (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_creche_estadual` | Docentes: creche (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_creche_federal` | Docentes: creche (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_creche_municipal` | Docentes: creche (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_creche_privada` | Docentes: creche (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_creche_rural` | Docentes: creche (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_creche_total` | Docentes: creche (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_eja_estadual` | Docentes: EJA (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_eja_federal` | Docentes: EJA (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_eja_municipal` | Docentes: EJA (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_eja_privada` | Docentes: EJA (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_eja_rural` | Docentes: EJA (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_eja_total` | Docentes: EJA (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_medio_estadual` | Docentes: médio (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_medio_federal` | Docentes: médio (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_medio_municipal` | Docentes: médio (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_medio_privada` | Docentes: médio (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_medio_rural` | Docentes: médio (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_medio_total` | Docentes: médio (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_pre_escola_estadual` | Docentes: pré-escola (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_pre_escola_federal` | Docentes: pré-escola (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_pre_escola_municipal` | Docentes: pré-escola (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_pre_escola_privada` | Docentes: pré-escola (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_pre_escola_rural` | Docentes: pré-escola (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`docentes_pre_escola_total` | Docentes: pré-escola (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/docentes
`domicilios_agua_canalizada_ate_dentro_da_casa_apartamento_ou_habitacao` | Domicílios: água canalizada até dentro da casa apartamento ou habitação | IBGE | demografia/domicilios
`domicilios_agua_canalizada_mas_apenas_no_terreno` | Domicílios: água canalizada mas apenas no terreno | IBGE | demografia/domicilios
`domicilios_agua_sem_agua_canalizada` | Domicílios: água sem água canalizada | IBGE | demografia/domicilios
`domicilios_com_internet` | Domicílios: com internet | IBGE | demografia/domicilios
`domicilios_com_maquina_de_lavar` | Domicílios: com máquina de lavar | IBGE | demografia/domicilios
`domicilios_conjuge_domicilio_com_responsavel_e_conjuge_de_mesmo_sexo` | Domicílios: cônjuge domicílio com responsável e cônjuge de mesmo sexo | IBGE | demografia/domicilios
`domicilios_conjuge_domicilio_com_responsavel_e_conjuge_de_sexo_diferente` | Domicílios: cônjuge domicílio com responsável e cônjuge de sexo diferente | IBGE | demografia/domicilios
`domicilios_conjuge_domicilio_sem_conjuge` | Domicílios: cônjuge domicílio sem cônjuge | IBGE | demografia/domicilios
`domicilios_esgoto_fossa_rudimentar_ou_buraco` | Domicílios: esgoto fossa rudimentar ou buraco | IBGE | demografia/domicilios
`domicilios_esgoto_rede_geral_rede_pluvial_ou_fossa_ligada_a_rede` | Domicílios: esgoto rede geral rede pluvial ou fossa ligada a rede | IBGE | demografia/domicilios
`domicilios_esgoto_rio_lago_corrego_ou_mar` | Domicílios: esgoto rio lago córrego ou mar | IBGE | demografia/domicilios
`domicilios_esgoto_vala` | Domicílios: esgoto vala | IBGE | demografia/domicilios
`domicilios_lixo_coletado` | Domicílios: lixo coletado | IBGE | demografia/domicilios
`domicilios_sem_banheiro` | Domicílios: sem banheiro | IBGE | demografia/domicilios
`escolarizacao_taxa_15_a_17_anos_pessoa_com_deficiencia` | Taxa de escolarização (15 a 17 anos pessoa com deficiência) | IBGE | demografia/frequencia
`escolarizacao_taxa_15_a_17_anos_pessoa_sem_deficiencia` | Taxa de escolarização (15 a 17 anos pessoa sem deficiência) | IBGE | demografia/frequencia
`escolarizacao_taxa_6_a_14_anos_pessoa_com_deficiencia` | Taxa de escolarização (6 a 14 anos pessoa com deficiência) | IBGE | demografia/frequencia
`escolarizacao_taxa_6_a_14_anos_pessoa_sem_deficiencia` | Taxa de escolarização (6 a 14 anos pessoa sem deficiência) | IBGE | demografia/frequencia
`estabelecimentos_basica_estadual` | Estabelecimentos: básica (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_basica_federal` | Estabelecimentos: básica (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_basica_municipal` | Estabelecimentos: básica (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_basica_privada` | Estabelecimentos: básica (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_basica_rural` | Estabelecimentos: básica (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_basica_total` | Estabelecimentos: básica (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_creche_estadual` | Estabelecimentos: creche (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_creche_federal` | Estabelecimentos: creche (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_creche_municipal` | Estabelecimentos: creche (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_creche_privada` | Estabelecimentos: creche (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_creche_rural` | Estabelecimentos: creche (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_creche_total` | Estabelecimentos: creche (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_pre_escola_estadual` | Estabelecimentos: pré-escola (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_pre_escola_federal` | Estabelecimentos: pré-escola (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_pre_escola_municipal` | Estabelecimentos: pré-escola (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_pre_escola_privada` | Estabelecimentos: pré-escola (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_pre_escola_rural` | Estabelecimentos: pré-escola (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_pre_escola_total` | Estabelecimentos: pré-escola (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/escolas
`estabelecimentos_tempo_integral_ate_5_estadual` | Escolas da educação básica por faixa de matrículas em tempo integral (até 5, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_ate_5_federal` | Escolas da educação básica por faixa de matrículas em tempo integral (até 5, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_ate_5_municipal` | Escolas da educação básica por faixa de matrículas em tempo integral (até 5, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_ate_5_privada` | Escolas da educação básica por faixa de matrículas em tempo integral (até 5, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_ate_5_total` | Escolas da educação básica por faixa de matrículas em tempo integral (até 5, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_20_ate_50_estadual` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 20 até 50, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_20_ate_50_federal` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 20 até 50, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_20_ate_50_municipal` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 20 até 50, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_20_ate_50_privada` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 20 até 50, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_20_ate_50_total` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 20 até 50, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_5_ate_20_estadual` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 5 até 20, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_5_ate_20_federal` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 5 até 20, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_5_ate_20_municipal` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 5 até 20, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_5_ate_20_privada` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 5 até 20, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_5_ate_20_total` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 5 até 20, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_50_ate_70_estadual` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 50 até 70, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_50_ate_70_federal` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 50 até 70, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_50_ate_70_municipal` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 50 até 70, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_50_ate_70_privada` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 50 até 70, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_50_ate_70_total` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 50 até 70, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_70_estadual` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 70, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_70_federal` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 70, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_70_municipal` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 70, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_70_privada` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 70, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_mais_70_total` | Escolas da educação básica por faixa de matrículas em tempo integral (mais 70, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_nenhuma_estadual` | Escolas da educação básica por faixa de matrículas em tempo integral (nenhuma, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_nenhuma_federal` | Escolas da educação básica por faixa de matrículas em tempo integral (nenhuma, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_nenhuma_municipal` | Escolas da educação básica por faixa de matrículas em tempo integral (nenhuma, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_nenhuma_privada` | Escolas da educação básica por faixa de matrículas em tempo integral (nenhuma, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`estabelecimentos_tempo_integral_nenhuma_total` | Escolas da educação básica por faixa de matrículas em tempo integral (nenhuma, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`favelas` | Favelas e comunidades urbanas | IBGE | demografia/populacao
`fnde_liberado_alfabetizacao` | Liberado pelo FNDE à prefeitura: alfabetização de jovens e adultos | FNDE, liberações por programa | financiamento/fnde
`fnde_liberado_alfabetizacao_corrigido_ipca` | Liberado pelo FNDE à prefeitura: alfabetização de jovens e adultos (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/fnde
`fnde_liberado_educacao_infantil` | Liberado pelo FNDE à prefeitura: manutenção da educação infantil | FNDE, liberações por programa | financiamento/fnde
`fnde_liberado_educacao_infantil_corrigido_ipca` | Liberado pelo FNDE à prefeitura: manutenção da educação infantil (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/fnde
`fnde_liberado_obras` | Liberado pelo FNDE à prefeitura: obras (PAR, creches do Proinfância, quadras) | FNDE, liberações por programa | financiamento/fnde
`fnde_liberado_obras_corrigido_ipca` | Liberado pelo FNDE à prefeitura: obras (PAR, creches do Proinfância, quadras) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/fnde
`fnde_liberado_tempo_integral` | Liberado pelo FNDE à prefeitura: tempo integral | FNDE, liberações por programa | financiamento/fnde
`fnde_liberado_tempo_integral_corrigido_ipca` | Liberado pelo FNDE à prefeitura: tempo integral (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/fnde
`fnde_merenda` | Merenda escolar (PNAE) recebida | Portal da Transparência, repasses do FNDE | financiamento/fnde
`fnde_merenda_corrigido_ipca` | Merenda escolar (PNAE) recebida (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/fnde
`fnde_por_aluno` | Repasses do FNDE por aluno ao ano | EduTrilha: repasses do FNDE e Censo Escolar | financiamento/fnde
`fnde_por_aluno_corrigido_ipca` | Repasses do FNDE por aluno ao ano (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/fnde
`fnde_por_aluno_meio_municipios` | Repasses do FNDE por aluno ao ano: valor do meio dos municípios | EduTrilha: valor do meio dos municípios | sem tela
`fnde_por_aluno_meio_municipios_corrigido_ipca` | Repasses do FNDE por aluno ao ano: valor do meio dos municípios (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | sem tela
`fnde_salario_educacao` | Salário-educação recebido | Portal da Transparência, repasses do FNDE | financiamento/fnde
`fnde_salario_educacao_corrigido_ipca` | Salário-educação recebido (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/fnde
`fnde_transporte` | Transporte escolar (PNATE) recebido | Portal da Transparência, repasses do FNDE | financiamento/fnde
`fnde_transporte_corrigido_ipca` | Transporte escolar (PNATE) recebido (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/fnde
`formacao_adequada_anos_finais_estadual_percentual` | Docências com formação adequada à disciplina (anos finais, rede estadual) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_anos_finais_municipal_percentual` | Docências com formação adequada à disciplina (anos finais, rede municipal) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_anos_finais_total_percentual` | Docências com formação adequada à disciplina (anos finais, rede total) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_anos_iniciais_estadual_percentual` | Docências com formação adequada à disciplina (anos iniciais, rede estadual) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_anos_iniciais_municipal_percentual` | Docências com formação adequada à disciplina (anos iniciais, rede municipal) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_anos_iniciais_total_percentual` | Docências com formação adequada à disciplina (anos iniciais, rede total) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_educacao_infantil_estadual_percentual` | Docências com formação adequada à disciplina (educação infantil, rede estadual) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_educacao_infantil_municipal_percentual` | Docências com formação adequada à disciplina (educação infantil, rede municipal) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_educacao_infantil_total_percentual` | Docências com formação adequada à disciplina (educação infantil, rede total) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_eja_fundamental_estadual_percentual` | Docências com formação adequada à disciplina (EJA fundamental, rede estadual) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_eja_fundamental_municipal_percentual` | Docências com formação adequada à disciplina (EJA fundamental, rede municipal) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_eja_fundamental_total_percentual` | Docências com formação adequada à disciplina (EJA fundamental, rede total) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_eja_medio_estadual_percentual` | Docências com formação adequada à disciplina (EJA médio, rede estadual) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_eja_medio_municipal_percentual` | Docências com formação adequada à disciplina (EJA médio, rede municipal) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_eja_medio_total_percentual` | Docências com formação adequada à disciplina (EJA médio, rede total) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_fundamental_estadual_percentual` | Docências com formação adequada à disciplina (fundamental, rede estadual) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_fundamental_municipal_percentual` | Docências com formação adequada à disciplina (fundamental, rede municipal) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_fundamental_total_percentual` | Docências com formação adequada à disciplina (fundamental, rede total) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_medio_estadual_percentual` | Docências com formação adequada à disciplina (médio, rede estadual) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_medio_municipal_percentual` | Docências com formação adequada à disciplina (médio, rede municipal) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_adequada_medio_total_percentual` | Docências com formação adequada à disciplina (médio, rede total) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_anos_finais_estadual_percentual` | Docências sem formação superior (anos finais, rede estadual) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_anos_finais_municipal_percentual` | Docências sem formação superior (anos finais, rede municipal) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_anos_finais_total_percentual` | Docências sem formação superior (anos finais, rede total) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_anos_iniciais_estadual_percentual` | Docências sem formação superior (anos iniciais, rede estadual) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_anos_iniciais_municipal_percentual` | Docências sem formação superior (anos iniciais, rede municipal) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_anos_iniciais_total_percentual` | Docências sem formação superior (anos iniciais, rede total) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_educacao_infantil_estadual_percentual` | Docências sem formação superior (educação infantil, rede estadual) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_educacao_infantil_municipal_percentual` | Docências sem formação superior (educação infantil, rede municipal) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_educacao_infantil_total_percentual` | Docências sem formação superior (educação infantil, rede total) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_eja_fundamental_estadual_percentual` | Docências sem formação superior (EJA fundamental, rede estadual) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_eja_fundamental_municipal_percentual` | Docências sem formação superior (EJA fundamental, rede municipal) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_eja_fundamental_total_percentual` | Docências sem formação superior (EJA fundamental, rede total) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_eja_medio_estadual_percentual` | Docências sem formação superior (EJA médio, rede estadual) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_eja_medio_municipal_percentual` | Docências sem formação superior (EJA médio, rede municipal) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_eja_medio_total_percentual` | Docências sem formação superior (EJA médio, rede total) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_fundamental_estadual_percentual` | Docências sem formação superior (fundamental, rede estadual) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_fundamental_municipal_percentual` | Docências sem formação superior (fundamental, rede municipal) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_fundamental_total_percentual` | Docências sem formação superior (fundamental, rede total) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_medio_estadual_percentual` | Docências sem formação superior (médio, rede estadual) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_medio_municipal_percentual` | Docências sem formação superior (médio, rede municipal) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`formacao_sem_superior_medio_total_percentual` | Docências sem formação superior (médio, rede total) | Inep, Indicadores Educacionais (adequação da formação docente) | rede/formacao
`frequencia_escolar_0_a_3_anos` | Frequência à escola, 0 a 3 anos | IBGE | demografia/frequencia
`frequencia_escolar_15_a_17_anos` | Frequência à escola, 15 a 17 anos | IBGE | demografia/frequencia
`frequencia_escolar_15_a_17_anos_branca` | Frequência à escola, 15 a 17 anos branca | IBGE | demografia/frequencia
`frequencia_escolar_15_a_17_anos_parda` | Frequência à escola, 15 a 17 anos parda | IBGE | demografia/frequencia
`frequencia_escolar_15_a_17_anos_preta` | Frequência à escola, 15 a 17 anos preta | IBGE | demografia/frequencia
`frequencia_escolar_4_a_5_anos` | Frequência à escola, 4 a 5 anos | IBGE | demografia/frequencia
`frequencia_escolar_6_a_14_anos` | Frequência à escola, 6 a 14 anos | IBGE | demografia/frequencia
`frequencia_escolar_6_a_14_anos_branca` | Frequência à escola, 6 a 14 anos branca | IBGE | demografia/frequencia
`frequencia_escolar_6_a_14_anos_parda` | Frequência à escola, 6 a 14 anos parda | IBGE | demografia/frequencia
`frequencia_escolar_6_a_14_anos_preta` | Frequência à escola, 6 a 14 anos preta | IBGE | demografia/frequencia
`frequenta_ensino_medio_15_a_17_percentual` | Pessoas de 15 a 17 anos no ensino médio regular | EduTrilha: contas sobre dados carregados | demografia/frequencia
`frequentavam_nivel_educacao_de_jovens_e_adultos_do_ensino_fundamental_15_a_17_anos` | Pessoas que frequentavam escola, por nível (educação de jovens e adultos do ensino fundamental 15 a 17 anos) | IBGE | demografia/frequencia
`frequentavam_nivel_educacao_de_jovens_e_adultos_do_ensino_fundamental_6_a_14_anos` | Pessoas que frequentavam escola, por nível (educação de jovens e adultos do ensino fundamental 6 a 14 anos) | IBGE | demografia/frequencia
`frequentavam_nivel_educacao_de_jovens_e_adultos_do_ensino_medio_15_a_17_anos` | Pessoas que frequentavam escola, por nível (educação de jovens e adultos do ensino médio 15 a 17 anos) | IBGE | demografia/frequencia
`frequentavam_nivel_educacao_de_jovens_e_adultos_do_ensino_medio_6_a_14_anos` | Pessoas que frequentavam escola, por nível (educação de jovens e adultos do ensino médio 6 a 14 anos) | IBGE | demografia/frequencia
`frequentavam_nivel_regular_de_ensino_fundamental_15_a_17_anos` | Pessoas que frequentavam escola, por nível (regular de ensino fundamental 15 a 17 anos) | IBGE | demografia/frequencia
`frequentavam_nivel_regular_de_ensino_fundamental_6_a_14_anos` | Pessoas que frequentavam escola, por nível (regular de ensino fundamental 6 a 14 anos) | IBGE | demografia/frequencia
`frequentavam_nivel_regular_do_ensino_medio_15_a_17_anos` | Pessoas que frequentavam escola, por nível (regular do ensino médio 15 a 17 anos) | IBGE | demografia/frequencia
`frequentavam_nivel_regular_do_ensino_medio_6_a_14_anos` | Pessoas que frequentavam escola, por nível (regular do ensino médio 6 a 14 anos) | IBGE | demografia/frequencia
`fundeb_complementacao` | Fundeb: complementação da União | Tesouro Nacional, Siconfi (receitas) | financiamento/fundeb
`fundeb_complementacao_corrigido_ipca` | Fundeb: complementação da União (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/fundeb
`fundeb_cota` | Fundeb: cota do município | Tesouro Nacional, Siconfi (receitas) | financiamento/fundeb
`fundeb_cota_corrigido_ipca` | Fundeb: cota do município (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/fundeb
`fundeb_percentual_do_gasto` | Fundeb sobre o gasto declarado com educação | EduTrilha: Siconfi e SIOPE | financiamento/fundeb
`fundeb_percentual_do_gasto_meio_municipios` | Fundeb sobre o gasto declarado com educação: valor do meio dos municípios | EduTrilha: valor do meio dos municípios | sem tela
`fundeb_recebido_siconfi` | Fundeb recebido (declarado ao Siconfi) | Tesouro Nacional, Siconfi (receita, DCA anexo I-C) | financiamento/receita
`fundeb_recebido_siconfi_corrigido_ipca` | Fundeb recebido (declarado ao Siconfi) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita
`fundeb_remuneracao_percentual` | Fundeb em salários da educação (mínimo 70%) | FNDE, SIOPE | financiamento/limites
`fundeb_remuneracao_percentual_meio_municipios` | Fundeb em salários da educação (mínimo 70%): valor do meio dos municípios | EduTrilha: valor do meio dos municípios | sem tela
`fundeb_sobra_percentual` | Fundeb que sobrou no ano (máximo 10%) | FNDE, SIOPE | financiamento/limites
`fundeb_sobra_percentual_meio_municipios` | Fundeb que sobrou no ano (máximo 10%): valor do meio dos municípios | EduTrilha: valor do meio dos municípios | sem tela
`fundef_precatorio` | Precatório do antigo Fundef | Tesouro Nacional, Siconfi (receitas) | financiamento/fundeb
`fundef_precatorio_corrigido_ipca` | Precatório do antigo Fundef (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/fundeb
`gasto_aluno_municipios_empenhado` | Gasto em educação por aluno dos municípios somados (empenhado) | EduTrilha: contas sobre dados carregados | sem tela
`gasto_aluno_municipios_empenhado_corrigido_ipca` | Gasto em educação por aluno dos municípios somados (empenhado) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | sem tela
`gasto_aluno_municipios_liquidado` | Gasto em educação por aluno dos municípios somados (liquidado) | EduTrilha: contas sobre dados carregados | financiamento/gasto_aluno
`gasto_aluno_municipios_liquidado_corrigido_ipca` | Gasto em educação por aluno dos municípios somados (liquidado) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/gasto_aluno
`gasto_aluno_municipios_quantidade` | Municípios incluídos no gasto por aluno somado | EduTrilha: contas sobre dados carregados | sem tela
`gasto_aluno_siope_basica` | Investimento por aluno publicado pelo SIOPE (básica) | FNDE, SIOPE | sem tela
`gasto_aluno_siope_basica_corrigido_ipca` | Investimento por aluno publicado pelo SIOPE (básica) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | sem tela
`gasto_aluno_siope_fundamental` | Investimento por aluno publicado pelo SIOPE (fundamental) | FNDE, SIOPE | sem tela
`gasto_aluno_siope_fundamental_corrigido_ipca` | Investimento por aluno publicado pelo SIOPE (fundamental) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | sem tela
`gasto_aluno_tesouro_empenhado` | Gasto em educação por aluno (empenhado) | EduTrilha: Siconfi e Censo Escolar | sem tela
`gasto_aluno_tesouro_empenhado_corrigido_ipca` | Gasto em educação por aluno (empenhado) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | sem tela
`gasto_aluno_tesouro_liquidado` | Gasto em educação por aluno (liquidado) | EduTrilha: Siconfi e Censo Escolar | financiamento/gasto_aluno
`gasto_aluno_tesouro_liquidado_corrigido_ipca` | Gasto em educação por aluno (liquidado) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/gasto_aluno
`gasto_aluno_tesouro_valor_estranho` | Gasto por aluno fora do esperado | EduTrilha: Siconfi e Censo Escolar | sem tela
`gasto_professor_por_aluno_siope` | Despesa com professores por aluno | FNDE, SIOPE | sem tela
`gasto_professor_por_aluno_siope_corrigido_ipca` | Despesa com professores por aluno (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | sem tela
`icms_educacional_estimado` | ICMS ganho pela nota da educação (estimativa) | Sefaz-AL, Índices de Participação dos Municípios no ICMS (Anexo II) | financiamento/resultado
`icms_educacional_estimado_corrigido_ipca` | ICMS ganho pela nota da educação (estimativa) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/resultado
`icms_educacional_parte_percentual` | Parte do ICMS da prefeitura ganha pela nota da educação | Sefaz-AL, Índices de Participação dos Municípios no ICMS (Anexo II) | financiamento/resultado
`icms_indice_final_percentual` | Índice de participação no ICMS (todos os critérios) | Sefaz-AL, Índices de Participação dos Municípios no ICMS (Anexo II) | financiamento/resultado
`icms_indice_preliminar` | Índice do ICMS ainda preliminar | Sefaz-AL, Índices de Participação dos Municípios no ICMS (Anexo II) | financiamento/resultado
`icms_iqeal` | IQEAL: nota de qualidade educacional usada no ICMS | Sefaz-AL, Índices de Participação dos Municípios no ICMS (Anexo II) | financiamento/resultado
`icms_iqeal_parcela_percentual` | Fatia de todo o ICMS das prefeituras de Alagoas que o município ganha pela nota da educação | Sefaz-AL, Índices de Participação dos Municípios no ICMS (Anexo II) | financiamento/resultado
`icms_valor_de_um_centesimo_de_iqeal` | Quanto vale subir 0,01 na nota do IQEAL, por ano | Sefaz-AL, Índices de Participação dos Municípios no ICMS (Anexo II) | financiamento/resultado
`icms_valor_de_um_centesimo_de_iqeal_corrigido_ipca` | Quanto vale subir 0,01 na nota do IQEAL, por ano (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/resultado
`instrucao_25_mais_fundamental_completo_e_medio_incompleto_percentual` | Adultos de 25 anos ou mais: fundamental completo e médio incompleto | IBGE | demografia/escolaridade
`instrucao_25_mais_medio_completo_e_superior_incompleto_percentual` | Adultos de 25 anos ou mais: médio completo e superior incompleto | IBGE | demografia/escolaridade
`instrucao_25_mais_sem_instrucao_e_fundamental_incompleto_percentual` | Adultos de 25 anos ou mais: sem instrução e fundamental incompleto | IBGE | demografia/escolaridade
`instrucao_25_mais_superior_completo_percentual` | Adultos de 25 anos ou mais: superior completo | IBGE | demografia/escolaridade
`matriculas_anos_finais_estadual` | Matrículas em anos finais (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_anos_finais_federal` | Matrículas em anos finais (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_anos_finais_municipal` | Matrículas em anos finais (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_anos_finais_privada` | Matrículas em anos finais (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_anos_finais_rural` | Matrículas em anos finais (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_anos_finais_total` | Matrículas em anos finais (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_anos_iniciais_estadual` | Matrículas em anos iniciais (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_anos_iniciais_federal` | Matrículas em anos iniciais (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_anos_iniciais_municipal` | Matrículas em anos iniciais (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_anos_iniciais_privada` | Matrículas em anos iniciais (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_anos_iniciais_rural` | Matrículas em anos iniciais (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_anos_iniciais_total` | Matrículas em anos iniciais (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_basica_estadual` | Matrículas em básica (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_basica_federal` | Matrículas em básica (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_basica_municipal` | Matrículas em básica (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_basica_privada` | Matrículas em básica (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_basica_rural` | Matrículas em básica (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_basica_total` | Matrículas em básica (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_creche_ate_3_anos` | Matrículas na creche de crianças de até 3 anos (todas as redes) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_creche_estadual` | Matrículas em creche (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_creche_federal` | Matrículas em creche (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_creche_municipal` | Matrículas em creche (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_creche_privada` | Matrículas em creche (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_creche_rural` | Matrículas em creche (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_creche_total` | Matrículas em creche (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_eja_estadual` | Matrículas em EJA (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_eja_federal` | Matrículas em EJA (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_eja_municipal` | Matrículas em EJA (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_eja_privada` | Matrículas em EJA (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_eja_rural` | Matrículas em EJA (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_eja_total` | Matrículas em EJA (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_especial_classes_comuns_estadual` | Matrículas em educação especial classes comuns (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_especial_classes_comuns_federal` | Matrículas em educação especial classes comuns (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_especial_classes_comuns_municipal` | Matrículas em educação especial classes comuns (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_especial_classes_comuns_privada` | Matrículas em educação especial classes comuns (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_especial_classes_comuns_rural` | Matrículas em educação especial classes comuns (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_especial_classes_comuns_total` | Matrículas em educação especial classes comuns (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_especial_classes_exclusivas_estadual` | Matrículas em educação especial classes exclusivas (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_especial_classes_exclusivas_federal` | Matrículas em educação especial classes exclusivas (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_especial_classes_exclusivas_municipal` | Matrículas em educação especial classes exclusivas (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_especial_classes_exclusivas_privada` | Matrículas em educação especial classes exclusivas (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_especial_classes_exclusivas_rural` | Matrículas em educação especial classes exclusivas (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_especial_classes_exclusivas_total` | Matrículas em educação especial classes exclusivas (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_medio_estadual` | Matrículas em médio (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_medio_federal` | Matrículas em médio (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_medio_municipal` | Matrículas em médio (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_medio_privada` | Matrículas em médio (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_medio_rural` | Matrículas em médio (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_medio_total` | Matrículas em médio (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_pre_escola_4_a_5_anos` | Matrículas na pré-escola de crianças de 4 a 5 anos (todas as redes) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_pre_escola_estadual` | Matrículas em pré-escola (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_pre_escola_federal` | Matrículas em pré-escola (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_pre_escola_municipal` | Matrículas em pré-escola (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_pre_escola_privada` | Matrículas em pré-escola (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_pre_escola_rural` | Matrículas em pré-escola (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_pre_escola_total` | Matrículas em pré-escola (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_profissional_estadual` | Matrículas em profissional (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_profissional_federal` | Matrículas em profissional (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_profissional_municipal` | Matrículas em profissional (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_profissional_privada` | Matrículas em profissional (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_profissional_rural` | Matrículas em profissional (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_profissional_total` | Matrículas em profissional (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/matriculas
`matriculas_tempo_integral_anos_finais_estadual` | Matrículas em tempo integral (anos finais, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_finais_estadual_percentual` | Matrículas em tempo integral sobre o total (anos finais, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_finais_federal` | Matrículas em tempo integral (anos finais, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_finais_federal_percentual` | Matrículas em tempo integral sobre o total (anos finais, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_finais_municipal` | Matrículas em tempo integral (anos finais, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_finais_municipal_percentual` | Matrículas em tempo integral sobre o total (anos finais, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_finais_privada` | Matrículas em tempo integral (anos finais, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_finais_privada_percentual` | Matrículas em tempo integral sobre o total (anos finais, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_finais_total` | Matrículas em tempo integral (anos finais, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_finais_total_percentual` | Matrículas em tempo integral sobre o total (anos finais, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_iniciais_estadual` | Matrículas em tempo integral (anos iniciais, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_iniciais_estadual_percentual` | Matrículas em tempo integral sobre o total (anos iniciais, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_iniciais_federal` | Matrículas em tempo integral (anos iniciais, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_iniciais_federal_percentual` | Matrículas em tempo integral sobre o total (anos iniciais, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_iniciais_municipal` | Matrículas em tempo integral (anos iniciais, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_iniciais_municipal_percentual` | Matrículas em tempo integral sobre o total (anos iniciais, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_iniciais_privada` | Matrículas em tempo integral (anos iniciais, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_iniciais_privada_percentual` | Matrículas em tempo integral sobre o total (anos iniciais, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_iniciais_total` | Matrículas em tempo integral (anos iniciais, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_anos_iniciais_total_percentual` | Matrículas em tempo integral sobre o total (anos iniciais, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_creche_estadual` | Matrículas em tempo integral (creche, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_creche_estadual_percentual` | Matrículas em tempo integral sobre o total (creche, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_creche_federal` | Matrículas em tempo integral (creche, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_creche_federal_percentual` | Matrículas em tempo integral sobre o total (creche, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_creche_municipal` | Matrículas em tempo integral (creche, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_creche_municipal_percentual` | Matrículas em tempo integral sobre o total (creche, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_creche_privada` | Matrículas em tempo integral (creche, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_creche_privada_percentual` | Matrículas em tempo integral sobre o total (creche, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_creche_total` | Matrículas em tempo integral (creche, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_creche_total_percentual` | Matrículas em tempo integral sobre o total (creche, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_medio_estadual` | Matrículas em tempo integral (médio, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_medio_estadual_percentual` | Matrículas em tempo integral sobre o total (médio, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_medio_federal` | Matrículas em tempo integral (médio, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_medio_federal_percentual` | Matrículas em tempo integral sobre o total (médio, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_medio_municipal` | Matrículas em tempo integral (médio, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_medio_municipal_percentual` | Matrículas em tempo integral sobre o total (médio, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_medio_privada` | Matrículas em tempo integral (médio, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_medio_privada_percentual` | Matrículas em tempo integral sobre o total (médio, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_medio_total` | Matrículas em tempo integral (médio, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_medio_total_percentual` | Matrículas em tempo integral sobre o total (médio, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_pre_escola_estadual` | Matrículas em tempo integral (pré-escola, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_pre_escola_estadual_percentual` | Matrículas em tempo integral sobre o total (pré-escola, rede estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_pre_escola_federal` | Matrículas em tempo integral (pré-escola, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_pre_escola_federal_percentual` | Matrículas em tempo integral sobre o total (pré-escola, rede federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_pre_escola_municipal` | Matrículas em tempo integral (pré-escola, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_pre_escola_municipal_percentual` | Matrículas em tempo integral sobre o total (pré-escola, rede municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_pre_escola_privada` | Matrículas em tempo integral (pré-escola, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_pre_escola_privada_percentual` | Matrículas em tempo integral sobre o total (pré-escola, rede privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_pre_escola_total` | Matrículas em tempo integral (pré-escola, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`matriculas_tempo_integral_pre_escola_total_percentual` | Matrículas em tempo integral sobre o total (pré-escola, rede total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/integral
`mde_acima_do_minimo` | Quanto a prefeitura aplicou acima do mínimo de 25% em ensino | FNDE, SIOPE (mínimo em MDE) | financiamento/limites
`mde_acima_do_minimo_corrigido_ipca` | Quanto a prefeitura aplicou acima do mínimo de 25% em ensino (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/limites
`mde_aplicado` | Quanto a prefeitura aplicou em ensino (MDE) | FNDE, SIOPE (mínimo em MDE) | financiamento/limites
`mde_aplicado_corrigido_ipca` | Quanto a prefeitura aplicou em ensino (MDE) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/limites
`mde_minimo_exigido` | Mínimo que a prefeitura devia aplicar em ensino (25%) | FNDE, SIOPE (mínimo em MDE) | financiamento/limites
`mde_minimo_exigido_corrigido_ipca` | Mínimo que a prefeitura devia aplicar em ensino (25%) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/limites
`moradores_por_domicilio` | Moradores por domicílio | IBGE | demografia/populacao
`nascidos_vivos` | Nascidos vivos no ano, pela residência da mãe | IBGE | demografia/populacao
`pdde_escolas_com_pagamento` | Escolas municipais que receberam PDDE no ano | FNDE, PDDE Info (por escola) | financiamento/pdde
`pdde_escolas_com_suspensao` | Escolas municipais com repasse do PDDE suspenso por prestação de contas | FNDE, PDDE Info (por escola) | financiamento/pdde
`pdde_pago_rede_municipal` | PDDE pago às escolas municipais (soma do PDDE Info) | FNDE, PDDE Info (por escola) | financiamento/pdde
`pdde_pago_rede_municipal_corrigido_ipca` | PDDE pago às escolas municipais (soma do PDDE Info) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/pdde
`pdde_repasse_caixas_escolares` | PDDE pago aos caixas escolares das escolas públicas do município (municipais e estaduais juntas) | Portal da Transparência, repasses do FNDE (PDDE) | financiamento/pdde
`pdde_repasse_caixas_escolares_corrigido_ipca` | PDDE pago aos caixas escolares das escolas públicas do município (municipais e estaduais juntas) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/pdde
`pdde_repasse_prefeitura` | PDDE pago à prefeitura (escolas sem caixa escolar) | Portal da Transparência, repasses do FNDE (PDDE) | financiamento/pdde
`pdde_repasse_prefeitura_corrigido_ipca` | PDDE pago à prefeitura (escolas sem caixa escolar) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/pdde
`pdde_repasse_rede_municipal` | PDDE pago aos caixas escolares das escolas municipais | Portal da Transparência, repasses do FNDE (PDDE) | financiamento/pdde
`pdde_repasse_rede_municipal_corrigido_ipca` | PDDE pago aos caixas escolares das escolas municipais (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/pdde
`pib_mil_reais` | PIB do município | IBGE | financiamento/pib
`pib_mil_reais_corrigido_ipca` | PIB do município (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/pib
`populacao` | População | IBGE | demografia/populacao
`populacao_2_mais_pessoa_com_deficiencia_percentual` | Pessoa com deficiência (2 anos ou mais) | IBGE | demografia/populacao
`populacao_faixa_0_a_3_anos` | População de 0 a 3 anos | EduTrilha: contas sobre dados carregados | demografia/faixas
`populacao_faixa_15_a_17_anos` | População de 15 a 17 anos | EduTrilha: contas sobre dados carregados | demografia/faixas
`populacao_faixa_18_a_24_anos` | População de 18 a 24 anos | EduTrilha: contas sobre dados carregados | demografia/faixas
`populacao_faixa_4_a_5_anos` | População de 4 a 5 anos | EduTrilha: contas sobre dados carregados | demografia/faixas
`populacao_faixa_6_a_14_anos` | População de 6 a 14 anos | EduTrilha: contas sobre dados carregados | demografia/faixas
`populacao_idade_0_a_4_anos` | População de 0 a 4 anos | IBGE | demografia/idade
`populacao_idade_1_ano` | População de 1 ano | IBGE | demografia/idade
`populacao_idade_10_a_14_anos` | População de 10 a 14 anos | IBGE | demografia/idade
`populacao_idade_10_anos` | População de 10 anos | IBGE | demografia/idade
`populacao_idade_11_anos` | População de 11 anos | IBGE | demografia/idade
`populacao_idade_12_anos` | População de 12 anos | IBGE | demografia/idade
`populacao_idade_13_anos` | População de 13 anos | IBGE | demografia/idade
`populacao_idade_14_anos` | População de 14 anos | IBGE | demografia/idade
`populacao_idade_15_a_19_anos` | População de 15 a 19 anos | IBGE | demografia/idade
`populacao_idade_15_anos` | População de 15 anos | IBGE | demografia/idade
`populacao_idade_16_anos` | População de 16 anos | IBGE | demografia/idade
`populacao_idade_17_anos` | População de 17 anos | IBGE | demografia/idade
`populacao_idade_18_anos` | População de 18 anos | IBGE | demografia/idade
`populacao_idade_19_anos` | População de 19 anos | IBGE | demografia/idade
`populacao_idade_2_anos` | População de 2 anos | IBGE | demografia/idade
`populacao_idade_20_anos` | População de 20 anos | IBGE | demografia/idade
`populacao_idade_21_anos` | População de 21 anos | IBGE | demografia/idade
`populacao_idade_22_anos` | População de 22 anos | IBGE | demografia/idade
`populacao_idade_23_anos` | População de 23 anos | IBGE | demografia/idade
`populacao_idade_24_anos` | População de 24 anos | IBGE | demografia/idade
`populacao_idade_3_anos` | População de 3 anos | IBGE | demografia/idade
`populacao_idade_4_anos` | População de 4 anos | IBGE | demografia/idade
`populacao_idade_5_a_9_anos` | População de 5 a 9 anos | IBGE | demografia/idade
`populacao_idade_5_anos` | População de 5 anos | IBGE | demografia/idade
`populacao_idade_6_anos` | População de 6 anos | IBGE | demografia/idade
`populacao_idade_7_anos` | População de 7 anos | IBGE | demografia/idade
`populacao_idade_8_anos` | População de 8 anos | IBGE | demografia/idade
`populacao_idade_9_anos` | População de 9 anos | IBGE | demografia/idade
`populacao_idade_menos_de_1_ano` | População de menos de 1 ano | IBGE | demografia/idade
`populacao_percentual_amarela` | População amarela | IBGE | demografia/populacao
`populacao_percentual_branca` | População branca | IBGE | demografia/populacao
`populacao_percentual_indigena` | População indígena | IBGE | demografia/populacao
`populacao_percentual_parda` | População parda | IBGE | demografia/populacao
`populacao_percentual_preta` | População preta | IBGE | demografia/populacao
`populacao_percentual_rural` | População rural | IBGE | demografia/populacao
`populacao_percentual_urbana` | População urbana | IBGE | demografia/populacao
`rais_apoio_estudante_salario_25h` | Salário médio, 25 horas: apoio ao estudante | RAIS e CAGED (base do NEES) | rede/salarios
`rais_apoio_estudante_salario_25h_corrigido_ipca` | Salário médio, 25 horas: apoio ao estudante (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_apoio_estudante_salario_40h` | Salário médio, 40 horas: apoio ao estudante | RAIS e CAGED (base do NEES) | rede/salarios
`rais_apoio_estudante_salario_40h_corrigido_ipca` | Salário médio, 40 horas: apoio ao estudante (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_apoio_estudante_vinculos` | Vínculos: apoio ao estudante | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_131310_salario_40h` | Salário médio, 40 horas: Diretor de instituição educacional pública | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_131310_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Diretor de instituição educacional pública (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_131310_vinculos` | Vínculos: Diretor de instituição educacional pública | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_131320_salario_40h` | Salário médio, 40 horas: Gerente de serviços educacionais da área pública | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_131320_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Gerente de serviços educacionais da área pública (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_131320_vinculos` | Vínculos: Gerente de serviços educacionais da área pública | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_239405_salario_40h` | Salário médio, 40 horas: Coordenador pedagógico | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_239405_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Coordenador pedagógico (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_239405_vinculos` | Vínculos: Coordenador pedagógico | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_239410_salario_40h` | Salário médio, 40 horas: Orientador educacional | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_239410_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Orientador educacional (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_239410_vinculos` | Vínculos: Orientador educacional | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_239415_salario_40h` | Salário médio, 40 horas: Pedagogo | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_239415_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Pedagogo (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_239415_vinculos` | Vínculos: Pedagogo | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_239425_salario_40h` | Salário médio, 40 horas: Psicopedagogo | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_239425_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Psicopedagogo (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_239425_vinculos` | Vínculos: Psicopedagogo | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_239430_salario_40h` | Salário médio, 40 horas: Supervisor de ensino | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_239430_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Supervisor de ensino (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_239430_vinculos` | Vínculos: Supervisor de ensino | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_251505_salario_40h` | Salário médio, 40 horas: Psicólogo educacional | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_251505_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Psicólogo educacional (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_251505_vinculos` | Vínculos: Psicólogo educacional | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_252320_salario_40h` | Salário médio, 40 horas: Tecnólogo em secretariado escolar | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_252320_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Tecnólogo em secretariado escolar (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_252320_vinculos` | Vínculos: Tecnólogo em secretariado escolar | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_261205_salario_40h` | Salário médio, 40 horas: Bibliotecário | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_261205_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Bibliotecário (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_261205_vinculos` | Vínculos: Bibliotecário | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_261425_salario_40h` | Salário médio, 40 horas: Intérprete de língua de sinais | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_261425_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Intérprete de língua de sinais (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_261425_vinculos` | Vínculos: Intérprete de língua de sinais | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_331110_salario_40h` | Salário médio, 40 horas: Auxiliar de desenvolvimento infantil | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_331110_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Auxiliar de desenvolvimento infantil (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_331110_vinculos` | Vínculos: Auxiliar de desenvolvimento infantil | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_334110_salario_40h` | Salário médio, 40 horas: Inspetor de alunos de escola pública | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_334110_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Inspetor de alunos de escola pública (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_334110_vinculos` | Vínculos: Inspetor de alunos de escola pública | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_334115_salario_40h` | Salário médio, 40 horas: Monitor de transporte escolar | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_334115_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Monitor de transporte escolar (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_334115_vinculos` | Vínculos: Monitor de transporte escolar | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_515305_salario_40h` | Salário médio, 40 horas: Educador social | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_515305_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Educador social (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_515305_vinculos` | Vínculos: Educador social | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_515325_salario_40h` | Salário médio, 40 horas: Socioeducador | RAIS e CAGED (base do NEES) | rede/salarios
`rais_cbo_515325_salario_40h_corrigido_ipca` | Salário médio, 40 horas: Socioeducador (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_cbo_515325_vinculos` | Vínculos: Socioeducador | RAIS e CAGED (base do NEES) | rede/salarios
`rais_pedagogico_gestao_salario_25h` | Salário médio, 25 horas: pedagógico e gestão | RAIS e CAGED (base do NEES) | rede/salarios
`rais_pedagogico_gestao_salario_25h_corrigido_ipca` | Salário médio, 25 horas: pedagógico e gestão (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_pedagogico_gestao_salario_40h` | Salário médio, 40 horas: pedagógico e gestão | RAIS e CAGED (base do NEES) | rede/salarios
`rais_pedagogico_gestao_salario_40h_corrigido_ipca` | Salário médio, 40 horas: pedagógico e gestão (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_pedagogico_gestao_vinculos` | Vínculos: pedagógico e gestão | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_especial_salario_25h` | Salário médio, 25 horas: professores de alunos com deficiência | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_especial_salario_25h_corrigido_ipca` | Salário médio, 25 horas: professores de alunos com deficiência (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_professores_especial_salario_40h` | Salário médio, 40 horas: professores de alunos com deficiência | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_especial_salario_40h_corrigido_ipca` | Salário médio, 40 horas: professores de alunos com deficiência (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_professores_especial_vinculos` | Vínculos: professores de alunos com deficiência | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_fundamental_salario_25h` | Salário médio, 25 horas: professores do ensino fundamental e da eja | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_fundamental_salario_25h_corrigido_ipca` | Salário médio, 25 horas: professores do ensino fundamental e da eja (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_professores_fundamental_salario_40h` | Salário médio, 40 horas: professores do ensino fundamental e da eja | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_fundamental_salario_40h_corrigido_ipca` | Salário médio, 40 horas: professores do ensino fundamental e da eja (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_professores_fundamental_vinculos` | Vínculos: professores do ensino fundamental e da eja | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_infantil_salario_25h` | Salário médio, 25 horas: professores da educação infantil | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_infantil_salario_25h_corrigido_ipca` | Salário médio, 25 horas: professores da educação infantil (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_professores_infantil_salario_40h` | Salário médio, 40 horas: professores da educação infantil | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_infantil_salario_40h_corrigido_ipca` | Salário médio, 40 horas: professores da educação infantil (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_professores_infantil_vinculos` | Vínculos: professores da educação infantil | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_medio_salario_25h` | Salário médio, 25 horas: professores do ensino médio | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_medio_salario_25h_corrigido_ipca` | Salário médio, 25 horas: professores do ensino médio (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_professores_medio_salario_40h` | Salário médio, 40 horas: professores do ensino médio | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_medio_salario_40h_corrigido_ipca` | Salário médio, 40 horas: professores do ensino médio (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_professores_medio_vinculos` | Vínculos: professores do ensino médio | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_salario_25h` | Salário médio, 25 horas: professores | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_salario_25h_corrigido_ipca` | Salário médio, 25 horas: professores (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_professores_salario_40h` | Salário médio, 40 horas: professores | RAIS e CAGED (base do NEES) | rede/salarios
`rais_professores_salario_40h_corrigido_ipca` | Salário médio, 40 horas: professores (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | rede/salarios
`rais_professores_vinculos` | Vínculos: professores | RAIS e CAGED (base do NEES) | rede/salarios
`receita_base_mde` | Receita de impostos e transferências (base dos 25% do ensino) | FNDE, SIOPE (mínimo em MDE) | financiamento/receita
`receita_base_mde_corrigido_ipca` | Receita de impostos e transferências (base dos 25% do ensino) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita
`receita_corrente` | Receita corrente do município | Tesouro Nacional, Siconfi (receita, DCA anexo I-C) | financiamento/receita
`receita_corrente_corrigido_ipca` | Receita corrente do município (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita
`receita_corrente_por_habitante` | Receita corrente por habitante | Tesouro Nacional, Siconfi (receita, DCA anexo I-C) | financiamento/receita
`receita_corrente_por_habitante_corrigido_ipca` | Receita corrente por habitante (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita
`receita_educacao_convenios_uniao` | Recebido para a educação: convênios com a União | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_educacao_convenios_uniao_corrigido_ipca` | Recebido para a educação: convênios com a União (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_educacao_estado` | Recebido para a educação: verba do Estado | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_educacao_estado_corrigido_ipca` | Recebido para a educação: verba do Estado (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_educacao_fnde_programas` | Recebido para a educação: programas do FNDE (merenda, transporte e outros) | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_educacao_fnde_programas_corrigido_ipca` | Recebido para a educação: programas do FNDE (merenda, transporte e outros) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_educacao_fundeb` | Recebido para a educação: Fundeb | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_educacao_fundeb_corrigido_ipca` | Recebido para a educação: Fundeb (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_educacao_precatorios` | Recebido para a educação: precatórios do Fundef e do Fundeb | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_educacao_precatorios_corrigido_ipca` | Recebido para a educação: precatórios do Fundef e do Fundeb (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_educacao_rendimentos` | Recebido para a educação: rendimentos de aplicação financeira | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_educacao_rendimentos_corrigido_ipca` | Recebido para a educação: rendimentos de aplicação financeira (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_educacao_salario_educacao` | Recebido para a educação: salário-educação | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_educacao_salario_educacao_corrigido_ipca` | Recebido para a educação: salário-educação (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_imposto_fpm` | Receita: FPM (Fundo de Participação dos Municípios) | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_imposto_fpm_corrigido_ipca` | Receita: FPM (Fundo de Participação dos Municípios) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_imposto_icms` | Receita: cota do ICMS | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_imposto_icms_corrigido_ipca` | Receita: cota do ICMS (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_imposto_ipi_exportacao` | Receita: cota do IPI-exportação | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_imposto_ipi_exportacao_corrigido_ipca` | Receita: cota do IPI-exportação (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_imposto_iptu` | Receita: IPTU | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_imposto_iptu_corrigido_ipca` | Receita: IPTU (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_imposto_ipva` | Receita: cota do IPVA | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_imposto_ipva_corrigido_ipca` | Receita: cota do IPVA (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_imposto_irrf` | Receita: imposto de renda retido pela prefeitura | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_imposto_irrf_corrigido_ipca` | Receita: imposto de renda retido pela prefeitura (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_imposto_iss` | Receita: ISS | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_imposto_iss_corrigido_ipca` | Receita: ISS (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_imposto_itbi` | Receita: ITBI | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_imposto_itbi_corrigido_ipca` | Receita: ITBI (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_imposto_itr` | Receita: ITR | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`receita_imposto_itr_corrigido_ipca` | Receita: ITR (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`receita_impostos_sobre_base_percentual` | Impostos um a um ÷ base dos 25% (só quando não batem) | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, receita) | financiamento/receita_msc
`renda_domiciliar_per_capita_media_branca` | Renda por pessoa do domicílio, média (branca) | IBGE | demografia/renda
`renda_domiciliar_per_capita_media_branca_corrigido_ipca` | Renda por pessoa do domicílio, média (branca) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | demografia/renda
`renda_domiciliar_per_capita_media_parda` | Renda por pessoa do domicílio, média (parda) | IBGE | demografia/renda
`renda_domiciliar_per_capita_media_parda_corrigido_ipca` | Renda por pessoa do domicílio, média (parda) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | demografia/renda
`renda_domiciliar_per_capita_media_preta` | Renda por pessoa do domicílio, média (preta) | IBGE | demografia/renda
`renda_domiciliar_per_capita_media_preta_corrigido_ipca` | Renda por pessoa do domicílio, média (preta) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | demografia/renda
`renda_domiciliar_per_capita_media_total` | Renda por pessoa do domicílio, média (total) | IBGE | demografia/renda
`renda_domiciliar_per_capita_media_total_corrigido_ipca` | Renda por pessoa do domicílio, média (total) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | demografia/renda
`renda_domiciliar_per_capita_mediana_branca` | Renda por pessoa do domicílio, mediana (branca) | IBGE | demografia/renda
`renda_domiciliar_per_capita_mediana_branca_corrigido_ipca` | Renda por pessoa do domicílio, mediana (branca) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | demografia/renda
`renda_domiciliar_per_capita_mediana_parda` | Renda por pessoa do domicílio, mediana (parda) | IBGE | demografia/renda
`renda_domiciliar_per_capita_mediana_parda_corrigido_ipca` | Renda por pessoa do domicílio, mediana (parda) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | demografia/renda
`renda_domiciliar_per_capita_mediana_preta` | Renda por pessoa do domicílio, mediana (preta) | IBGE | demografia/renda
`renda_domiciliar_per_capita_mediana_preta_corrigido_ipca` | Renda por pessoa do domicílio, mediana (preta) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | demografia/renda
`renda_domiciliar_per_capita_mediana_total` | Renda por pessoa do domicílio, mediana (total) | IBGE | demografia/renda
`renda_domiciliar_per_capita_mediana_total_corrigido_ipca` | Renda por pessoa do domicílio, mediana (total) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | demografia/renda
`saeb_publicas_5ef_escolas_abaixo_80` | Escolas públicas (municipais e estaduais juntas) com participação no Saeb abaixo de 80%, 5º ano | Inep, microdados do Saeb (participação das escolas públicas, somada po | rede/saeb_participacao
`saeb_publicas_5ef_escolas_abaixo_80_percentual` | Escolas públicas (municipais e estaduais juntas) com participação no Saeb abaixo de 80%, 5º ano | Inep, microdados do Saeb (participação das escolas públicas, somada po | rede/saeb_participacao
`saeb_publicas_5ef_escolas_avaliadas` | Escolas públicas (municipais e estaduais juntas) avaliadas no Saeb, 5º ano | Inep, microdados do Saeb (participação das escolas públicas, somada po | rede/saeb_participacao
`saeb_publicas_5ef_participacao_percentual` | Participação no Saeb das escolas públicas (municipais e estaduais juntas), 5º ano | Inep, microdados do Saeb (participação das escolas públicas, somada po | rede/saeb_participacao
`saeb_publicas_9ef_escolas_abaixo_80` | Escolas públicas (municipais e estaduais juntas) com participação no Saeb abaixo de 80%, 9º ano | Inep, microdados do Saeb (participação das escolas públicas, somada po | rede/saeb_participacao
`saeb_publicas_9ef_escolas_abaixo_80_percentual` | Escolas públicas (municipais e estaduais juntas) com participação no Saeb abaixo de 80%, 9º ano | Inep, microdados do Saeb (participação das escolas públicas, somada po | rede/saeb_participacao
`saeb_publicas_9ef_escolas_avaliadas` | Escolas públicas (municipais e estaduais juntas) avaliadas no Saeb, 9º ano | Inep, microdados do Saeb (participação das escolas públicas, somada po | rede/saeb_participacao
`saeb_publicas_9ef_participacao_percentual` | Participação no Saeb das escolas públicas (municipais e estaduais juntas), 9º ano | Inep, microdados do Saeb (participação das escolas públicas, somada po | rede/saeb_participacao
`saeb_publicas_conselho_escolar_percentual` | Escolas públicas (municipais e estaduais juntas) com Conselho Escolar, segundo o diretor | Inep, microdados do Saeb: questionários do diretor e do professor (esc | rede/questionarios
`saeb_publicas_conselho_escolar_respostas` | Escolas públicas (municipais e estaduais juntas) com Conselho Escolar, segundo o diretor: respostas na conta | Inep, microdados do Saeb: questionários do diretor e do professor (esc | rede/questionarios
`saeb_publicas_diretor_menos_2_anos_na_escola_percentual` | Escolas públicas (municipais e estaduais juntas) com diretor há menos de 2 anos na escola | Inep, microdados do Saeb: questionários do diretor e do professor (esc | rede/questionarios
`saeb_publicas_diretor_menos_2_anos_na_escola_respostas` | Escolas públicas (municipais e estaduais juntas) com diretor há menos de 2 anos na escola: respostas na conta | Inep, microdados do Saeb: questionários do diretor e do professor (esc | rede/questionarios
`saeb_publicas_em_escolas_abaixo_80` | Escolas públicas (municipais e estaduais juntas) com participação no Saeb abaixo de 80%, ensino médio | Inep, microdados do Saeb (participação das escolas públicas, somada po | rede/saeb_participacao
`saeb_publicas_em_escolas_abaixo_80_percentual` | Escolas públicas (municipais e estaduais juntas) com participação no Saeb abaixo de 80%, ensino médio | Inep, microdados do Saeb (participação das escolas públicas, somada po | rede/saeb_participacao
`saeb_publicas_em_escolas_avaliadas` | Escolas públicas (municipais e estaduais juntas) avaliadas no Saeb, ensino médio | Inep, microdados do Saeb (participação das escolas públicas, somada po | rede/saeb_participacao
`saeb_publicas_em_participacao_percentual` | Participação no Saeb das escolas públicas (municipais e estaduais juntas), ensino médio | Inep, microdados do Saeb (participação das escolas públicas, somada po | rede/saeb_participacao
`saeb_publicas_professor_formacao_20h_percentual` | Professores das escolas públicas (municipais e estaduais juntas) que fizeram ao menos um curso de 20 a 180 horas no ano | Inep, microdados do Saeb: questionários do diretor e do professor (esc | rede/questionarios
`saeb_publicas_professor_formacao_20h_respostas` | Professores das escolas públicas (municipais e estaduais juntas) que fizeram ao menos um curso de 20 a 180 horas no ano: respostas na conta | Inep, microdados do Saeb: questionários do diretor e do professor (esc | rede/questionarios
`saeb_publicas_professor_menos_3_anos_na_escola_percentual` | Professores das escolas públicas (municipais e estaduais juntas) há menos de 3 anos na escola | Inep, microdados do Saeb: questionários do diretor e do professor (esc | rede/questionarios
`saeb_publicas_professor_menos_3_anos_na_escola_respostas` | Professores das escolas públicas (municipais e estaduais juntas) há menos de 3 anos na escola: respostas na conta | Inep, microdados do Saeb: questionários do diretor e do professor (esc | rede/questionarios
`saeb_publicas_trafico_drogas_percentual` | Escolas públicas (municipais e estaduais juntas) em que o diretor relatou tráfico de drogas no ano | Inep, microdados do Saeb: questionários do diretor e do professor (esc | rede/questionarios
`saeb_publicas_trafico_drogas_respostas` | Escolas públicas (municipais e estaduais juntas) em que o diretor relatou tráfico de drogas no ano: respostas na conta | Inep, microdados do Saeb: questionários do diretor e do professor (esc | rede/questionarios
`saldo_educacao_convenios_uniao` | Em caixa em 31/12: convênios com a União | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, controle) | financiamento/receita_msc
`saldo_educacao_convenios_uniao_corrigido_ipca` | Em caixa em 31/12: convênios com a União (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`saldo_educacao_estado` | Em caixa em 31/12: verba do Estado | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, controle) | financiamento/receita_msc
`saldo_educacao_estado_corrigido_ipca` | Em caixa em 31/12: verba do Estado (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`saldo_educacao_fnde_programas` | Em caixa em 31/12: programas do FNDE (merenda, transporte e outros) | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, controle) | financiamento/receita_msc
`saldo_educacao_fnde_programas_corrigido_ipca` | Em caixa em 31/12: programas do FNDE (merenda, transporte e outros) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`saldo_educacao_fundeb` | Em caixa em 31/12: Fundeb | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, controle) | financiamento/receita_msc
`saldo_educacao_fundeb_corrigido_ipca` | Em caixa em 31/12: Fundeb (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`saldo_educacao_precatorios` | Em caixa em 31/12: precatórios do Fundef e do Fundeb | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, controle) | financiamento/receita_msc
`saldo_educacao_precatorios_corrigido_ipca` | Em caixa em 31/12: precatórios do Fundef e do Fundeb (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`saldo_educacao_salario_educacao` | Em caixa em 31/12: salário-educação | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, controle) | financiamento/receita_msc
`saldo_educacao_salario_educacao_corrigido_ipca` | Em caixa em 31/12: salário-educação (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`saldo_educacao_total` | Dinheiro da educação em caixa em 31/12 (fontes carimbadas) | Tesouro Nacional, Siconfi (Matriz de Saldos Contábeis, controle) | financiamento/receita_msc
`saldo_educacao_total_corrigido_ipca` | Dinheiro da educação em caixa em 31/12 (fontes carimbadas) (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/receita_msc
`siope_gasto_administracao` | Gasto com administração geral da educação | FNDE, SIOPE (gasto por área) | financiamento/gasto_area
`siope_gasto_administracao_corrigido_ipca` | Gasto com administração geral da educação (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/gasto_area
`siope_gasto_aluno_creche` | Creche: gasto por criança ao ano | EduTrilha: SIOPE e Censo Escolar | financiamento/gasto_etapa
`siope_gasto_aluno_creche_corrigido_ipca` | Creche: gasto por criança ao ano (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/gasto_etapa
`siope_gasto_aluno_creche_meio_municipios` | Creche: gasto por criança ao ano: valor do meio dos municípios | EduTrilha: valor do meio dos municípios | sem tela
`siope_gasto_aluno_creche_meio_municipios_corrigido_ipca` | Creche: gasto por criança ao ano: valor do meio dos municípios (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | sem tela
`siope_gasto_aluno_fundamental` | Fundamental: gasto por aluno ao ano | EduTrilha: SIOPE e Censo Escolar | financiamento/gasto_etapa
`siope_gasto_aluno_fundamental_corrigido_ipca` | Fundamental: gasto por aluno ao ano (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/gasto_etapa
`siope_gasto_aluno_fundamental_meio_municipios` | Fundamental: gasto por aluno ao ano: valor do meio dos municípios | EduTrilha: valor do meio dos municípios | sem tela
`siope_gasto_aluno_fundamental_meio_municipios_corrigido_ipca` | Fundamental: gasto por aluno ao ano: valor do meio dos municípios (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | sem tela
`siope_gasto_aluno_pre_escola` | Pré-escola: gasto por criança ao ano | EduTrilha: SIOPE e Censo Escolar | financiamento/gasto_etapa
`siope_gasto_aluno_pre_escola_corrigido_ipca` | Pré-escola: gasto por criança ao ano (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/gasto_etapa
`siope_gasto_aluno_pre_escola_meio_municipios` | Pré-escola: gasto por criança ao ano: valor do meio dos municípios | EduTrilha: valor do meio dos municípios | sem tela
`siope_gasto_aluno_pre_escola_meio_municipios_corrigido_ipca` | Pré-escola: gasto por criança ao ano: valor do meio dos municípios (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | sem tela
`siope_gasto_creche` | Gasto com creche | FNDE, SIOPE (gasto por área) | financiamento/gasto_area
`siope_gasto_creche_corrigido_ipca` | Gasto com creche (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/gasto_area
`siope_gasto_eja` | Gasto com EJA | FNDE, SIOPE (gasto por área) | financiamento/gasto_area
`siope_gasto_eja_corrigido_ipca` | Gasto com EJA (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/gasto_area
`siope_gasto_especial` | Gasto com educação especial | FNDE, SIOPE (gasto por área) | financiamento/gasto_area
`siope_gasto_especial_corrigido_ipca` | Gasto com educação especial (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/gasto_area
`siope_gasto_fundamental` | Gasto com fundamental | FNDE, SIOPE (gasto por área) | financiamento/gasto_area
`siope_gasto_fundamental_corrigido_ipca` | Gasto com fundamental (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/gasto_area
`siope_gasto_medio` | Gasto com médio | FNDE, SIOPE (gasto por área) | financiamento/gasto_area
`siope_gasto_medio_corrigido_ipca` | Gasto com médio (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/gasto_area
`siope_gasto_merenda` | Gasto com merenda | FNDE, SIOPE (gasto por área) | financiamento/gasto_area
`siope_gasto_merenda_corrigido_ipca` | Gasto com merenda (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/gasto_area
`siope_gasto_pre_escola` | Gasto com pré-escola | FNDE, SIOPE (gasto por área) | financiamento/gasto_area
`siope_gasto_pre_escola_corrigido_ipca` | Gasto com pré-escola (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/gasto_area
`siope_gasto_transporte` | Gasto com transporte escolar | FNDE, SIOPE (gasto por área) | financiamento/gasto_area
`siope_gasto_transporte_corrigido_ipca` | Gasto com transporte escolar (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/gasto_area
`transferencia_renda_familias` | Famílias no Bolsa Família ou Auxílio Brasil | EduTrilha: soma dos municípios; MDS, dados de programas sociais por mu | demografia/renda
`transferencia_renda_familias_por_100_habitantes` | Famílias em transferência de renda por 100 habitantes | EduTrilha: MDS e Censo 2022; EduTrilha: soma dos municípios | demografia/renda
`transferencia_renda_valor_medio` | Valor médio do Bolsa Família ou Auxílio Brasil | MDS, dados de programas sociais por município | demografia/renda
`transferencia_renda_valor_medio_corrigido_ipca` | Valor médio do Bolsa Família ou Auxílio Brasil (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | demografia/renda
`transicao_publicas_evasao_anos_finais_percentual` | Evasão nas escolas públicas (municipais e estaduais juntas), anos finais | Inep, indicadores educacionais: taxas de transição por município | rede/transicao
`transicao_publicas_evasao_anos_iniciais_percentual` | Evasão nas escolas públicas (municipais e estaduais juntas), anos iniciais | Inep, indicadores educacionais: taxas de transição por município | rede/transicao
`transicao_publicas_evasao_medio_percentual` | Evasão nas escolas públicas (municipais e estaduais juntas), ensino médio | Inep, indicadores educacionais: taxas de transição por município | rede/transicao
`transicao_publicas_migracao_eja_anos_finais_percentual` | Migração para a EJA nas escolas públicas (municipais e estaduais juntas), anos finais | Inep, indicadores educacionais: taxas de transição por município | rede/transicao
`transicao_publicas_migracao_eja_anos_iniciais_percentual` | Migração para a EJA nas escolas públicas (municipais e estaduais juntas), anos iniciais | Inep, indicadores educacionais: taxas de transição por município | rede/transicao
`transicao_publicas_migracao_eja_medio_percentual` | Migração para a EJA nas escolas públicas (municipais e estaduais juntas), ensino médio | Inep, indicadores educacionais: taxas de transição por município | rede/transicao
`transicao_publicas_promocao_anos_finais_percentual` | Promoção nas escolas públicas (municipais e estaduais juntas), anos finais | Inep, indicadores educacionais: taxas de transição por município | rede/transicao
`transicao_publicas_promocao_anos_iniciais_percentual` | Promoção nas escolas públicas (municipais e estaduais juntas), anos iniciais | Inep, indicadores educacionais: taxas de transição por município | rede/transicao
`transicao_publicas_promocao_medio_percentual` | Promoção nas escolas públicas (municipais e estaduais juntas), ensino médio | Inep, indicadores educacionais: taxas de transição por município | rede/transicao
`transicao_publicas_repeticao_anos_finais_percentual` | Repetência nas escolas públicas (municipais e estaduais juntas), anos finais | Inep, indicadores educacionais: taxas de transição por município | rede/transicao
`transicao_publicas_repeticao_anos_iniciais_percentual` | Repetência nas escolas públicas (municipais e estaduais juntas), anos iniciais | Inep, indicadores educacionais: taxas de transição por município | rede/transicao
`transicao_publicas_repeticao_medio_percentual` | Repetência nas escolas públicas (municipais e estaduais juntas), ensino médio | Inep, indicadores educacionais: taxas de transição por município | rede/transicao
`turmas_anos_finais_estadual` | Turmas: anos finais (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_anos_finais_federal` | Turmas: anos finais (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_anos_finais_municipal` | Turmas: anos finais (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_anos_finais_privada` | Turmas: anos finais (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_anos_finais_rural` | Turmas: anos finais (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_anos_finais_total` | Turmas: anos finais (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_anos_iniciais_estadual` | Turmas: anos iniciais (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_anos_iniciais_federal` | Turmas: anos iniciais (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_anos_iniciais_municipal` | Turmas: anos iniciais (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_anos_iniciais_privada` | Turmas: anos iniciais (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_anos_iniciais_rural` | Turmas: anos iniciais (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_anos_iniciais_total` | Turmas: anos iniciais (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_basica_estadual` | Turmas: básica (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_basica_federal` | Turmas: básica (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_basica_municipal` | Turmas: básica (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_basica_privada` | Turmas: básica (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_basica_rural` | Turmas: básica (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_basica_total` | Turmas: básica (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_creche_estadual` | Turmas: creche (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_creche_federal` | Turmas: creche (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_creche_municipal` | Turmas: creche (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_creche_privada` | Turmas: creche (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_creche_rural` | Turmas: creche (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_creche_total` | Turmas: creche (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_eja_estadual` | Turmas: EJA (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_eja_federal` | Turmas: EJA (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_eja_municipal` | Turmas: EJA (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_eja_privada` | Turmas: EJA (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_eja_rural` | Turmas: EJA (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_eja_total` | Turmas: EJA (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_medio_estadual` | Turmas: médio (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_medio_federal` | Turmas: médio (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_medio_municipal` | Turmas: médio (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_medio_privada` | Turmas: médio (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_medio_rural` | Turmas: médio (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_medio_total` | Turmas: médio (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_pre_escola_estadual` | Turmas: pré-escola (estadual) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_pre_escola_federal` | Turmas: pré-escola (federal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_pre_escola_municipal` | Turmas: pré-escola (municipal) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_pre_escola_privada` | Turmas: pré-escola (privada) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_pre_escola_rural` | Turmas: pré-escola (rural) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`turmas_pre_escola_total` | Turmas: pré-escola (total) | EduTrilha: soma dos municípios; Inep, Sinopse Estatística da Educação  | rede/turmas
`vaar_curriculo_bncc` | Currículo alinhado à BNCC | FNDE, VAAR do Fundeb | financiamento/resultado
`vaar_gestor_por_criterio` | Diretor escolhido por critério de mérito ou consulta | FNDE, VAAR do Fundeb | financiamento/resultado
`vaar_habilitado` | Habilitado a receber o VAAR | FNDE, VAAR do Fundeb | financiamento/resultado
`vaar_reducao_desigualdade` | Reduziu desigualdades de aprendizagem | FNDE, VAAR do Fundeb | financiamento/resultado
`vaar_saeb_80` | Atingiu 80% de participação no Saeb | FNDE, VAAR do Fundeb | financiamento/resultado
`vaar_valor` | Complementação VAAR do Fundeb, valor apurado | FNDE, VAAR do Fundeb em reais | financiamento/resultado
`vaar_valor_corrigido_ipca` | Complementação VAAR do Fundeb, valor apurado (R$ de 2025, corrigido pelo IPCA) | IBGE, IPCA aplicado pelo EduTrilha | financiamento/resultado
`vaar_valor_previsto` | Complementação VAAR do Fundeb, previsto | FNDE, VAAR do Fundeb em reais | financiamento/resultado
`vaat_capital_percentual` | VAAT em obras e equipamentos (mínimo 15%) | FNDE, SIOPE | financiamento/limites
`vaat_capital_percentual_meio_municipios` | VAAT em obras e equipamentos (mínimo 15%): valor do meio dos municípios | EduTrilha: valor do meio dos municípios | sem tela
`vaat_infantil_minimo_percentual` | VAAT na educação infantil: mínimo da rede | FNDE, SIOPE | financiamento/limites
`vaat_infantil_percentual` | VAAT na educação infantil | FNDE, SIOPE | financiamento/limites
`vaat_infantil_percentual_meio_municipios` | VAAT na educação infantil: valor do meio dos municípios | EduTrilha: valor do meio dos municípios | sem tela
`vinculo_anos_finais_clt_percentual` | Professores clt na rede municipal (anos finais) | Inep, Sinopse Estatística da Educação Básica | sem tela
`vinculo_anos_finais_efetivo_percentual` | Professores efetivo na rede municipal (anos finais) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_anos_finais_temporario_percentual` | Professores temporário na rede municipal (anos finais) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_anos_finais_terceirizado_percentual` | Professores terceirizado na rede municipal (anos finais) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_anos_iniciais_clt_percentual` | Professores clt na rede municipal (anos iniciais) | Inep, Sinopse Estatística da Educação Básica | sem tela
`vinculo_anos_iniciais_efetivo_percentual` | Professores efetivo na rede municipal (anos iniciais) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_anos_iniciais_temporario_percentual` | Professores temporário na rede municipal (anos iniciais) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_anos_iniciais_terceirizado_percentual` | Professores terceirizado na rede municipal (anos iniciais) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_basica_clt_percentual` | Professores clt na rede municipal (básica) | Inep, Sinopse Estatística da Educação Básica | sem tela
`vinculo_basica_efetivo_percentual` | Professores efetivo na rede municipal (básica) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_basica_temporario_percentual` | Professores temporário na rede municipal (básica) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_basica_terceirizado_percentual` | Professores terceirizado na rede municipal (básica) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_creche_clt_percentual` | Professores clt na rede municipal (creche) | Inep, Sinopse Estatística da Educação Básica | sem tela
`vinculo_creche_efetivo_percentual` | Professores efetivo na rede municipal (creche) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_creche_temporario_percentual` | Professores temporário na rede municipal (creche) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_creche_terceirizado_percentual` | Professores terceirizado na rede municipal (creche) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_medio_clt_percentual` | Professores clt na rede municipal (médio) | Inep, Sinopse Estatística da Educação Básica | sem tela
`vinculo_medio_efetivo_percentual` | Professores efetivo na rede municipal (médio) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_medio_temporario_percentual` | Professores temporário na rede municipal (médio) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_medio_terceirizado_percentual` | Professores terceirizado na rede municipal (médio) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_pre_escola_clt_percentual` | Professores clt na rede municipal (pré-escola) | Inep, Sinopse Estatística da Educação Básica | sem tela
`vinculo_pre_escola_efetivo_percentual` | Professores efetivo na rede municipal (pré-escola) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_pre_escola_temporario_percentual` | Professores temporário na rede municipal (pré-escola) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
`vinculo_pre_escola_terceirizado_percentual` | Professores terceirizado na rede municipal (pré-escola) | Inep, Sinopse Estatística da Educação Básica | rede/formacao
