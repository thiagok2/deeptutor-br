# Catálogo dos dados de contexto

Gerado por `catalogo.py`. Não editar à mão. Cada indicador tem nome, conta e cuidado em `dicionario.md`.

## Áreas e grupos

| Área | Grupo | Indicadores | Anos | Com valor por município | Com valor por UF e Brasil | Em dinheiro |
|---|---|---|---|---|---|---|
| Demografia e contexto social | Domicílios e deslocamento | 21 | 2022 | 21 | 21 | 0 |
| Demografia e contexto social | Escolaridade e frequência da população | 58 | 2019 a 2025 | 58 | 55 | 0 |
| Demografia e contexto social | População e território | 49 | 2015 a 2024 | 49 | 44 | 0 |
| Demografia e contexto social | Renda, pobreza e programas sociais | 23 | 2019 a 2026 | 23 | 16 | 11 |
| Financiamento | Complementação VAAR do Fundeb | 7 | 2023 a 2027 | 7 | 0 | 2 |
| Financiamento | Despesa e gasto por aluno | 13 | 2019 a 2025 | 13 | 9 | 11 |
| Financiamento | Limites legais (ensino e Fundeb) | 2 | 2024 | 2 | 0 | 0 |
| Aprendizagem | Crianças alfabetizadas | 4 | 2023 a 2030 | 4 | 3 | 0 |
| Trajetória escolar | Distorção idade-série | 12 | 2023 a 2025 | 12 | 12 | 0 |
| Profissionais da educação | Formação e vínculo dos docentes | 108 | 2019 a 2025 | 108 | 84 | 0 |
| Rede e oferta | Matrículas, escolas e turmas | 122 | 2019 a 2025 | 122 | 122 | 0 |
| Rede e oferta | Tempo integral | 80 | 2019 a 2025 | 80 | 80 | 0 |

Já nas telas ou só na base, fora de `contexto_municipio`:

| Tabelas | Área | Fonte | Nível | Situação |
|---|---|---|---|---|
| ideb_do_municipio, ideb_da_instituicao, ideb_do_territorio, metas_* | Aprendizagem e fluxo (Ideb) | Inep, Ideb 2005–2025 | escola, município, UF, Brasil | telas atuais |
| saeb_do_municipio | Aprendizagem | Inep, Saeb 2019–2025 (níveis de proficiência) | município, UF | só base |
| rendimento_da_instituicao, aprovacoes_* | Trajetória escolar | Inep, taxas de rendimento 2019–2025 | escola, município, UF, Brasil | telas atuais |
| censo_da_instituicao, comparacao_* | Rede e infraestrutura | Inep, Censo Escolar (AL 2011–2024, Brasil 2025) | escola, município, UF, Brasil | telas atuais |
| indicadores_de_contexto_da_instituicao | Rede e infraestrutura | Inep, indicadores HAD, IED, ATU, DSU 2023 e 2025 | escola | só base |
| rede_municipio, rede_municipio_pergunta, perfil_secretario | Gestão | Inep, questionário do secretário (Saeb 2023) | município (AL local), UF e Brasil agregado | só base |

## Fontes

| Fonte | Origem | Periodicidade | Cópia bruta (staging) | Municípios cobertos | Nota |
|---|---|---|---|---|---|
| IBGE | IBGE, API de agregados (Censo 2022, PIB dos municípios, Registro Civil) | Censo 2022 uma vez; PIB anual até 2023; nascimentos até 2024 | staging.ibge_municipio | 5570 de 5571 | Município e UF/Brasil direto da fonte. |
| Inep, Sinopse Estatística da Educação Básica | Inep, Sinopse do Censo Escolar 2024 (vínculo dos docentes) | Anual | staging.inep_sinopse_vinculo | 5568 de 5571 | Só 2024. |
| Inep, Sinopse Estatística da Educação Básica (matrículas) | Inep, Sinopse do Censo Escolar (matrículas, escolas, turmas, docentes, tempo integral) | Anual, 2019 a 2025 | staging.inep_sinopse_compacta, staging.inep_sinopse_abas | 5571 de 5571 | A Sinopse inteira (165 tabelas por município) está na base compacta; o contexto traz o que alimenta indicadores. |
| Inep, Indicadores Educacionais (adequação da formação docente) | Inep, Indicadores Educacionais, AFD | Anual, 2023 a 2025 | staging.inep_formacao_docente | 5571 de 5571 | Município, UF e Brasil. |
| Inep, Indicadores Educacionais (distorção idade-série) | Inep, Indicadores Educacionais, TDI | Anual, 2023 a 2025 | staging.inep_distorcao_municipio | 5571 de 5571 | Município, UF e Brasil. |
| Inep, Criança Alfabetizada | Inep, Avaliação da Alfabetização (2º ano, Saeb) | 2023 a 2025; metas até 2030 | staging.inep_alfabetizacao_municipio, staging.inep_alfabetizacao_uf | 5518 de 5571 | Município: rede municipal. UF e Brasil: rede pública. |
| FNDE, SIOPE | FNDE, SIOPE (dados abertos, Olinda) | Anual | staging.fnde_siope_indicador, staging.fnde_siope_subfuncao | 102 de 5571 | Só 2024; os outros anos aguardam o serviço do FNDE. |
| FNDE, VAAR do Fundeb | FNDE, portaria das condicionalidades do VAAR | Anual | staging.fnde_vaar | 5569 de 5571 | Sim ou não; participação exata no Saeb não é publicada. |
| FNDE, VAAR do Fundeb em reais | FNDE, valores do VAAR (2023–2025 apurado, 2026 previsto) | Anual | staging.fnde_vaar_valor | 4363 de 5571 |  |
| Tesouro Nacional, Siconfi | Tesouro Nacional, Siconfi, DCA anexo I-E (API para Alagoas 2019–2022; arquivos do Finbra para 2023–2025, Brasil) | Anual | staging.tesouro_despesa_funcao | 5569 de 5571 | Brasil em 2023 a 2025 (Finbra); 2019 a 2022 só Alagoas. Gasto por aluno: Brasil só em 2024 e 2025 (matrículas), Alagoas todos os anos. |
| MDS, dados de programas sociais por município | MDS, VIS DATA (CadÚnico, Bolsa Família, BPC) | Mensal; guardamos dezembro de cada ano | staging.mds_programas_municipio | 5571 de 5571 |  |
| EduTrilha: soma dos municípios | Conta do EduTrilha: soma das contagens dos municípios por UF e Brasil | Refeita a cada carga | — | — de 5571 | Nunca média de percentuais. |
| EduTrilha: contas sobre dados carregados | Conta do EduTrilha (faixas de idade, atendimento, despesa sobre o PIB, ensino médio 15 a 17) | Refeita a cada carga | — | 5570 de 5571 |  |
| EduTrilha: MDS e Censo 2022 | Conta do EduTrilha: programas sociais sobre a população de 2022 | Refeita a cada carga | — | 5570 de 5571 |  |
| EduTrilha: Siconfi e Censo Escolar | Conta do EduTrilha: despesa ÷ matrículas da rede | Refeita a cada carga | — | 5569 de 5571 | Três medidas de gasto por aluno, guardadas separadas. |

## Fontes olhadas e não carregadas, ou só em parte

| Fonte | Situação | Motivo ou nota |
|---|---|---|
| Siconfi, API de DCA por ente | Em uso (Alagoas 2019 a 2025) | Uma chamada por município (~2,2 s); 200 chamadas sem falha; Brasil por ano ≈ 3,5 h, por isso o Finbra. |
| Finbra, "Consultar Finbra" no site do Siconfi | Em uso (download manual, 2023 a 2025) | A página tem captcha (hCaptcha), então não automatizamos. Uma pessoa baixa um arquivo por ano (Contas Anuais, todos os municípios) e o EduTrilha carrega. |
| SIOPE, dados abertos (Olinda do FNDE) | Parcial (2024, Alagoas) | Serviço lento ou fora do ar nos outros anos; chamadas de até 10 min. |
| Finbra de 2019 a 2022 | Pendente (download manual) | Mesmo caminho dos arquivos de 2023 a 2025. |
| Sinopse do Censo Escolar de outros anos | Em uso (2019 a 2025) | Inteira em staging.inep_sinopse_compacta (≈200 MB por ano); originais guardados em deeptutor-br/fontes/sinopse. A de 2025 tem desenho novo e leitor próprio. |
| Microdados do Censo Escolar 2024 | Em uso só como tabela de escolas | O pacote aberto não traz matrícula nem docente por pessoa; AEE e pós-graduação docente não saem daqui. |
| MUNIC (IBGE) | Pendente | Plano de carreira, conselhos e gestão democrática (metas 18 e 19 do PNE). Formato e acesso ainda não verificados. |
| Registro Civil (IBGE) no lugar do Sinasc (DataSUS) | Em uso | Já vem por município no mesmo serviço do Censo; o último ano pode estar incompleto. |
| Atlas do Desenvolvimento Humano (IDHM) e Gini | Não carregado | IDHM só de 2010; Gini do Censo 2022 não verificado. O relatório do TCE-AL de Maceió cita os dois. |
| IFDM Educação (Firjan) | Não verificado | Citado no relatório do TCE-AL de Maceió; disponibilidade atual desconhecida. |
| PNAD Contínua (IBGE) | Não carregado | Só por UF e Brasil; serviria para salário docente (meta 17) e escolaridade por renda. |
| RAIS | Não carregado | Vínculos e salários; acesso e uso por município não verificados. |
| Painel de Monitoramento do PNE (Inep) | Sem uso | É um painel Power BI sem planilha nem API; refazemos os indicadores com as fontes acima. |
| Indicadores oficiais do novo PNE 2026–2036 (Inep) | Não publicados até onde achei | Prazo legal ~out/2026; conferir de novo. |
| QEdu | Recusa acesso automático | Não usado. |
| ICMS educacional (IQEAL em Alagoas) | Fora de escopo | Política estadual; investigação separada. |
| Censo da Educação Superior | Fora de escopo | Metas 12 a 14 do PNE; sem recorte municipal útil nesta rodada. |
| Pedidos por LAI ao Inep (participação exata no Saeb) | Descartado pelo usuário | O Inep mascara o percentual por escola e município. |
| Relatórios de planos de outras cidades e estados | Referência | Goiânia, Rio, Maricá, Francisco Beltrão, Pontal do Araguaia, Bahia e Goiás; Maceió só pelo TCE-AL (2019). |

## Indicadores por grupo

### Demografia e contexto social

**Domicílios e deslocamento**

- `deslocamento_trabalho_ate_cinco_minutos`: Ida ao trabalho: até cinco minutos (%)
- `deslocamento_trabalho_de_seis_minutos_ate_quinze_minutos`: Ida ao trabalho: de seis minutos até quinze minutos (%)
- `deslocamento_trabalho_mais_de_duas_horas_ate_quatro_horas`: Ida ao trabalho: mais de duas horas até quatro horas (%)
- `deslocamento_trabalho_mais_de_meia_hora_ate_uma_hora`: Ida ao trabalho: mais de meia hora até uma hora (%)
- `deslocamento_trabalho_mais_de_quatro_horas`: Ida ao trabalho: mais de quatro horas (%)
- `deslocamento_trabalho_mais_de_quinze_minutos_ate_meia_hora`: Ida ao trabalho: mais de quinze minutos até meia hora (%)
- `deslocamento_trabalho_mais_de_uma_hora_ate_duas_horas`: Ida ao trabalho: mais de uma hora até duas horas (%)
- `domicilios_agua_canalizada_ate_dentro_da_casa_apartamento_ou_habitacao`: Domicílios: água canalizada até dentro da casa apartamento ou habitação (%)
- `domicilios_agua_canalizada_mas_apenas_no_terreno`: Domicílios: água canalizada mas apenas no terreno (%)
- `domicilios_agua_sem_agua_canalizada`: Domicílios: água sem água canalizada (%)
- `domicilios_com_internet`: Domicílios: com internet (%)
- `domicilios_com_maquina_de_lavar`: Domicílios: com máquina de lavar (%)
- `domicilios_conjuge_domicilio_com_responsavel_e_conjuge_de_mesmo_sexo`: Domicílios: cônjuge domicílio com responsável e cônjuge de mesmo sexo (%)
- `domicilios_conjuge_domicilio_com_responsavel_e_conjuge_de_sexo_diferente`: Domicílios: cônjuge domicílio com responsável e cônjuge de sexo diferente (%)
- `domicilios_conjuge_domicilio_sem_conjuge`: Domicílios: cônjuge domicílio sem cônjuge (%)
- `domicilios_esgoto_fossa_rudimentar_ou_buraco`: Domicílios: esgoto fossa rudimentar ou buraco (%)
- `domicilios_esgoto_rede_geral_rede_pluvial_ou_fossa_ligada_a_rede`: Domicílios: esgoto rede geral rede pluvial ou fossa ligada a rede (%)
- `domicilios_esgoto_rio_lago_corrego_ou_mar`: Domicílios: esgoto rio lago córrego ou mar (%)
- `domicilios_esgoto_vala`: Domicílios: esgoto vala (%)
- `domicilios_lixo_coletado`: Domicílios: lixo coletado (%)
- `domicilios_sem_banheiro`: Domicílios: sem banheiro (%)

**Escolaridade e frequência da população**

- `alfabetizacao_branca`: Alfabetização de 15 anos ou mais (branca) (%)
- `alfabetizacao_indigena`: Alfabetização de 15 anos ou mais (indígena) (%)
- `alfabetizacao_parda`: Alfabetização de 15 anos ou mais (parda) (%)
- `alfabetizacao_preta`: Alfabetização de 15 anos ou mais (preta) (%)
- `alfabetizacao_total`: Alfabetização de 15 anos ou mais (total) (%)
- `analfabetismo_taxa_18_a_24_anos_branca`: Taxa de analfabetismo, 15 anos ou mais (18 a 24 anos branca) (%)
- `analfabetismo_taxa_18_a_24_anos_parda`: Taxa de analfabetismo, 15 anos ou mais (18 a 24 anos parda) (%)
- `analfabetismo_taxa_18_a_24_anos_preta`: Taxa de analfabetismo, 15 anos ou mais (18 a 24 anos preta) (%)
- `analfabetismo_taxa_18_a_24_anos_total`: Taxa de analfabetismo, 15 anos ou mais (18 a 24 anos total) (%)
- `analfabetismo_taxa_60_anos_ou_mais_branca`: Taxa de analfabetismo, 15 anos ou mais (60 anos ou mais branca) (%)
- `analfabetismo_taxa_60_anos_ou_mais_parda`: Taxa de analfabetismo, 15 anos ou mais (60 anos ou mais parda) (%)
- `analfabetismo_taxa_60_anos_ou_mais_preta`: Taxa de analfabetismo, 15 anos ou mais (60 anos ou mais preta) (%)
- `analfabetismo_taxa_60_anos_ou_mais_total`: Taxa de analfabetismo, 15 anos ou mais (60 anos ou mais total) (%)
- `analfabetismo_taxa_total_branca`: Taxa de analfabetismo, 15 anos ou mais (total branca) (%)
- `analfabetismo_taxa_total_parda`: Taxa de analfabetismo, 15 anos ou mais (total parda) (%)
- `analfabetismo_taxa_total_preta`: Taxa de analfabetismo, 15 anos ou mais (total preta) (%)
- `analfabetismo_taxa_total_total`: Taxa de analfabetismo, 15 anos ou mais (total total) (%)
- `anos_estudo_medio_18_a_24_anos_branca`: Anos de estudo em média (18 a 24 anos branca) (anos)
- `anos_estudo_medio_18_a_24_anos_parda`: Anos de estudo em média (18 a 24 anos parda) (anos)
- `anos_estudo_medio_18_a_24_anos_preta`: Anos de estudo em média (18 a 24 anos preta) (anos)
- `anos_estudo_medio_18_a_24_anos_total`: Anos de estudo em média (18 a 24 anos total) (anos)
- `anos_estudo_medio_25_a_29_anos_branca`: Anos de estudo em média (25 a 29 anos branca) (anos)
- `anos_estudo_medio_25_a_29_anos_parda`: Anos de estudo em média (25 a 29 anos parda) (anos)
- `anos_estudo_medio_25_a_29_anos_preta`: Anos de estudo em média (25 a 29 anos preta) (anos)
- `anos_estudo_medio_25_a_29_anos_total`: Anos de estudo em média (25 a 29 anos total) (anos)
- `anos_estudo_medio_25_anos_ou_mais_branca`: Anos de estudo em média (25 anos ou mais branca) (anos)
- `anos_estudo_medio_25_anos_ou_mais_parda`: Anos de estudo em média (25 anos ou mais parda) (anos)
- `anos_estudo_medio_25_anos_ou_mais_preta`: Anos de estudo em média (25 anos ou mais preta) (anos)
- `anos_estudo_medio_25_anos_ou_mais_total`: Anos de estudo em média (25 anos ou mais total) (anos)
- `atendimento_creche_matriculas_percentual`: Matrículas na creche sobre a população da faixa (%)
- `atendimento_pre_escola_matriculas_percentual`: Matrículas na pré escola sobre a população da faixa (%)
- `escolarizacao_taxa_15_a_17_anos_pessoa_com_deficiencia`: Taxa de escolarização (15 a 17 anos pessoa com deficiência) (%)
- `escolarizacao_taxa_15_a_17_anos_pessoa_sem_deficiencia`: Taxa de escolarização (15 a 17 anos pessoa sem deficiência) (%)
- `escolarizacao_taxa_6_a_14_anos_pessoa_com_deficiencia`: Taxa de escolarização (6 a 14 anos pessoa com deficiência) (%)
- `escolarizacao_taxa_6_a_14_anos_pessoa_sem_deficiencia`: Taxa de escolarização (6 a 14 anos pessoa sem deficiência) (%)
- `frequencia_escolar_0_a_3_anos`: Frequência à escola, 0 a 3 anos (%)
- `frequencia_escolar_15_a_17_anos`: Frequência à escola, 15 a 17 anos (%)
- `frequencia_escolar_15_a_17_anos_branca`: Frequência à escola, 15 a 17 anos branca (%)
- `frequencia_escolar_15_a_17_anos_parda`: Frequência à escola, 15 a 17 anos parda (%)
- `frequencia_escolar_15_a_17_anos_preta`: Frequência à escola, 15 a 17 anos preta (%)
- `frequencia_escolar_4_a_5_anos`: Frequência à escola, 4 a 5 anos (%)
- `frequencia_escolar_6_a_14_anos`: Frequência à escola, 6 a 14 anos (%)
- `frequencia_escolar_6_a_14_anos_branca`: Frequência à escola, 6 a 14 anos branca (%)
- `frequencia_escolar_6_a_14_anos_parda`: Frequência à escola, 6 a 14 anos parda (%)
- `frequencia_escolar_6_a_14_anos_preta`: Frequência à escola, 6 a 14 anos preta (%)
- `frequenta_ensino_medio_15_a_17_percentual`: Pessoas de 15 a 17 anos no ensino médio regular (%)
- `frequentavam_nivel_educacao_de_jovens_e_adultos_do_ensino_fundamental_15_a_17_anos`: Pessoas que frequentavam escola, por nível (educação de jovens e adultos do ensino fundamental 15 a 17 anos) (pessoas)
- `frequentavam_nivel_educacao_de_jovens_e_adultos_do_ensino_fundamental_6_a_14_anos`: Pessoas que frequentavam escola, por nível (educação de jovens e adultos do ensino fundamental 6 a 14 anos) (pessoas)
- `frequentavam_nivel_educacao_de_jovens_e_adultos_do_ensino_medio_15_a_17_anos`: Pessoas que frequentavam escola, por nível (educação de jovens e adultos do ensino médio 15 a 17 anos) (pessoas)
- `frequentavam_nivel_educacao_de_jovens_e_adultos_do_ensino_medio_6_a_14_anos`: Pessoas que frequentavam escola, por nível (educação de jovens e adultos do ensino médio 6 a 14 anos) (pessoas)
- `frequentavam_nivel_regular_de_ensino_fundamental_15_a_17_anos`: Pessoas que frequentavam escola, por nível (regular de ensino fundamental 15 a 17 anos) (pessoas)
- `frequentavam_nivel_regular_de_ensino_fundamental_6_a_14_anos`: Pessoas que frequentavam escola, por nível (regular de ensino fundamental 6 a 14 anos) (pessoas)
- `frequentavam_nivel_regular_do_ensino_medio_15_a_17_anos`: Pessoas que frequentavam escola, por nível (regular do ensino médio 15 a 17 anos) (pessoas)
- `frequentavam_nivel_regular_do_ensino_medio_6_a_14_anos`: Pessoas que frequentavam escola, por nível (regular do ensino médio 6 a 14 anos) (pessoas)
- `instrucao_25_mais_fundamental_completo_e_medio_incompleto_percentual`: Adultos de 25 anos ou mais: fundamental completo e médio incompleto (%)
- `instrucao_25_mais_medio_completo_e_superior_incompleto_percentual`: Adultos de 25 anos ou mais: médio completo e superior incompleto (%)
- `instrucao_25_mais_sem_instrucao_e_fundamental_incompleto_percentual`: Adultos de 25 anos ou mais: sem instrução e fundamental incompleto (%)
- `instrucao_25_mais_superior_completo_percentual`: Adultos de 25 anos ou mais: superior completo (%)

**População e território**

- `area_km2`: Área do município (km²)
- `autismo_percentual`: População com diagnóstico de autismo (%)
- `densidade`: Densidade demográfica (habitantes por km²)
- `favelas`: Favelas e comunidades urbanas (quantidade)
- `moradores_por_domicilio`: Moradores por domicílio (pessoas)
- `nascidos_vivos`: Nascidos vivos no ano, pela residência da mãe (nascimentos)
- `populacao`: População (habitantes)
- `populacao_2_mais_pessoa_com_deficiencia_percentual`: Pessoa com deficiência (2 anos ou mais) (%)
- `populacao_faixa_0_a_3_anos`: População de 0 a 3 anos (habitantes)
- `populacao_faixa_15_a_17_anos`: População de 15 a 17 anos (habitantes)
- `populacao_faixa_18_a_24_anos`: População de 18 a 24 anos (habitantes)
- `populacao_faixa_4_a_5_anos`: População de 4 a 5 anos (habitantes)
- `populacao_faixa_6_a_14_anos`: População de 6 a 14 anos (habitantes)
- `populacao_idade_0_a_4_anos`: População de 0 a 4 anos (habitantes)
- `populacao_idade_10_a_14_anos`: População de 10 a 14 anos (habitantes)
- `populacao_idade_10_anos`: População de 10 anos (habitantes)
- `populacao_idade_11_anos`: População de 11 anos (habitantes)
- `populacao_idade_12_anos`: População de 12 anos (habitantes)
- `populacao_idade_13_anos`: População de 13 anos (habitantes)
- `populacao_idade_14_anos`: População de 14 anos (habitantes)
- `populacao_idade_15_a_19_anos`: População de 15 a 19 anos (habitantes)
- `populacao_idade_15_anos`: População de 15 anos (habitantes)
- `populacao_idade_16_anos`: População de 16 anos (habitantes)
- `populacao_idade_17_anos`: População de 17 anos (habitantes)
- `populacao_idade_18_anos`: População de 18 anos (habitantes)
- `populacao_idade_19_anos`: População de 19 anos (habitantes)
- `populacao_idade_1_ano`: População de 1 ano (habitantes)
- `populacao_idade_20_anos`: População de 20 anos (habitantes)
- `populacao_idade_21_anos`: População de 21 anos (habitantes)
- `populacao_idade_22_anos`: População de 22 anos (habitantes)
- `populacao_idade_23_anos`: População de 23 anos (habitantes)
- `populacao_idade_24_anos`: População de 24 anos (habitantes)
- `populacao_idade_2_anos`: População de 2 anos (habitantes)
- `populacao_idade_3_anos`: População de 3 anos (habitantes)
- `populacao_idade_4_anos`: População de 4 anos (habitantes)
- `populacao_idade_5_a_9_anos`: População de 5 a 9 anos (habitantes)
- `populacao_idade_5_anos`: População de 5 anos (habitantes)
- `populacao_idade_6_anos`: População de 6 anos (habitantes)
- `populacao_idade_7_anos`: População de 7 anos (habitantes)
- `populacao_idade_8_anos`: População de 8 anos (habitantes)
- `populacao_idade_9_anos`: População de 9 anos (habitantes)
- `populacao_idade_menos_de_1_ano`: População de menos de 1 ano (habitantes)
- `populacao_percentual_amarela`: População amarela (%)
- `populacao_percentual_branca`: População branca (%)
- `populacao_percentual_indigena`: População indígena (%)
- `populacao_percentual_parda`: População parda (%)
- `populacao_percentual_preta`: População preta (%)
- `populacao_percentual_rural`: População rural (%)
- `populacao_percentual_urbana`: População urbana (%)

**Renda, pobreza e programas sociais**

- `bolsa_familia_frequencia_acompanhada_percentual`: Crianças do Bolsa Família com frequência escolar acompanhada (%)
- `bolsa_familia_pessoas_7_a_17`: Pessoas de 7 a 17 anos no Bolsa Família (pessoas)
- `bpc_beneficiarios`: Beneficiários do BPC (pessoas)
- `bpc_beneficiarios_deficiencia`: Beneficiários do BPC com deficiência (pessoas)
- `bpc_beneficiarios_percentual_populacao`: Bpc beneficiarios em relação à população (%)
- `bpc_valor_mes`: Valor pago de BPC no mês (R$)
- `cadunico_familias`: Famílias no Cadastro Único (quantidade)
- `cadunico_familias_ate_meio_salario`: Famílias no Cadastro Único (até meio salário) (famílias)
- `cadunico_familias_pobreza`: Famílias no Cadastro Único (pobreza) (famílias)
- `cadunico_pessoas`: Pessoas no Cadastro Único (quantidade)
- `cadunico_pessoas_percentual_populacao`: Cadunico pessoas em relação à população (%)
- `pib_mil_reais`: PIB do município (mil R$)
- `renda_domiciliar_per_capita_media_branca`: Renda por pessoa do domicílio, média (branca) (R$)
- `renda_domiciliar_per_capita_media_parda`: Renda por pessoa do domicílio, média (parda) (R$)
- `renda_domiciliar_per_capita_media_preta`: Renda por pessoa do domicílio, média (preta) (R$)
- `renda_domiciliar_per_capita_media_total`: Renda por pessoa do domicílio, média (total) (R$)
- `renda_domiciliar_per_capita_mediana_branca`: Renda por pessoa do domicílio, mediana (branca) (R$)
- `renda_domiciliar_per_capita_mediana_parda`: Renda por pessoa do domicílio, mediana (parda) (R$)
- `renda_domiciliar_per_capita_mediana_preta`: Renda por pessoa do domicílio, mediana (preta) (R$)
- `renda_domiciliar_per_capita_mediana_total`: Renda por pessoa do domicílio, mediana (total) (R$)
- `transferencia_renda_familias`: Famílias no Bolsa Família ou Auxílio Brasil (famílias)
- `transferencia_renda_familias_por_100_habitantes`: Famílias em transferência de renda por 100 habitantes (famílias)
- `transferencia_renda_valor_medio`: Valor médio do Bolsa Família ou Auxílio Brasil (R$ por família)

### Financiamento

**Complementação VAAR do Fundeb**

- `vaar_curriculo_bncc`: Currículo alinhado à BNCC (0 ou 1)
- `vaar_gestor_por_criterio`: Diretor escolhido por critério de mérito ou consulta (0 ou 1)
- `vaar_habilitado`: Habilitado a receber o VAAR (0 ou 1)
- `vaar_reducao_desigualdade`: Reduziu desigualdades de aprendizagem (0 ou 1)
- `vaar_saeb_80`: Atingiu 80% de participação no Saeb (0 ou 1)
- `vaar_valor`: Complementação VAAR do Fundeb, valor apurado (R$)
- `vaar_valor_previsto`: Complementação VAAR do Fundeb, previsto (R$)

**Despesa e gasto por aluno**

- `despesa_assistencia_empenhada`: Despesa em assistência (empenhada) (R$)
- `despesa_assistencia_liquidada`: Despesa em assistência (liquidada) (R$)
- `despesa_educacao_empenhada`: Despesa em educação (empenhada) (R$)
- `despesa_educacao_liquidada`: Despesa em educação (liquidada) (R$)
- `despesa_educacao_percentual_pib`: Despesa liquidada em educação sobre o PIB do município (%)
- `despesa_saude_empenhada`: Despesa em saúde (empenhada) (R$)
- `despesa_saude_liquidada`: Despesa em saúde (liquidada) (R$)
- `gasto_aluno_siope_basica`: Investimento por aluno publicado pelo SIOPE (básica) (R$ por aluno)
- `gasto_aluno_siope_fundamental`: Investimento por aluno publicado pelo SIOPE (fundamental) (R$ por aluno)
- `gasto_aluno_tesouro_empenhado`: Gasto em educação por aluno (empenhado) (R$ por aluno)
- `gasto_aluno_tesouro_liquidado`: Gasto em educação por aluno (liquidado) (R$ por aluno)
- `gasto_aluno_tesouro_valor_estranho`: Gasto por aluno fora do esperado (0 ou 1)
- `gasto_professor_por_aluno_siope`: Despesa com professores por aluno (R$ por aluno)

**Limites legais (ensino e Fundeb)**

- `aplicacao_mde_percentual`: Receita de impostos aplicada em ensino (mínimo 25%) (%)
- `fundeb_remuneracao_percentual`: Fundeb usado em remuneração (mínimo 70%) (%)

### Aprendizagem

**Crianças alfabetizadas**

- `alfabetizacao_alunos_percentual`: Crianças alfabetizadas no 2º ano (rede municipal) (%)
- `alfabetizacao_meta_percentual`: Meta de crianças alfabetizadas no ano (%)
- `alfabetizacao_nivel`: Nível Criança Alfabetizada (0 a 5)
- `alfabetizacao_participacao_percentual`: Participação na avaliação de alfabetização (%)

### Trajetória escolar

**Distorção idade-série**

- `distorcao_idade_serie_anos_finais_estadual_percentual`: Distorção idade-série (anos finais, rede estadual) (%)
- `distorcao_idade_serie_anos_finais_municipal_percentual`: Distorção idade-série (anos finais, rede municipal) (%)
- `distorcao_idade_serie_anos_finais_total_percentual`: Distorção idade-série (anos finais, rede total) (%)
- `distorcao_idade_serie_anos_iniciais_estadual_percentual`: Distorção idade-série (anos iniciais, rede estadual) (%)
- `distorcao_idade_serie_anos_iniciais_municipal_percentual`: Distorção idade-série (anos iniciais, rede municipal) (%)
- `distorcao_idade_serie_anos_iniciais_total_percentual`: Distorção idade-série (anos iniciais, rede total) (%)
- `distorcao_idade_serie_fundamental_estadual_percentual`: Distorção idade-série (fundamental, rede estadual) (%)
- `distorcao_idade_serie_fundamental_municipal_percentual`: Distorção idade-série (fundamental, rede municipal) (%)
- `distorcao_idade_serie_fundamental_total_percentual`: Distorção idade-série (fundamental, rede total) (%)
- `distorcao_idade_serie_medio_estadual_percentual`: Distorção idade-série (médio, rede estadual) (%)
- `distorcao_idade_serie_medio_municipal_percentual`: Distorção idade-série (médio, rede municipal) (%)
- `distorcao_idade_serie_medio_total_percentual`: Distorção idade-série (médio, rede total) (%)

### Profissionais da educação

**Formação e vínculo dos docentes**

- `docentes_anos_finais_estadual`: Docentes: anos finais (estadual) (quantidade)
- `docentes_anos_finais_federal`: Docentes: anos finais (federal) (quantidade)
- `docentes_anos_finais_municipal`: Docentes: anos finais (municipal) (quantidade)
- `docentes_anos_finais_privada`: Docentes: anos finais (privada) (quantidade)
- `docentes_anos_finais_rural`: Docentes: anos finais (rural) (quantidade)
- `docentes_anos_finais_total`: Docentes: anos finais (total) (quantidade)
- `docentes_anos_iniciais_estadual`: Docentes: anos iniciais (estadual) (quantidade)
- `docentes_anos_iniciais_federal`: Docentes: anos iniciais (federal) (quantidade)
- `docentes_anos_iniciais_municipal`: Docentes: anos iniciais (municipal) (quantidade)
- `docentes_anos_iniciais_privada`: Docentes: anos iniciais (privada) (quantidade)
- `docentes_anos_iniciais_rural`: Docentes: anos iniciais (rural) (quantidade)
- `docentes_anos_iniciais_total`: Docentes: anos iniciais (total) (quantidade)
- `docentes_basica_estadual`: Docentes: básica (estadual) (quantidade)
- `docentes_basica_federal`: Docentes: básica (federal) (quantidade)
- `docentes_basica_municipal`: Docentes: básica (municipal) (quantidade)
- `docentes_basica_privada`: Docentes: básica (privada) (quantidade)
- `docentes_basica_rural`: Docentes: básica (rural) (quantidade)
- `docentes_basica_total`: Docentes: básica (total) (quantidade)
- `docentes_creche_estadual`: Docentes: creche (estadual) (quantidade)
- `docentes_creche_federal`: Docentes: creche (federal) (quantidade)
- `docentes_creche_municipal`: Docentes: creche (municipal) (quantidade)
- `docentes_creche_privada`: Docentes: creche (privada) (quantidade)
- `docentes_creche_rural`: Docentes: creche (rural) (quantidade)
- `docentes_creche_total`: Docentes: creche (total) (quantidade)
- `docentes_eja_estadual`: Docentes: eja (estadual) (quantidade)
- `docentes_eja_federal`: Docentes: eja (federal) (quantidade)
- `docentes_eja_municipal`: Docentes: eja (municipal) (quantidade)
- `docentes_eja_privada`: Docentes: eja (privada) (quantidade)
- `docentes_eja_rural`: Docentes: eja (rural) (quantidade)
- `docentes_eja_total`: Docentes: eja (total) (quantidade)
- `docentes_medio_estadual`: Docentes: médio (estadual) (quantidade)
- `docentes_medio_federal`: Docentes: médio (federal) (quantidade)
- `docentes_medio_municipal`: Docentes: médio (municipal) (quantidade)
- `docentes_medio_privada`: Docentes: médio (privada) (quantidade)
- `docentes_medio_rural`: Docentes: médio (rural) (quantidade)
- `docentes_medio_total`: Docentes: médio (total) (quantidade)
- `docentes_pre_escola_estadual`: Docentes: pré escola (estadual) (quantidade)
- `docentes_pre_escola_federal`: Docentes: pré escola (federal) (quantidade)
- `docentes_pre_escola_municipal`: Docentes: pré escola (municipal) (quantidade)
- `docentes_pre_escola_privada`: Docentes: pré escola (privada) (quantidade)
- `docentes_pre_escola_rural`: Docentes: pré escola (rural) (quantidade)
- `docentes_pre_escola_total`: Docentes: pré escola (total) (quantidade)
- `formacao_adequada_anos_finais_estadual_percentual`: Docências com formação adequada à disciplina (anos finais, rede estadual) (%)
- `formacao_adequada_anos_finais_municipal_percentual`: Docências com formação adequada à disciplina (anos finais, rede municipal) (%)
- `formacao_adequada_anos_finais_total_percentual`: Docências com formação adequada à disciplina (anos finais, rede total) (%)
- `formacao_adequada_anos_iniciais_estadual_percentual`: Docências com formação adequada à disciplina (anos iniciais, rede estadual) (%)
- `formacao_adequada_anos_iniciais_municipal_percentual`: Docências com formação adequada à disciplina (anos iniciais, rede municipal) (%)
- `formacao_adequada_anos_iniciais_total_percentual`: Docências com formação adequada à disciplina (anos iniciais, rede total) (%)
- `formacao_adequada_educacao_infantil_estadual_percentual`: Docências com formação adequada à disciplina (educação infantil, rede estadual) (%)
- `formacao_adequada_educacao_infantil_municipal_percentual`: Docências com formação adequada à disciplina (educação infantil, rede municipal) (%)
- `formacao_adequada_educacao_infantil_total_percentual`: Docências com formação adequada à disciplina (educação infantil, rede total) (%)
- `formacao_adequada_eja_fundamental_estadual_percentual`: Docências com formação adequada à disciplina (eja fundamental, rede estadual) (%)
- `formacao_adequada_eja_fundamental_municipal_percentual`: Docências com formação adequada à disciplina (eja fundamental, rede municipal) (%)
- `formacao_adequada_eja_fundamental_total_percentual`: Docências com formação adequada à disciplina (eja fundamental, rede total) (%)
- `formacao_adequada_eja_medio_estadual_percentual`: Docências com formação adequada à disciplina (eja médio, rede estadual) (%)
- `formacao_adequada_eja_medio_municipal_percentual`: Docências com formação adequada à disciplina (eja médio, rede municipal) (%)
- `formacao_adequada_eja_medio_total_percentual`: Docências com formação adequada à disciplina (eja médio, rede total) (%)
- `formacao_adequada_fundamental_estadual_percentual`: Docências com formação adequada à disciplina (fundamental, rede estadual) (%)
- `formacao_adequada_fundamental_municipal_percentual`: Docências com formação adequada à disciplina (fundamental, rede municipal) (%)
- `formacao_adequada_fundamental_total_percentual`: Docências com formação adequada à disciplina (fundamental, rede total) (%)
- `formacao_adequada_medio_estadual_percentual`: Docências com formação adequada à disciplina (médio, rede estadual) (%)
- `formacao_adequada_medio_municipal_percentual`: Docências com formação adequada à disciplina (médio, rede municipal) (%)
- `formacao_adequada_medio_total_percentual`: Docências com formação adequada à disciplina (médio, rede total) (%)
- `formacao_sem_superior_anos_finais_estadual_percentual`: Docências sem formação superior (anos finais, rede estadual) (%)
- `formacao_sem_superior_anos_finais_municipal_percentual`: Docências sem formação superior (anos finais, rede municipal) (%)
- `formacao_sem_superior_anos_finais_total_percentual`: Docências sem formação superior (anos finais, rede total) (%)
- `formacao_sem_superior_anos_iniciais_estadual_percentual`: Docências sem formação superior (anos iniciais, rede estadual) (%)
- `formacao_sem_superior_anos_iniciais_municipal_percentual`: Docências sem formação superior (anos iniciais, rede municipal) (%)
- `formacao_sem_superior_anos_iniciais_total_percentual`: Docências sem formação superior (anos iniciais, rede total) (%)
- `formacao_sem_superior_educacao_infantil_estadual_percentual`: Docências sem formação superior (educação infantil, rede estadual) (%)
- `formacao_sem_superior_educacao_infantil_municipal_percentual`: Docências sem formação superior (educação infantil, rede municipal) (%)
- `formacao_sem_superior_educacao_infantil_total_percentual`: Docências sem formação superior (educação infantil, rede total) (%)
- `formacao_sem_superior_eja_fundamental_estadual_percentual`: Docências sem formação superior (eja fundamental, rede estadual) (%)
- `formacao_sem_superior_eja_fundamental_municipal_percentual`: Docências sem formação superior (eja fundamental, rede municipal) (%)
- `formacao_sem_superior_eja_fundamental_total_percentual`: Docências sem formação superior (eja fundamental, rede total) (%)
- `formacao_sem_superior_eja_medio_estadual_percentual`: Docências sem formação superior (eja médio, rede estadual) (%)
- `formacao_sem_superior_eja_medio_municipal_percentual`: Docências sem formação superior (eja médio, rede municipal) (%)
- `formacao_sem_superior_eja_medio_total_percentual`: Docências sem formação superior (eja médio, rede total) (%)
- `formacao_sem_superior_fundamental_estadual_percentual`: Docências sem formação superior (fundamental, rede estadual) (%)
- `formacao_sem_superior_fundamental_municipal_percentual`: Docências sem formação superior (fundamental, rede municipal) (%)
- `formacao_sem_superior_fundamental_total_percentual`: Docências sem formação superior (fundamental, rede total) (%)
- `formacao_sem_superior_medio_estadual_percentual`: Docências sem formação superior (médio, rede estadual) (%)
- `formacao_sem_superior_medio_municipal_percentual`: Docências sem formação superior (médio, rede municipal) (%)
- `formacao_sem_superior_medio_total_percentual`: Docências sem formação superior (médio, rede total) (%)
- `vinculo_anos_finais_clt_percentual`: Professores clt na rede municipal (anos finais) (%)
- `vinculo_anos_finais_efetivo_percentual`: Professores efetivo na rede municipal (anos finais) (%)
- `vinculo_anos_finais_temporario_percentual`: Professores temporário na rede municipal (anos finais) (%)
- `vinculo_anos_finais_terceirizado_percentual`: Professores terceirizado na rede municipal (anos finais) (%)
- `vinculo_anos_iniciais_clt_percentual`: Professores clt na rede municipal (anos iniciais) (%)
- `vinculo_anos_iniciais_efetivo_percentual`: Professores efetivo na rede municipal (anos iniciais) (%)
- `vinculo_anos_iniciais_temporario_percentual`: Professores temporário na rede municipal (anos iniciais) (%)
- `vinculo_anos_iniciais_terceirizado_percentual`: Professores terceirizado na rede municipal (anos iniciais) (%)
- `vinculo_basica_clt_percentual`: Professores clt na rede municipal (básica) (%)
- `vinculo_basica_efetivo_percentual`: Professores efetivo na rede municipal (básica) (%)
- `vinculo_basica_temporario_percentual`: Professores temporário na rede municipal (básica) (%)
- `vinculo_basica_terceirizado_percentual`: Professores terceirizado na rede municipal (básica) (%)
- `vinculo_creche_clt_percentual`: Professores clt na rede municipal (creche) (%)
- `vinculo_creche_efetivo_percentual`: Professores efetivo na rede municipal (creche) (%)
- `vinculo_creche_temporario_percentual`: Professores temporário na rede municipal (creche) (%)
- `vinculo_creche_terceirizado_percentual`: Professores terceirizado na rede municipal (creche) (%)
- `vinculo_medio_clt_percentual`: Professores clt na rede municipal (médio) (%)
- `vinculo_medio_efetivo_percentual`: Professores efetivo na rede municipal (médio) (%)
- `vinculo_medio_temporario_percentual`: Professores temporário na rede municipal (médio) (%)
- `vinculo_medio_terceirizado_percentual`: Professores terceirizado na rede municipal (médio) (%)
- `vinculo_pre_escola_clt_percentual`: Professores clt na rede municipal (pré escola) (%)
- `vinculo_pre_escola_efetivo_percentual`: Professores efetivo na rede municipal (pré escola) (%)
- `vinculo_pre_escola_temporario_percentual`: Professores temporário na rede municipal (pré escola) (%)
- `vinculo_pre_escola_terceirizado_percentual`: Professores terceirizado na rede municipal (pré escola) (%)

### Rede e oferta

**Matrículas, escolas e turmas**

- `estabelecimentos_basica_estadual`: Estabelecimentos: básica (estadual) (quantidade)
- `estabelecimentos_basica_federal`: Estabelecimentos: básica (federal) (quantidade)
- `estabelecimentos_basica_municipal`: Estabelecimentos: básica (municipal) (quantidade)
- `estabelecimentos_basica_privada`: Estabelecimentos: básica (privada) (quantidade)
- `estabelecimentos_basica_rural`: Estabelecimentos: básica (rural) (quantidade)
- `estabelecimentos_basica_total`: Estabelecimentos: básica (total) (quantidade)
- `estabelecimentos_creche_estadual`: Estabelecimentos: creche (estadual) (quantidade)
- `estabelecimentos_creche_federal`: Estabelecimentos: creche (federal) (quantidade)
- `estabelecimentos_creche_municipal`: Estabelecimentos: creche (municipal) (quantidade)
- `estabelecimentos_creche_privada`: Estabelecimentos: creche (privada) (quantidade)
- `estabelecimentos_creche_rural`: Estabelecimentos: creche (rural) (quantidade)
- `estabelecimentos_creche_total`: Estabelecimentos: creche (total) (quantidade)
- `estabelecimentos_pre_escola_estadual`: Estabelecimentos: pré escola (estadual) (quantidade)
- `estabelecimentos_pre_escola_federal`: Estabelecimentos: pré escola (federal) (quantidade)
- `estabelecimentos_pre_escola_municipal`: Estabelecimentos: pré escola (municipal) (quantidade)
- `estabelecimentos_pre_escola_privada`: Estabelecimentos: pré escola (privada) (quantidade)
- `estabelecimentos_pre_escola_rural`: Estabelecimentos: pré escola (rural) (quantidade)
- `estabelecimentos_pre_escola_total`: Estabelecimentos: pré escola (total) (quantidade)
- `matriculas_anos_finais_estadual`: Matrículas em anos finais (estadual) (matrículas)
- `matriculas_anos_finais_federal`: Matrículas em anos finais (federal) (matrículas)
- `matriculas_anos_finais_municipal`: Matrículas em anos finais (municipal) (matrículas)
- `matriculas_anos_finais_privada`: Matrículas em anos finais (privada) (matrículas)
- `matriculas_anos_finais_rural`: Matrículas em anos finais (rural) (matrículas)
- `matriculas_anos_finais_total`: Matrículas em anos finais (total) (matrículas)
- `matriculas_anos_iniciais_estadual`: Matrículas em anos iniciais (estadual) (matrículas)
- `matriculas_anos_iniciais_federal`: Matrículas em anos iniciais (federal) (matrículas)
- `matriculas_anos_iniciais_municipal`: Matrículas em anos iniciais (municipal) (matrículas)
- `matriculas_anos_iniciais_privada`: Matrículas em anos iniciais (privada) (matrículas)
- `matriculas_anos_iniciais_rural`: Matrículas em anos iniciais (rural) (matrículas)
- `matriculas_anos_iniciais_total`: Matrículas em anos iniciais (total) (matrículas)
- `matriculas_basica_estadual`: Matrículas em básica (estadual) (matrículas)
- `matriculas_basica_federal`: Matrículas em básica (federal) (matrículas)
- `matriculas_basica_municipal`: Matrículas em básica (municipal) (matrículas)
- `matriculas_basica_privada`: Matrículas em básica (privada) (matrículas)
- `matriculas_basica_rural`: Matrículas em básica (rural) (matrículas)
- `matriculas_basica_total`: Matrículas em básica (total) (matrículas)
- `matriculas_creche_ate_3_anos`: Matrículas na creche de crianças de até 3 anos (todas as redes) (matrículas)
- `matriculas_creche_estadual`: Matrículas em creche (estadual) (matrículas)
- `matriculas_creche_federal`: Matrículas em creche (federal) (matrículas)
- `matriculas_creche_municipal`: Matrículas em creche (municipal) (matrículas)
- `matriculas_creche_privada`: Matrículas em creche (privada) (matrículas)
- `matriculas_creche_rural`: Matrículas em creche (rural) (matrículas)
- `matriculas_creche_total`: Matrículas em creche (total) (matrículas)
- `matriculas_eja_estadual`: Matrículas em eja (estadual) (matrículas)
- `matriculas_eja_federal`: Matrículas em eja (federal) (matrículas)
- `matriculas_eja_municipal`: Matrículas em eja (municipal) (matrículas)
- `matriculas_eja_privada`: Matrículas em eja (privada) (matrículas)
- `matriculas_eja_rural`: Matrículas em eja (rural) (matrículas)
- `matriculas_eja_total`: Matrículas em eja (total) (matrículas)
- `matriculas_especial_classes_comuns_estadual`: Matrículas em especial classes comuns (estadual) (matrículas)
- `matriculas_especial_classes_comuns_federal`: Matrículas em especial classes comuns (federal) (matrículas)
- `matriculas_especial_classes_comuns_municipal`: Matrículas em especial classes comuns (municipal) (matrículas)
- `matriculas_especial_classes_comuns_privada`: Matrículas em especial classes comuns (privada) (matrículas)
- `matriculas_especial_classes_comuns_rural`: Matrículas em especial classes comuns (rural) (matrículas)
- `matriculas_especial_classes_comuns_total`: Matrículas em especial classes comuns (total) (matrículas)
- `matriculas_especial_classes_exclusivas_estadual`: Matrículas em especial classes exclusivas (estadual) (matrículas)
- `matriculas_especial_classes_exclusivas_federal`: Matrículas em especial classes exclusivas (federal) (matrículas)
- `matriculas_especial_classes_exclusivas_municipal`: Matrículas em especial classes exclusivas (municipal) (matrículas)
- `matriculas_especial_classes_exclusivas_privada`: Matrículas em especial classes exclusivas (privada) (matrículas)
- `matriculas_especial_classes_exclusivas_rural`: Matrículas em especial classes exclusivas (rural) (matrículas)
- `matriculas_especial_classes_exclusivas_total`: Matrículas em especial classes exclusivas (total) (matrículas)
- `matriculas_medio_estadual`: Matrículas em médio (estadual) (matrículas)
- `matriculas_medio_federal`: Matrículas em médio (federal) (matrículas)
- `matriculas_medio_municipal`: Matrículas em médio (municipal) (matrículas)
- `matriculas_medio_privada`: Matrículas em médio (privada) (matrículas)
- `matriculas_medio_rural`: Matrículas em médio (rural) (matrículas)
- `matriculas_medio_total`: Matrículas em médio (total) (matrículas)
- `matriculas_pre_escola_4_a_5_anos`: Matrículas na pré-escola de crianças de 4 a 5 anos (todas as redes) (matrículas)
- `matriculas_pre_escola_estadual`: Matrículas em pré escola (estadual) (matrículas)
- `matriculas_pre_escola_federal`: Matrículas em pré escola (federal) (matrículas)
- `matriculas_pre_escola_municipal`: Matrículas em pré escola (municipal) (matrículas)
- `matriculas_pre_escola_privada`: Matrículas em pré escola (privada) (matrículas)
- `matriculas_pre_escola_rural`: Matrículas em pré escola (rural) (matrículas)
- `matriculas_pre_escola_total`: Matrículas em pré escola (total) (matrículas)
- `matriculas_profissional_estadual`: Matrículas em profissional (estadual) (matrículas)
- `matriculas_profissional_federal`: Matrículas em profissional (federal) (matrículas)
- `matriculas_profissional_municipal`: Matrículas em profissional (municipal) (matrículas)
- `matriculas_profissional_privada`: Matrículas em profissional (privada) (matrículas)
- `matriculas_profissional_rural`: Matrículas em profissional (rural) (matrículas)
- `matriculas_profissional_total`: Matrículas em profissional (total) (matrículas)
- `turmas_anos_finais_estadual`: Turmas: anos finais (estadual) (quantidade)
- `turmas_anos_finais_federal`: Turmas: anos finais (federal) (quantidade)
- `turmas_anos_finais_municipal`: Turmas: anos finais (municipal) (quantidade)
- `turmas_anos_finais_privada`: Turmas: anos finais (privada) (quantidade)
- `turmas_anos_finais_rural`: Turmas: anos finais (rural) (quantidade)
- `turmas_anos_finais_total`: Turmas: anos finais (total) (quantidade)
- `turmas_anos_iniciais_estadual`: Turmas: anos iniciais (estadual) (quantidade)
- `turmas_anos_iniciais_federal`: Turmas: anos iniciais (federal) (quantidade)
- `turmas_anos_iniciais_municipal`: Turmas: anos iniciais (municipal) (quantidade)
- `turmas_anos_iniciais_privada`: Turmas: anos iniciais (privada) (quantidade)
- `turmas_anos_iniciais_rural`: Turmas: anos iniciais (rural) (quantidade)
- `turmas_anos_iniciais_total`: Turmas: anos iniciais (total) (quantidade)
- `turmas_basica_estadual`: Turmas: básica (estadual) (quantidade)
- `turmas_basica_federal`: Turmas: básica (federal) (quantidade)
- `turmas_basica_municipal`: Turmas: básica (municipal) (quantidade)
- `turmas_basica_privada`: Turmas: básica (privada) (quantidade)
- `turmas_basica_rural`: Turmas: básica (rural) (quantidade)
- `turmas_basica_total`: Turmas: básica (total) (quantidade)
- `turmas_creche_estadual`: Turmas: creche (estadual) (quantidade)
- `turmas_creche_federal`: Turmas: creche (federal) (quantidade)
- `turmas_creche_municipal`: Turmas: creche (municipal) (quantidade)
- `turmas_creche_privada`: Turmas: creche (privada) (quantidade)
- `turmas_creche_rural`: Turmas: creche (rural) (quantidade)
- `turmas_creche_total`: Turmas: creche (total) (quantidade)
- `turmas_eja_estadual`: Turmas: eja (estadual) (quantidade)
- `turmas_eja_federal`: Turmas: eja (federal) (quantidade)
- `turmas_eja_municipal`: Turmas: eja (municipal) (quantidade)
- `turmas_eja_privada`: Turmas: eja (privada) (quantidade)
- `turmas_eja_rural`: Turmas: eja (rural) (quantidade)
- `turmas_eja_total`: Turmas: eja (total) (quantidade)
- `turmas_medio_estadual`: Turmas: médio (estadual) (quantidade)
- `turmas_medio_federal`: Turmas: médio (federal) (quantidade)
- `turmas_medio_municipal`: Turmas: médio (municipal) (quantidade)
- `turmas_medio_privada`: Turmas: médio (privada) (quantidade)
- `turmas_medio_rural`: Turmas: médio (rural) (quantidade)
- `turmas_medio_total`: Turmas: médio (total) (quantidade)
- `turmas_pre_escola_estadual`: Turmas: pré escola (estadual) (quantidade)
- `turmas_pre_escola_federal`: Turmas: pré escola (federal) (quantidade)
- `turmas_pre_escola_municipal`: Turmas: pré escola (municipal) (quantidade)
- `turmas_pre_escola_privada`: Turmas: pré escola (privada) (quantidade)
- `turmas_pre_escola_rural`: Turmas: pré escola (rural) (quantidade)
- `turmas_pre_escola_total`: Turmas: pré escola (total) (quantidade)

**Tempo integral**

- `estabelecimentos_tempo_integral_ate_5_estadual`: Escolas da educação básica por faixa de matrículas em tempo integral (até 5, rede estadual) (escolas)
- `estabelecimentos_tempo_integral_ate_5_federal`: Escolas da educação básica por faixa de matrículas em tempo integral (até 5, rede federal) (escolas)
- `estabelecimentos_tempo_integral_ate_5_municipal`: Escolas da educação básica por faixa de matrículas em tempo integral (até 5, rede municipal) (escolas)
- `estabelecimentos_tempo_integral_ate_5_privada`: Escolas da educação básica por faixa de matrículas em tempo integral (até 5, rede privada) (escolas)
- `estabelecimentos_tempo_integral_ate_5_total`: Escolas da educação básica por faixa de matrículas em tempo integral (até 5, rede total) (escolas)
- `estabelecimentos_tempo_integral_mais_20_ate_50_estadual`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 20 até 50, rede estadual) (escolas)
- `estabelecimentos_tempo_integral_mais_20_ate_50_federal`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 20 até 50, rede federal) (escolas)
- `estabelecimentos_tempo_integral_mais_20_ate_50_municipal`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 20 até 50, rede municipal) (escolas)
- `estabelecimentos_tempo_integral_mais_20_ate_50_privada`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 20 até 50, rede privada) (escolas)
- `estabelecimentos_tempo_integral_mais_20_ate_50_total`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 20 até 50, rede total) (escolas)
- `estabelecimentos_tempo_integral_mais_50_ate_70_estadual`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 50 até 70, rede estadual) (escolas)
- `estabelecimentos_tempo_integral_mais_50_ate_70_federal`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 50 até 70, rede federal) (escolas)
- `estabelecimentos_tempo_integral_mais_50_ate_70_municipal`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 50 até 70, rede municipal) (escolas)
- `estabelecimentos_tempo_integral_mais_50_ate_70_privada`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 50 até 70, rede privada) (escolas)
- `estabelecimentos_tempo_integral_mais_50_ate_70_total`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 50 até 70, rede total) (escolas)
- `estabelecimentos_tempo_integral_mais_5_ate_20_estadual`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 5 até 20, rede estadual) (escolas)
- `estabelecimentos_tempo_integral_mais_5_ate_20_federal`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 5 até 20, rede federal) (escolas)
- `estabelecimentos_tempo_integral_mais_5_ate_20_municipal`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 5 até 20, rede municipal) (escolas)
- `estabelecimentos_tempo_integral_mais_5_ate_20_privada`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 5 até 20, rede privada) (escolas)
- `estabelecimentos_tempo_integral_mais_5_ate_20_total`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 5 até 20, rede total) (escolas)
- `estabelecimentos_tempo_integral_mais_70_estadual`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 70, rede estadual) (escolas)
- `estabelecimentos_tempo_integral_mais_70_federal`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 70, rede federal) (escolas)
- `estabelecimentos_tempo_integral_mais_70_municipal`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 70, rede municipal) (escolas)
- `estabelecimentos_tempo_integral_mais_70_privada`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 70, rede privada) (escolas)
- `estabelecimentos_tempo_integral_mais_70_total`: Escolas da educação básica por faixa de matrículas em tempo integral (mais 70, rede total) (escolas)
- `estabelecimentos_tempo_integral_nenhuma_estadual`: Escolas da educação básica por faixa de matrículas em tempo integral (nenhuma, rede estadual) (escolas)
- `estabelecimentos_tempo_integral_nenhuma_federal`: Escolas da educação básica por faixa de matrículas em tempo integral (nenhuma, rede federal) (escolas)
- `estabelecimentos_tempo_integral_nenhuma_municipal`: Escolas da educação básica por faixa de matrículas em tempo integral (nenhuma, rede municipal) (escolas)
- `estabelecimentos_tempo_integral_nenhuma_privada`: Escolas da educação básica por faixa de matrículas em tempo integral (nenhuma, rede privada) (escolas)
- `estabelecimentos_tempo_integral_nenhuma_total`: Escolas da educação básica por faixa de matrículas em tempo integral (nenhuma, rede total) (escolas)
- `matriculas_tempo_integral_anos_finais_estadual`: Matrículas em tempo integral (anos finais, rede estadual) (matrículas)
- `matriculas_tempo_integral_anos_finais_estadual_percentual`: Matrículas em tempo integral sobre o total (anos finais, rede estadual) (%)
- `matriculas_tempo_integral_anos_finais_federal`: Matrículas em tempo integral (anos finais, rede federal) (matrículas)
- `matriculas_tempo_integral_anos_finais_federal_percentual`: Matrículas em tempo integral sobre o total (anos finais, rede federal) (%)
- `matriculas_tempo_integral_anos_finais_municipal`: Matrículas em tempo integral (anos finais, rede municipal) (matrículas)
- `matriculas_tempo_integral_anos_finais_municipal_percentual`: Matrículas em tempo integral sobre o total (anos finais, rede municipal) (%)
- `matriculas_tempo_integral_anos_finais_privada`: Matrículas em tempo integral (anos finais, rede privada) (matrículas)
- `matriculas_tempo_integral_anos_finais_privada_percentual`: Matrículas em tempo integral sobre o total (anos finais, rede privada) (%)
- `matriculas_tempo_integral_anos_finais_total`: Matrículas em tempo integral (anos finais, rede total) (matrículas)
- `matriculas_tempo_integral_anos_finais_total_percentual`: Matrículas em tempo integral sobre o total (anos finais, rede total) (%)
- `matriculas_tempo_integral_anos_iniciais_estadual`: Matrículas em tempo integral (anos iniciais, rede estadual) (matrículas)
- `matriculas_tempo_integral_anos_iniciais_estadual_percentual`: Matrículas em tempo integral sobre o total (anos iniciais, rede estadual) (%)
- `matriculas_tempo_integral_anos_iniciais_federal`: Matrículas em tempo integral (anos iniciais, rede federal) (matrículas)
- `matriculas_tempo_integral_anos_iniciais_federal_percentual`: Matrículas em tempo integral sobre o total (anos iniciais, rede federal) (%)
- `matriculas_tempo_integral_anos_iniciais_municipal`: Matrículas em tempo integral (anos iniciais, rede municipal) (matrículas)
- `matriculas_tempo_integral_anos_iniciais_municipal_percentual`: Matrículas em tempo integral sobre o total (anos iniciais, rede municipal) (%)
- `matriculas_tempo_integral_anos_iniciais_privada`: Matrículas em tempo integral (anos iniciais, rede privada) (matrículas)
- `matriculas_tempo_integral_anos_iniciais_privada_percentual`: Matrículas em tempo integral sobre o total (anos iniciais, rede privada) (%)
- `matriculas_tempo_integral_anos_iniciais_total`: Matrículas em tempo integral (anos iniciais, rede total) (matrículas)
- `matriculas_tempo_integral_anos_iniciais_total_percentual`: Matrículas em tempo integral sobre o total (anos iniciais, rede total) (%)
- `matriculas_tempo_integral_creche_estadual`: Matrículas em tempo integral (creche, rede estadual) (matrículas)
- `matriculas_tempo_integral_creche_estadual_percentual`: Matrículas em tempo integral sobre o total (creche, rede estadual) (%)
- `matriculas_tempo_integral_creche_federal`: Matrículas em tempo integral (creche, rede federal) (matrículas)
- `matriculas_tempo_integral_creche_federal_percentual`: Matrículas em tempo integral sobre o total (creche, rede federal) (%)
- `matriculas_tempo_integral_creche_municipal`: Matrículas em tempo integral (creche, rede municipal) (matrículas)
- `matriculas_tempo_integral_creche_municipal_percentual`: Matrículas em tempo integral sobre o total (creche, rede municipal) (%)
- `matriculas_tempo_integral_creche_privada`: Matrículas em tempo integral (creche, rede privada) (matrículas)
- `matriculas_tempo_integral_creche_privada_percentual`: Matrículas em tempo integral sobre o total (creche, rede privada) (%)
- `matriculas_tempo_integral_creche_total`: Matrículas em tempo integral (creche, rede total) (matrículas)
- `matriculas_tempo_integral_creche_total_percentual`: Matrículas em tempo integral sobre o total (creche, rede total) (%)
- `matriculas_tempo_integral_medio_estadual`: Matrículas em tempo integral (médio, rede estadual) (matrículas)
- `matriculas_tempo_integral_medio_estadual_percentual`: Matrículas em tempo integral sobre o total (médio, rede estadual) (%)
- `matriculas_tempo_integral_medio_federal`: Matrículas em tempo integral (médio, rede federal) (matrículas)
- `matriculas_tempo_integral_medio_federal_percentual`: Matrículas em tempo integral sobre o total (médio, rede federal) (%)
- `matriculas_tempo_integral_medio_municipal`: Matrículas em tempo integral (médio, rede municipal) (matrículas)
- `matriculas_tempo_integral_medio_municipal_percentual`: Matrículas em tempo integral sobre o total (médio, rede municipal) (%)
- `matriculas_tempo_integral_medio_privada`: Matrículas em tempo integral (médio, rede privada) (matrículas)
- `matriculas_tempo_integral_medio_privada_percentual`: Matrículas em tempo integral sobre o total (médio, rede privada) (%)
- `matriculas_tempo_integral_medio_total`: Matrículas em tempo integral (médio, rede total) (matrículas)
- `matriculas_tempo_integral_medio_total_percentual`: Matrículas em tempo integral sobre o total (médio, rede total) (%)
- `matriculas_tempo_integral_pre_escola_estadual`: Matrículas em tempo integral (pré escola, rede estadual) (matrículas)
- `matriculas_tempo_integral_pre_escola_estadual_percentual`: Matrículas em tempo integral sobre o total (pré escola, rede estadual) (%)
- `matriculas_tempo_integral_pre_escola_federal`: Matrículas em tempo integral (pré escola, rede federal) (matrículas)
- `matriculas_tempo_integral_pre_escola_federal_percentual`: Matrículas em tempo integral sobre o total (pré escola, rede federal) (%)
- `matriculas_tempo_integral_pre_escola_municipal`: Matrículas em tempo integral (pré escola, rede municipal) (matrículas)
- `matriculas_tempo_integral_pre_escola_municipal_percentual`: Matrículas em tempo integral sobre o total (pré escola, rede municipal) (%)
- `matriculas_tempo_integral_pre_escola_privada`: Matrículas em tempo integral (pré escola, rede privada) (matrículas)
- `matriculas_tempo_integral_pre_escola_privada_percentual`: Matrículas em tempo integral sobre o total (pré escola, rede privada) (%)
- `matriculas_tempo_integral_pre_escola_total`: Matrículas em tempo integral (pré escola, rede total) (matrículas)
- `matriculas_tempo_integral_pre_escola_total_percentual`: Matrículas em tempo integral sobre o total (pré escola, rede total) (%)
