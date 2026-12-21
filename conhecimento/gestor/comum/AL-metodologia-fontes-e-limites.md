# Alagoas (Maceió, Murici, Palmeira dos Índios e rede estadual): metodologia, fontes, limites e pendências

Uso: para pesquisadores, auditores e gestores que precisam citar, reproduzir ou questionar os achados deste conjunto de arquivos. Contexto: Alagoas, redes municipais de Maceió, Murici e Palmeira dos Índios e rede estadual (Seduc), dados de 2015 a 2025.

## 1. Fontes e como cada indicador é calculado

- **Ideb, Saeb e aprovação por escola e por rede:** Inep. Edições bienais de 2005 a 2025. Ideb = proficiência padronizada × fluxo (aprovação). "ND" indica resultado não divulgado: ND = participantes insuficientes no Saeb; ND* = solicitação de não divulgação; ND** = situação adversa na aplicação; ND*** = 20% ou mais do material extraviado. A edição 2021 tem muitos casos sem divulgação.
- **Censo Escolar (2023 e 2025):** Inep. Matrículas, turmas, docentes, tempo integral, infraestrutura e acessibilidade são **declarados pela própria escola**. Não foram verificados em campo.
- **INSE:** nível socioeconômico médio da escola (Inep). Nos arquivos aparece o nível (1 a 7) e a média contínua usada nas comparações de "esperado para o INSE".
- **Comparação com pares (Brasil, Alagoas, Brasil de mesmo INSE):** calculada pelo Observatório sobre escolas da mesma rede, etapa e porte; "acima", "na faixa" e "abaixo" referem-se a quartis do grupo. Para razões de estrutura (alunos por turma ou por professor, técnicos) **"abaixo" é pior**.
- **Atendimento de creche e pré-escola:** matrículas de crianças **na idade certa** (até 3 anos na creche, 4 e 5 na pré-escola; todas as redes) ÷ população da faixa etária do Censo 2022. Dividir todas as matrículas da etapa, que incluem crianças de outra idade, dá número maior e **não deve ser usado como cobertura** (Maceió 2025: 22,3% e 66,4%, contra os corretos 20,0% e 59,5%). Já o Fundeb paga por matrícula na etapa, então as contas de receita usam o total da etapa. Denominador fixo, por isso o valor pode passar de 100% e não equivale ao indicador da Pnad.
- **Alfabetização (Criança Alfabetizada, 2º ano):** no município vale só a rede municipal; em Alagoas vale toda a rede pública. Em 2023 e 2024 os dados vêm de sistemas estaduais de avaliação, segundo o Inep; a origem de 2025 não foi confirmada.
- **Tempo integral:** o indicador pronto de tempo integral do ensino médio estadual do Observatório dá valores acima de 100% e **não é usado**. O cálculo próprio é matrículas integrais ÷ matrículas, com a mesma etapa no numerador e no denominador.
- **Alunos por turma "próprio":** matrículas totais ÷ turmas do Censo; inclui todas as etapas da escola.
- **Variação 2023→2025 e 2019→2025:** diferença simples de Ideb. Variação de 0,3 ou menos é tratada como estável (pode ser ruído, sobretudo em escola pequena).
- **Quartis, médias e correlações:** calculados dentro de cada rede, cada escola pesa igual; correlação de postos (Spearman); grupos com menos de 3 escolas não são interpretados.
- **Desvio do INSE:** reta ajustada por mínimos quadrados entre INSE médio e Ideb 2025 em todas as escolas municipais e estaduais do Brasil, por etapa. Desvio = Ideb observado − esperado.
- **Projeção:** extrapolação linear de ritmos passados (Ideb por edição; indicadores anuais pelos últimos até 5 anos). Não é previsão.

### Receita e desempenho (incluído em dezembro de 2026)

- **Receita realizada:** Siconfi, Declaração de Contas Anuais (anexo I-C), 2019 a 2025, 102 municípios de Alagoas e capitais do Nordeste, corrigida pelo IPCA para R$ de 2025. Declarada pela prefeitura. Potencial de arrecadação = diferença para o quartil ou a mediana dos pares × população; é referência, não previsão.
- **IQEAL (índice de educação do ICMS):** portarias conjuntas Seplag/Seduc no Diário Oficial de Alagoas, aplicação em 2025, 2026 e 2027. Conferência: a soma extraída de 2027 (52,9423) é igual ao total oficial e a parte do ICMS soma 18,0 em 2026 e 2027. O ano de aplicação 2024 ficou de fora (só 36 nomes legíveis no PDF).
- **ICMS pelo índice, em reais:** cota do ICMS dos 102 municípios em 2025 (2.063 milhões) × 18% × índice do município ÷ soma dos índices. É cálculo próprio, bruto, antes dos 20% do Fundeb; não é o repasse da Sefaz.
- **Ganho simulado no IQEAL:** muda um componente por vez, com os outros municípios parados. O ganho real será menor se os outros também melhorarem.
- **VAAF, VAAT e VAAR de 2026:** Portaria Interministerial MEC/MF 11/2026. Valores previstos. Alagoas completo e conferido com o total da portaria; a extração do VAAF **está incompleta em outros estados** e não deve ser usada fora de Alagoas.
- **Espaço para tempo integral:** escola com 50 ou mais alunos em tempo parcial e número de turmas (sem EJA) menor ou igual ao de salas utilizadas, Censo 2025. O número principal só conta a escola em que as salas informadas já bastavam em pelo menos dois dos três Censos anteriores, porque algumas mudam de 10 para 60 salas de um ano para outro. O critério foi conferido: nas escolas de tempo integral das redes desta base, a mediana é de uma turma por sala ou menos. Não mede tamanho nem estado da sala.
- **Gastos com educação:** Siope (FNDE) e balanço anual (Siconfi), 2019 a 2025, em valores da época. São declarações da administração, não parecer do Tribunal de Contas. O gasto por criança é o gasto liquidado da etapa ÷ matrículas da rede no mesmo ano; abaixo de R$ 3.000 por criança na creche, tratamos como lançamento em outra conta e não usamos.
- **Financiamento, retrospectiva e perspectivas:** matrículas do Censo multiplicadas pelos valores do Fundeb de 2026 (Portaria MEC/MF 11/2026). Em Murici e Palmeira, que recebem VAAT, usa o peso do VAAT vezes o mínimo nacional de R$ 10.192,38: é leitura nossa da Lei 14.113/2020, que chega a 3% do valor oficial em Murici e a 9% em Palmeira. Não inclui custo da vaga.
- **Indicadores oficiais do VAAR:** planilhas do Inep por ente, exercícios de 2025, 2026 e 2027 (condicionalidade III, atendimento e aprendizagem). As decisões de 2027 são as da lista de novembro do FNDE (4.695 redes). A lista final (Portaria FNDE 1.132, de 18/12/2026) incluiu mais 4 redes pequenas, nenhuma de Alagoas; o efeito na estimativa é desprezível.
- **Estimativa do VAAR de 2027:** fórmula da Nota Técnica 3/2026 do Inep com os indicadores oficiais de todas as redes: metade do total por parcela, matrículas de 2025 × peso de 1 a 2. Conferência: aplicada a 2026, aponta exatamente as 3.038 redes que recebem e erra menos de 10% em 97% dos municípios (80 de 83 em Alagoas). Faixa: do total de 2026 (7,6 bilhões) aos 8,1 bilhões estimados pelo FNDE, com margem de 10%. Na rede estadual de Alagoas a conta de 2026 ficou 16% abaixo do valor real; por isso a margem para cima é de 25%. O valor oficial sai na portaria do exercício.
- **Participação no Saeb:** o indicador oficial (IPSaeb) é um só por rede e soma as séries avaliadas; traz 2019, 2023 e 2025. Por série só há 2019 a 2023, com as redes municipal e estadual juntas.
- **Percentual no nível adequado:** o conjunto da rede é o número oficial do Inep; por série e componente é cálculo próprio, a soma dos níveis do Saeb acima do corte do Inep para o VAAR (Língua Portuguesa 200, 275 e 300; Matemática 225, 300 e 350). A base não traz o limite de cada nível: ele foi deduzido reconstruindo a média pela distribuição em cerca de 147 mil resultados (município, rede, série, componente e ano) (erro mediano de até 3 pontos) e os cortes caem em divisas de nível. Conferência com as decisões do FNDE para 2027: o percentual subiu em 85% das redes com as duas parcelas e em 8% das que ficaram só com a de atendimento.
- **Repasses do FNDE:** consulta Liberação de Recursos do FNDE (prefeituras, fundos municipais e Seduc, janeiro de 2019 a dezembro de 2026) e Portal da Transparência (PDDE, até novembro de 2026). Conferências: na merenda, a razão mediana entre as duas fontes é 1,00 em todos os anos; no salário-educação, o Portal está **incompleto em 2025 e 2026** (cerca de 92% e 84%) e não é usado.
- **Merenda esperada:** matrículas municipais do Censo do ano anterior × valor por dia × 200 dias; aluno integral pelo valor de creche. A mediana dos 102 municípios fica entre 97% e 100% de 2022 a 2026, e em 110% em 2020 e 2021. Diferença grande é sinal para verificar; o pagamento não informa o motivo.
- **Escolas sem PDDE:** comparação do nome do conselho escolar com o da escola, só para escolas municipais com mais de 50 alunos. Pode errar por nome diferente ou conselho compartilhado.
- **MUNIC (IBGE):** respostas da prefeitura, sem verificação. Educação só na edição de 2021; primeira infância em 2023; arrecadação em 2025. As leis dos PMEs de Murici e de Palmeira declaradas ao IBGE são as mesmas dos planos da base.
- **IPTU por imóvel:** IPTU declarado no Siconfi (R$ de 2025) ÷ imóveis do cadastro declarados na MUNIC 2025.
- **Gini de 2022 por município: estimativa própria.** O IBGE publica só Brasil, regiões e estados. A conta usa 11 faixas de renda por pessoa do Censo 2022, com renda uniforme em cada faixa, menos um viés constante medido nos estados (0,018). Conferência: erro de até 0,018 nos 27 estados. Não comparar com o Gini de 2010.
- **IDHM:** Atlas do Desenvolvimento Humano, 1991, 2000 e 2010. Não há IDHM municipal mais recente nesta base.
- **Profissionais da educação:** RAIS; vínculos em 31 de dezembro, não pessoas. Um professor com dois vínculos conta duas vezes.

## 2. Rupturas de série e anomalias registradas

- **Murici, 2023→2025:** Ideb da rede foi de 6,9 e 5,2 (anos iniciais e finais) para 9,2 e 8,0; alfabetização de 53,1% para 91,0%; distorção idade-série de 13,3% para 4,8%; educação profissional municipal de 1.923 para 0 matrículas; despesa liquidada de R$ 70 milhões para R$ 141 milhões e depois R$ 80 milhões (o pico coincide com 56,2 milhões de precatório do Fundef). Fora a despesa, variações dessa magnitude não são compatíveis com mudança real de aprendizagem em dois anos. **Causa não confirmada**; tratar como possível ruptura de série ou mudança de registro até o Inep ou a Secretaria esclarecerem. Em Murici só 3 escolas têm Ideb divulgado e bairro está informado em 3 de 29 escolas.
- **Alagoas, ligação entre INSE e Ideb:** a correlação entre INSE e Ideb 2025 das escolas alagoanas é próxima de zero (cerca de 0,04 nos anos iniciais, 0,07 nos finais e 0,19 no ensino médio), contra 0,42 a 0,48 no resto do Brasil. Em 2023 já era baixa (0,11 a 0,31). Os dados não dizem por quê.
- **Maceió, creche:** a alta de 3.693 para 6.566 matrículas municipais de creche em 2024 coincide com 9 novas unidades com creche (2.983 matrículas) ligadas ao programa Gigantinhos, segundo comunicados da Prefeitura à imprensa. O Censo não identifica as unidades do programa; a relação é **hipótese plausível, não demonstrada**.
- **Maceió, distorção idade-série:** 17,2% é o valor de todas as redes; da rede municipal é 21,0% (ensino fundamental). Confundir os dois altera a meta e a leitura.
- **Rede estadual, 19 unidades sem matrículas de escolarização no Censo 2025** (apoio, atendimento especializado ou sem preenchimento): confirmar com a Seduc antes de tratá-las como escolas em funcionamento.
- **Censo, salas utilizadas:** há casos de valor improvável (salas muito acima das turmas e do Censo anterior); marcados como erro provável nos blocos de escola e não usados.
- **Ideb sem metas recentes:** o banco não traz metas oficiais do Ideb para 2023 e 2025; as referências de Ideb nas projeções são as médias nacionais da meta 7 do PNE 2014 para 2021 (6,0 anos iniciais, 5,5 anos finais, 5,2 ensino médio; conferidas no texto da Lei 13.005/2014). **O PNE 2026–2036 não usa o Ideb como meta**: usa o percentual de alunos nos níveis básico e adequado do Saeb (meta 5), dado que não está na base.

- **Siconfi, 2022:** o plano de contas mudou. IPTU, ISS, ITBI, FPM, ICMS e Fundeb só aparecem separados de 2022 em diante; totais valem desde 2019.
- **Murici, IPTU:** sem valor declarado em 2025 (havia de 2022 a 2024). Pode ser erro de declaração.
- **Murici, alunos no nível adequado:** de 45,3% em 2023 para 95,6% em 2025 (número oficial do Inep, 5º e 9º ano). O mesmo salto do Ideb, sem confirmação, agora com efeito em receita (VAAR e IQEAL). A participação foi de 99,0% e 100%: o salto não se explica por alunos ausentes no dia da prova.
- **ICMS educacional, percentual:** 15% até 2025 (Lei 8.744/2022) e 18% com a Lei 9.763/2025. Textos com 15% estão desatualizados.

## 3. Limites de interpretação

- Os dados descrevem **o que aconteceu, não por quê**. Nenhum arquivo identifica causa de alta ou queda de escola.
- **Escola pequena oscila:** Ideb de escola com poucos alunos varia muito de uma edição para outra; desvios e variações devem ser lidos com cautela.
- **Comparar com Brasil ou outros municípios** serve para dimensionar, não para copiar: contexto, população e regras de matrícula diferem.
- **Dados declarados:** qualquer informação de estrutura (rampa, banheiro acessível, biblioteca) é declaração da escola.
- **Código IBGE conferido por nome no banco:** Maceió 2704302, Murici 2705507, Palmeira dos Índios 2706307, Alagoas 27.
- **Planos:** o PME de Maceió disponível é texto preliminar de agosto de 2015 (a lei de aprovação não consta do documento; a prefeitura declarou ao IBGE a Lei 6.493/2015, a conferir no Diário Oficial antes de citar); Murici: Lei Municipal 513/2015; Palmeira dos Índios: Lei 2.038-GP de 2015; PEE-AL: Lei Estadual 7.795/2016. PNE 2026–2036: Lei 15.388, de 14 de abril de 2026 (publicada no DOU de 15 de abril de 2026; vigência na publicação; art. 34: 12 meses para estados e Distrito Federal e 15 meses para municípios publicarem seus planos, contados da publicação, ou seja, cerca de abril e julho de 2027). Metas conferidas no texto: creche 100% da demanda manifesta e, em nível nacional, pelo menos 60% das crianças de até 3 anos ao final do plano; pré-escola universal no 2º ano; tempo integral (jornada de 7 horas ou 35 horas semanais) em 50% das escolas e 35% dos alunos até o 5º ano e 65% e 50% ao final; alfabetização de pelo menos 80% ao fim do 2º ano até o 5º ano; no máximo 30% dos docentes sem cargo efetivo até o 5º ano; razão mínima de 90% entre grupos sociais nas metas 3.c, 5.c e 5.e.

- **Receita por desempenho não é promessa:** IQEAL e VAAR dividem totais fixos; o resultado do município depende do dos outros. Usar para ordem de grandeza e prioridade, nunca no orçamento.
- **O índice é relativo:** um município pode melhorar e receber menos, como Murici e Palmeira dos Índios entre 2026 e 2027.
- **Participação de 2025 por série não é pública:** a base traz o conjunto da rede. A condicionalidade II exige 80% em cada série; a Secretaria vê a taxa no Simec.

## 4. Pendências e hipóteses não testadas

- Confirmar com as Secretarias e o Inep as rupturas de Murici (item 2).
- Obter a lista das unidades do Gigantinhos para medir o efeito na creche de Maceió.
- Extrair a tabela de Ideb da meta 7 do PEE-AL.
- PNE 2026–2036: acompanhar a publicação das projeções por município, do corte oficial de "adequado" e das regras do Programa Nacional de Infraestrutura Escolar. Nenhum dos três foi encontrado até 21/12/2026.
- Verificar se há novo PEE enviado à Assembleia.
- Mapa escola → setor/regional para agregação territorial (os scripts já aceitam o CSV).
- Pedido de dados à Semed de Maceió (10 itens) ainda não enviado.
- Custo de uma vaga: a base traz só uma aproximação, o gasto declarado com creche por criança (Murici e Palmeira). Faltam o custo da jornada integral no fundamental, a administração, o transporte e a obra. Em Maceió, o dado declarado não permite a conta.
- Obter da Seplag ou da Seduc a nota de cada componente do IQEAL por município e do Simec os indicadores do VAAR de cada rede.
- Acompanhar a sanção do Projeto de Lei 2.247/2026, aprovado em 2º turno em 16/12/2026 (método do IQEAL a partir de 2028), e a portaria do VAAR de 2027; refazer as simulações quando saírem.
- Confirmar com a Semed de Maceió, a Seduc e o FNDE por que parcelas da merenda não vieram em 2022 e 2023 (saldo de 31/12 de cada ano).

## 5. Reprodução

Todos os arquivos foram gerados por scripts em `specs/20261219-1100-base-de-achados/scripts/` sobre o banco do Observatório (esquema `observatorio`, leitura apenas): `escrever_escolas_maceio.py` e `gerar_municipio.py` (escolas municipais e rankings), `rankings_estado.py`, `serie_estado.py`, `escolas_estado.py` (rede estadual), `agregados_rede.py` (quartis, bairros) e `analises_rede.py` (desvios do INSE, pós-pandemia, projeção). Os dados por escola usados nas agregações estão em CSV na pasta `dados/` da spec.

Receita e desempenho: `financiamento_potencial.py`, `receita_por_desempenho.py`, `adequado_vaar.py` (percentual no adequado; `validar` refaz a conferência com o FNDE) e `saeb_niveis.py` geram os arquivos; `siconfi_receitas.py` e `receita_desempenho_carga.py` extraem as fontes. Repasses do FNDE: `fnde_liberacoes_carga.py` e `fnde_repasses_carga.py` baixam os dados (`staging.fnde_liberacao` e `staging.fnde_repasse`) e `fnde_repasses.py` gera os arquivos. Gestão, IPTU, renda, Gini e IDHM: `munic_idhm_carga.py` (`staging.ibge_munic`, `staging.ipea_adh`, `staging.ibge_renda_2022`) e `gestao_desigualdade.py`. Tabelas de origem: `staging.tesouro_receita_dca`, `staging.seplag_iqeal`, `staging.sefaz_ipm`, `staging.fnde_fundeb_complementacao`, `staging.fnde_vaar` e `staging.fnde_vaar_valor`. Profissionais e bairros: `profissionais.py` e `bairros_censo.py`.
