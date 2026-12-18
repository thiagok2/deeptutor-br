# Dicionário do contexto municipal

Gerado por `publicar.py`. Não editar à mão. Vazio quer dizer sem dado, nunca zero.

## Tabelas

- **contexto_municipio**: Um valor por município, ano e indicador (lista acima).
- **saeb_do_municipio**: Média e percentual de alunos em cada nível (niveis[1] é o nível 0), por rede, série e componente. Níveis baixos não têm o mesmo corte no 5º, 9º e médio.
- **rendimento_da_instituicao**: Aprovação, reprovação e abandono (%) por escola e etapa. 2020 e 2021 são afetados pela pandemia.
- **indicadores_de_contexto_da_instituicao**: Horas de aula por dia, alunos por turma, % de professores com curso superior e % com esforço docente alto (níveis 4 a 6). Alunos por turma do Inep difere do calculado na tela.
- **rede_municipio**: Respostas do secretário sobre a rede (texto da pergunta em rede_municipio_pergunta). Autodeclarado; nem todo município respondeu.
- **perfil_secretario**: Sexo, formação e experiência dos secretários, somados por UF e Brasil. Só agregado; percentual sobre quem respondeu.

## Indicadores de `contexto_municipio`

| Indicador | Nome | Unidade | Fonte | Anos | Como se calcula | Cuidado |
|---|---|---|---|---|---|---|
| `alfabetizacao_alunos_percentual` | Crianças alfabetizadas no 2º ano (rede municipal) | % | Inep, Criança Alfabetizada | 2023 a 2025 | Inep, Criança Alfabetizada: alunos acima de 743 pontos na escala do Saeb. | 2023 com duas casas; 2024 e 2025 só inteiros. Sem valor quando o Inep não divulga (poucos alunos). |
| `alfabetizacao_branca` | Alfabetização de 15 anos ou mais (branca) | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `alfabetizacao_indigena` | Alfabetização de 15 anos ou mais (indígena) | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `alfabetizacao_meta_percentual` | Meta de crianças alfabetizadas no ano | % | Inep, Criança Alfabetizada | 2024 a 2030 | Meta do município para o ano do ano_referencia, de 2024 a 2030. | Calculada pelo Inep a partir do resultado de 2023. |
| `alfabetizacao_nivel` | Nível Criança Alfabetizada | 0 a 5 | Inep, Criança Alfabetizada | 2023 a 2025 | 0 = até 40% alfabetizados; 1 = 40 a 50; 2 = 50 a 60; 3 = 60 a 70; 4 = 70 a 80; 5 = mais de 80. |  |
| `alfabetizacao_parda` | Alfabetização de 15 anos ou mais (parda) | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `alfabetizacao_participacao_percentual` | Participação na avaliação de alfabetização | % | Inep, Criança Alfabetizada | 2023 a 2025 | Alunos avaliados em Língua Portuguesa. | Só 2023 e 2025. |
| `alfabetizacao_preta` | Alfabetização de 15 anos ou mais (preta) | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `alfabetizacao_total` | Alfabetização de 15 anos ou mais (total) | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `aplicacao_mde_percentual` | Receita de impostos aplicada em ensino (mínimo 25%) | % | FNDE, SIOPE | 2024 | SIOPE. | Declarado pelo próprio município. |
| `area_km2` | Área do município | km² | IBGE | 2022 | IBGE. |  |
| `autismo_percentual` | População com diagnóstico de autismo | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `bolsa_familia_frequencia_acompanhada_percentual` | Crianças do Bolsa Família com frequência escolar acompanhada | % | MDS, dados de programas sociais por município | 2019 a 2026 | MDS. | Mede o acompanhamento feito, não a frequência. Sem dado em 2021 e 2022. |
| `bolsa_familia_pessoas_7_a_17` | Pessoas de 7 a 17 anos no Bolsa Família | pessoas | MDS, dados de programas sociais por município | 2023 a 2026 | MDS. | Foto de um mês (dezembro; no ano corrente, o último completo). Mudanças de regra do programa afetam a série. |
| `bpc_beneficiarios` | Beneficiários do BPC | pessoas | MDS, dados de programas sociais por município | 2019 a 2026 | MDS. | Foto de um mês (dezembro; no ano corrente, o último completo). Mudanças de regra do programa afetam a série. |
| `bpc_beneficiarios_deficiencia` | Beneficiários do BPC com deficiência | pessoas | MDS, dados de programas sociais por município | 2019 a 2026 | MDS. | Foto de um mês (dezembro; no ano corrente, o último completo). Mudanças de regra do programa afetam a série. |
| `bpc_beneficiarios_percentual_populacao` | Bpc beneficiarios em relação à população | % | EduTrilha: MDS e Censo 2022 | 2019 a 2026 | ÷ população do Censo 2022. | A população é fixa em 2022 em todos os anos. |
| `bpc_valor_mes` | Valor pago de BPC no mês | R$ | MDS, dados de programas sociais por município | 2019 a 2026 | MDS. | R$ do próprio ano, sem correção pela inflação. |
| `cadunico_familias` | Famílias no Cadastro Único | quantidade | MDS, dados de programas sociais por município | 2019 a 2026 | MDS. | Foto de um mês (dezembro; no ano corrente, o último completo). Mudanças de regra do programa afetam a série. |
| `cadunico_familias_ate_meio_salario` | Famílias no Cadastro Único (até meio salário) | famílias | MDS, dados de programas sociais por município | 2019 a 2026 | MDS. | Foto de um mês (dezembro; no ano corrente, o último completo). Mudanças de regra do programa afetam a série. As faixas de renda mudam com a regra. |
| `cadunico_familias_pobreza` | Famílias no Cadastro Único (pobreza) | famílias | MDS, dados de programas sociais por município | 2019 a 2026 | MDS. | Foto de um mês (dezembro; no ano corrente, o último completo). Mudanças de regra do programa afetam a série. As faixas de renda mudam com a regra. |
| `cadunico_pessoas` | Pessoas no Cadastro Único | quantidade | MDS, dados de programas sociais por município | 2019 a 2026 | MDS. | Foto de um mês (dezembro; no ano corrente, o último completo). Mudanças de regra do programa afetam a série. |
| `cadunico_pessoas_percentual_populacao` | Cadunico pessoas em relação à população | % | EduTrilha: MDS e Censo 2022 | 2019 a 2026 | ÷ população do Censo 2022. | A população é fixa em 2022 em todos os anos. |
| `densidade` | Densidade demográfica | habitantes por km² | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `deslocamento_trabalho_ate_cinco_minutos` | Ida ao trabalho: até cinco minutos | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. Soma um pouco menos de 100. |
| `deslocamento_trabalho_de_seis_minutos_ate_quinze_minutos` | Ida ao trabalho: de seis minutos até quinze minutos | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. Soma um pouco menos de 100. |
| `deslocamento_trabalho_mais_de_duas_horas_ate_quatro_horas` | Ida ao trabalho: mais de duas horas até quatro horas | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. Soma um pouco menos de 100. |
| `deslocamento_trabalho_mais_de_meia_hora_ate_uma_hora` | Ida ao trabalho: mais de meia hora até uma hora | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. Soma um pouco menos de 100. |
| `deslocamento_trabalho_mais_de_quatro_horas` | Ida ao trabalho: mais de quatro horas | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. Soma um pouco menos de 100. |
| `deslocamento_trabalho_mais_de_quinze_minutos_ate_meia_hora` | Ida ao trabalho: mais de quinze minutos até meia hora | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. Soma um pouco menos de 100. |
| `deslocamento_trabalho_mais_de_uma_hora_ate_duas_horas` | Ida ao trabalho: mais de uma hora até duas horas | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. Soma um pouco menos de 100. |
| `despesa_assistencia_empenhada` | Despesa em assistência (empenhada) | R$ | Tesouro Nacional, Siconfi | 2019 a 2025 | Siconfi, DCA anexo I-E, sem intraorçamentárias. | Declarado pelo próprio município. R$ do próprio ano, sem correção pela inflação. |
| `despesa_assistencia_liquidada` | Despesa em assistência (liquidada) | R$ | Tesouro Nacional, Siconfi | 2019 a 2025 | Siconfi, DCA anexo I-E, sem intraorçamentárias. | Declarado pelo próprio município. R$ do próprio ano, sem correção pela inflação. |
| `despesa_educacao_empenhada` | Despesa em educação (empenhada) | R$ | Tesouro Nacional, Siconfi | 2019 a 2025 | Siconfi, DCA anexo I-E, sem intraorçamentárias. | Declarado pelo próprio município. R$ do próprio ano, sem correção pela inflação. |
| `despesa_educacao_liquidada` | Despesa em educação (liquidada) | R$ | Tesouro Nacional, Siconfi | 2019 a 2025 | Siconfi, DCA anexo I-E, sem intraorçamentárias. | Declarado pelo próprio município. R$ do próprio ano, sem correção pela inflação. |
| `despesa_saude_empenhada` | Despesa em saúde (empenhada) | R$ | Tesouro Nacional, Siconfi | 2019 a 2025 | Siconfi, DCA anexo I-E, sem intraorçamentárias. | Declarado pelo próprio município. R$ do próprio ano, sem correção pela inflação. |
| `despesa_saude_liquidada` | Despesa em saúde (liquidada) | R$ | Tesouro Nacional, Siconfi | 2019 a 2025 | Siconfi, DCA anexo I-E, sem intraorçamentárias. | Declarado pelo próprio município. R$ do próprio ano, sem correção pela inflação. |
| `domicilios_agua_canalizada_ate_dentro_da_casa_apartamento_ou_habitacao` | Domicílios: água canalizada até dentro da casa apartamento ou habitação | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `domicilios_agua_canalizada_mas_apenas_no_terreno` | Domicílios: água canalizada mas apenas no terreno | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `domicilios_agua_sem_agua_canalizada` | Domicílios: água sem água canalizada | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `domicilios_com_internet` | Domicílios: com internet | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `domicilios_com_maquina_de_lavar` | Domicílios: com máquina de lavar | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `domicilios_conjuge_domicilio_com_responsavel_e_conjuge_de_mesmo_sexo` | Domicílios: cônjuge domicílio com responsável e cônjuge de mesmo sexo | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `domicilios_conjuge_domicilio_com_responsavel_e_conjuge_de_sexo_diferente` | Domicílios: cônjuge domicílio com responsável e cônjuge de sexo diferente | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `domicilios_conjuge_domicilio_sem_conjuge` | Domicílios: cônjuge domicílio sem cônjuge | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `domicilios_esgoto_fossa_rudimentar_ou_buraco` | Domicílios: esgoto fossa rudimentar ou buraco | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `domicilios_esgoto_rede_geral_rede_pluvial_ou_fossa_ligada_a_rede` | Domicílios: esgoto rede geral rede pluvial ou fossa ligada a rede | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `domicilios_esgoto_rio_lago_corrego_ou_mar` | Domicílios: esgoto rio lago córrego ou mar | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `domicilios_esgoto_vala` | Domicílios: esgoto vala | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `domicilios_lixo_coletado` | Domicílios: lixo coletado | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `domicilios_sem_banheiro` | Domicílios: sem banheiro | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `favelas` | Favelas e comunidades urbanas | quantidade | IBGE | 2022 | IBGE, Censo 2022. | Sem linha = nenhuma. |
| `frequencia_escolar_0_a_3_anos` | Frequência à escola, 0 a 3 anos | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `frequencia_escolar_15_a_17_anos` | Frequência à escola, 15 a 17 anos | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `frequencia_escolar_4_a_5_anos` | Frequência à escola, 4 a 5 anos | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `frequencia_escolar_6_a_14_anos` | Frequência à escola, 6 a 14 anos | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `fundeb_remuneracao_percentual` | Fundeb usado em remuneração (mínimo 70%) | % | FNDE, SIOPE | 2024 | SIOPE. | Declarado pelo próprio município. |
| `gasto_aluno_siope_basica` | Investimento por aluno publicado pelo SIOPE (básica) | R$ por aluno | FNDE, SIOPE | 2024 | Como o FNDE publica. | Não comparar municípios: despesa de administração geral parece entrar na conta. R$ do próprio ano, sem correção pela inflação. |
| `gasto_aluno_siope_fundamental` | Investimento por aluno publicado pelo SIOPE (fundamental) | R$ por aluno | FNDE, SIOPE | 2024 | Como o FNDE publica. | Não comparar municípios: despesa de administração geral parece entrar na conta. R$ do próprio ano, sem correção pela inflação. |
| `gasto_aluno_tesouro_empenhado` | Gasto em educação por aluno (empenhado) | R$ por aluno | EduTrilha: Siconfi e Censo Escolar | 2019 a 2025 | Despesa da função Educação, sem intraorçamentárias, ÷ matrículas da rede municipal no Censo. | Declarado pelo próprio município. R$ do próprio ano, sem correção pela inflação. |
| `gasto_aluno_tesouro_liquidado` | Gasto em educação por aluno (liquidado) | R$ por aluno | EduTrilha: Siconfi e Censo Escolar | 2019 a 2025 | Despesa da função Educação, sem intraorçamentárias, ÷ matrículas da rede municipal no Censo. | Declarado pelo próprio município. R$ do próprio ano, sem correção pela inflação. |
| `gasto_aluno_tesouro_valor_estranho` | Gasto por aluno fora do esperado | 0 ou 1 | EduTrilha: Siconfi e Censo Escolar | 2019 a 2025 | 1 quando o liquidado está abaixo da metade ou acima do dobro da mediana do estado. | Sinal para conferir, não é erro. |
| `gasto_professor_por_aluno_siope` | Despesa com professores por aluno | R$ por aluno | FNDE, SIOPE | 2024 | Como o FNDE publica. | Declarado pelo próprio município. R$ do próprio ano, sem correção pela inflação. |
| `instrucao_25_mais_fundamental_completo_e_medio_incompleto_percentual` | Adultos de 25 anos ou mais: fundamental completo e médio incompleto | % | IBGE | 2022 | Contagem ÷ total de 25 anos ou mais. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `instrucao_25_mais_medio_completo_e_superior_incompleto_percentual` | Adultos de 25 anos ou mais: médio completo e superior incompleto | % | IBGE | 2022 | Contagem ÷ total de 25 anos ou mais. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `instrucao_25_mais_sem_instrucao_e_fundamental_incompleto_percentual` | Adultos de 25 anos ou mais: sem instrução e fundamental incompleto | % | IBGE | 2022 | Contagem ÷ total de 25 anos ou mais. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `instrucao_25_mais_superior_completo_percentual` | Adultos de 25 anos ou mais: superior completo | % | IBGE | 2022 | Contagem ÷ total de 25 anos ou mais. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `moradores_por_domicilio` | Moradores por domicílio | pessoas | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `pib_mil_reais` | PIB do município | mil R$ | IBGE | 2019 a 2023 | IBGE. | R$ do próprio ano, sem correção pela inflação. Em milhares. |
| `populacao` | População | habitantes | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `populacao_2_mais_pessoa_com_deficiencia_percentual` | Pessoa com deficiência (2 anos ou mais) | % | IBGE | 2022 | Contagem ÷ população de 2 anos ou mais. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `populacao_idade_0_a_4_anos` | População de 0 a 4 anos | habitantes | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `populacao_idade_10_a_14_anos` | População de 10 a 14 anos | habitantes | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `populacao_idade_15_a_19_anos` | População de 15 a 19 anos | habitantes | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `populacao_idade_5_a_9_anos` | População de 5 a 9 anos | habitantes | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `populacao_percentual_amarela` | População amarela | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `populacao_percentual_branca` | População branca | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `populacao_percentual_indigena` | População indígena | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `populacao_percentual_parda` | População parda | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `populacao_percentual_preta` | População preta | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `populacao_percentual_rural` | População rural | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `populacao_percentual_urbana` | População urbana | % | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `renda_domiciliar_per_capita_media_branca` | Renda por pessoa do domicílio, média (branca) | R$ | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `renda_domiciliar_per_capita_media_parda` | Renda por pessoa do domicílio, média (parda) | R$ | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `renda_domiciliar_per_capita_media_preta` | Renda por pessoa do domicílio, média (preta) | R$ | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `renda_domiciliar_per_capita_media_total` | Renda por pessoa do domicílio, média (total) | R$ | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `renda_domiciliar_per_capita_mediana_branca` | Renda por pessoa do domicílio, mediana (branca) | R$ | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `renda_domiciliar_per_capita_mediana_parda` | Renda por pessoa do domicílio, mediana (parda) | R$ | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `renda_domiciliar_per_capita_mediana_preta` | Renda por pessoa do domicílio, mediana (preta) | R$ | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `renda_domiciliar_per_capita_mediana_total` | Renda por pessoa do domicílio, mediana (total) | R$ | IBGE | 2022 | IBGE, Censo 2022. | Censo 2022: retrato de um momento, não explica mudança ao longo dos anos. |
| `transferencia_renda_familias` | Famílias no Bolsa Família ou Auxílio Brasil | famílias | MDS, dados de programas sociais por município | 2019 a 2026 | MDS. | Foto de um mês (dezembro; no ano corrente, o último completo). Mudanças de regra do programa afetam a série. |
| `transferencia_renda_familias_por_100_habitantes` | Famílias em transferência de renda por 100 habitantes | famílias | EduTrilha: MDS e Censo 2022 | 2019 a 2026 | ÷ população do Censo 2022. | A população é fixa em 2022 em todos os anos. |
| `transferencia_renda_valor_medio` | Valor médio do Bolsa Família ou Auxílio Brasil | R$ por família | MDS, dados de programas sociais por município | 2019 a 2026 | MDS. | 2020 é distorcido pelo Auxílio Emergencial; não usar. R$ do próprio ano, sem correção pela inflação. |
| `vaar_curriculo_bncc` | Currículo alinhado à BNCC | 0 ou 1 | FNDE, VAAR do Fundeb | 2027 | Condicionalidade V do VAAR. |  |
| `vaar_gestor_por_criterio` | Diretor escolhido por critério de mérito ou consulta | 0 ou 1 | FNDE, VAAR do Fundeb | 2027 | Condicionalidade I do VAAR. |  |
| `vaar_habilitado` | Habilitado a receber o VAAR | 0 ou 1 | FNDE, VAAR do Fundeb | 2027 | Portaria do FNDE (ciclo do ano). |  |
| `vaar_reducao_desigualdade` | Reduziu desigualdades de aprendizagem | 0 ou 1 | FNDE, VAAR do Fundeb | 2027 | Condicionalidade III do VAAR. |  |
| `vaar_saeb_80` | Atingiu 80% de participação no Saeb | 0 ou 1 | FNDE, VAAR do Fundeb | 2027 | Condicionalidade II do VAAR; usa o Saeb 2025. | É sim ou não; o percentual de participação não é publicado. |
| `vaar_valor` | Complementação VAAR do Fundeb, valor apurado | R$ | FNDE, VAAR do Fundeb em reais | 2023 a 2025 | FNDE, acerto do ano. | Sem linha = não teve VAAR no ano. R$ do próprio ano, sem correção pela inflação. |
| `vaar_valor_previsto` | Complementação VAAR do Fundeb, previsto | R$ | FNDE, VAAR do Fundeb em reais | 2026 | FNDE, cronograma do ano. | Previsão, muda no acerto. R$ do próprio ano, sem correção pela inflação. |
| `vinculo_anos_finais_clt_percentual` | Professores clt na rede municipal (anos finais) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_anos_finais_efetivo_percentual` | Professores efetivo na rede municipal (anos finais) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_anos_finais_temporario_percentual` | Professores temporário na rede municipal (anos finais) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_anos_finais_terceirizado_percentual` | Professores terceirizado na rede municipal (anos finais) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_anos_iniciais_clt_percentual` | Professores clt na rede municipal (anos iniciais) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_anos_iniciais_efetivo_percentual` | Professores efetivo na rede municipal (anos iniciais) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_anos_iniciais_temporario_percentual` | Professores temporário na rede municipal (anos iniciais) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_anos_iniciais_terceirizado_percentual` | Professores terceirizado na rede municipal (anos iniciais) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_basica_clt_percentual` | Professores clt na rede municipal (básica) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_basica_efetivo_percentual` | Professores efetivo na rede municipal (básica) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_basica_temporario_percentual` | Professores temporário na rede municipal (básica) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_basica_terceirizado_percentual` | Professores terceirizado na rede municipal (básica) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_creche_clt_percentual` | Professores clt na rede municipal (creche) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_creche_efetivo_percentual` | Professores efetivo na rede municipal (creche) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_creche_temporario_percentual` | Professores temporário na rede municipal (creche) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_creche_terceirizado_percentual` | Professores terceirizado na rede municipal (creche) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_medio_clt_percentual` | Professores clt na rede municipal (médio) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_medio_efetivo_percentual` | Professores efetivo na rede municipal (médio) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_medio_temporario_percentual` | Professores temporário na rede municipal (médio) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_medio_terceirizado_percentual` | Professores terceirizado na rede municipal (médio) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_pre_escola_clt_percentual` | Professores clt na rede municipal (pré escola) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_pre_escola_efetivo_percentual` | Professores efetivo na rede municipal (pré escola) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_pre_escola_temporario_percentual` | Professores temporário na rede municipal (pré escola) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |
| `vinculo_pre_escola_terceirizado_percentual` | Professores terceirizado na rede municipal (pré escola) | % | Inep, Sinopse Estatística da Educação Básica | 2024 | Vínculos do tipo ÷ soma dos vínculos (Sinopse do Censo). | Um professor pode ter mais de um vínculo. |

## Cobertura

| Tabela | Ano | Municípios, escolas ou locais | Linhas |
|---|---|---|---|
| contexto_municipio | 2019 | 5570 | 78802 |
| contexto_municipio | 2020 | 5570 | 78862 |
| contexto_municipio | 2021 | 5570 | 73291 |
| contexto_municipio | 2022 | 5570 | 402604 |
| contexto_municipio | 2023 | 5570 | 102429 |
| contexto_municipio | 2024 | 5571 | 199513 |
| contexto_municipio | 2025 | 5571 | 103711 |
| contexto_municipio | 2026 | 5571 | 86524 |
| contexto_municipio | 2027 | 5569 | 33363 |
| contexto_municipio | 2028 | 5518 | 5518 |
| contexto_municipio | 2029 | 5518 | 5518 |
| contexto_municipio | 2030 | 5518 | 5518 |
| saeb_do_municipio | 2019 | 5559 | 69442 |
| saeb_do_municipio | 2021 | 5459 | 60084 |
| saeb_do_municipio | 2023 | 5556 | 69780 |
| saeb_do_municipio | 2025 | 5569 | 71494 |
| rendimento_da_instituicao | 2019 | 2500 | 2500 |
| rendimento_da_instituicao | 2020 | 2442 | 2442 |
| rendimento_da_instituicao | 2021 | 2380 | 2380 |
| rendimento_da_instituicao | 2022 | 2334 | 2334 |
| rendimento_da_instituicao | 2023 | 2281 | 2281 |
| rendimento_da_instituicao | 2024 | 2294 | 2294 |
| rendimento_da_instituicao | 2025 | 126684 | 126684 |
| indicadores_de_contexto_da_instituicao | 2023 | 2865 | 2865 |
| indicadores_de_contexto_da_instituicao | 2025 | 176426 | 176426 |
| rede_municipio | 2023 | 4998 | 232474 |
| perfil_secretario | 2023 | 27 | 2141 |
