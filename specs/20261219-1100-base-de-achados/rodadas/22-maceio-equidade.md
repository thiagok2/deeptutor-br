# Rodada 22 — Equidade em Maceió (raça/cor, deficiência, renda)

Data: 19/12/2026. Fontes: `contexto_municipio` (Censo Demográfico 2022), `censo_da_instituicao` (Censo Escolar 2019, 2022, 2025). Comparação: 26 capitais.

## O que a base permite e o que não permite
- **Permite:** perfil da população por cor/raça e deficiência (Censo 2022), frequência escolar e escolarização por grupo, renda por cor, e matrículas de educação especial por escola.
- **Não permite:** Ideb ou Saeb por cor/raça ou por deficiência. O Saeb divulga resultado por INSE, não por cor. **Nenhum achado de aprendizagem por raça pode ser feito aqui**, e o agente deve dizer isso.

## Achados (população, Censo 2022, Maceió vs 26 capitais)
| Indicador | Maceió | Mediana das capitais | Posição |
|---|---|---|---|
| Alfabetização, pop. parda | 91,2% | 96,6% | 26º de 26 (pior) |
| Alfabetização, pop. preta | 87,2% | 95,2% | 26º de 26 (pior) |
| Analfabetismo total, parda | 8,4% | 3,7% | maior das capitais |
| Analfabetismo total, preta | 10,9% | 5,0% | maior das capitais |
| Frequência escolar 6–14, preta | 95,7% | 97,6% | 24º |
| Frequência escolar 6–14, parda | 97,0% | 97,7% | 20º |
| Frequência escolar 15–17, preta | 81,9% | 84,1% | 20º |
| Escolarização 6–14, com deficiência | 87,8% | 92,5% | 26º (pior) |
| Escolarização 6–14, sem deficiência | 97,1% | 98,0% | 20º |
| Escolarização 15–17, com deficiência | 73,2% | 79,7% | 24º |
| Pessoas com deficiência (2+ anos) | 9,35% | 7,3% | maior das capitais |
| Renda domiciliar per capita, mediana branca | R$ 1.069 | R$ 1.395 | 22º |
| Renda mediana preta / parda | R$ 764 / R$ 800 | R$ 841 / R$ 856 | 24º / 21º |

Leituras:
1. **A maior distância está na escolarização de pessoas com deficiência de 6 a 14 anos:** 9,4 pontos percentuais abaixo dos sem deficiência em Maceió. Na mediana das capitais a diferença é de 5,5 pontos (cálculo: 98,0 − 92,5). Maceió é a pior capital no grupo com deficiência, mas apenas 20ª no grupo sem deficiência, ou seja, o problema é específico, não geral.
2. **Alfabetização:** é o pior resultado das 26 capitais para pretos e pardos. A medida é da população inteira (inclui idosos), então reflete décadas, **não a escola de hoje**. Não usar como avaliação da rede atual.
3. **Frequência escolar 6–14 de pretos (95,7%)** fica 1,9 ponto abaixo da mediana, diferença pequena e de uma só edição (2022). Indício, não conclusão.
4. A renda é baixa para todos os grupos, e a diferença branca/preta em Maceió (R$ 1.069 vs R$ 764, razão 0,71) é parecida com o padrão das capitais; não destacar como particularidade.

## Rede municipal de Maceió (Censo Escolar)
| Edição | Matrículas | Educação especial | % | Escolas com atendimento especializado | Cor não declarada |
|---|---|---|---|---|---|
| 2019 | 49.258 | 3.728 | 7,6% | 76 de 140 | 63% |
| 2022 | 54.952 | 3.960 | 7,2% | 76 de 144 | 66% |
| 2025 | 59.315 | 5.752 | 9,7% | 109 de 158 | 7,6% |

- **Educação especial cresce 54% (2019→2025)**, bem acima das matrículas totais (+20%). Em 2025, Maceió tem 9,7% de matrículas de educação especial na rede municipal, **6ª entre 26 capitais** (mediana 7,6%). Sinal positivo de identificação e inclusão, mas **não é possível afirmar** que o atendimento é adequado: o dado conta matrículas, não qualidade.
- Escolas com atendimento educacional especializado passam de 76 para 109. Salas de atendimento: 71 → 93 (+22 em 2025, num total que também cresceu de 140 para 158 escolas).
- **Dado de cor/raça só é utilizável a partir de 2025.** Até 2022, 63–66% das matrículas estavam sem declaração de cor; em 2025 cai para 7,6%. Comparar 2019 com 2025 daria um falso aumento de 3,4× em matrículas pretas (909 → 3.107). **Não fazer.**
- Em 2025, sobre o total de 59.315 matrículas: parda 71,5%, preta 5,2%, amarela 0,5%, indígena 0,1%, não declarada 7,6%; o restante (≈15%, por diferença, coluna branca não consultada) seria branca. A população parda de Maceió é 54,4% e a preta 11,2% (Censo 2022, população total, outra base). Sem comparar diretamente, mas vale sinalizar que o autodeclarado na escola tende a "pardo".
- Cor não declarada em 2025: Maceió 7,6%, contra mediana das capitais em torno de 2%. Ainda alta. Capitais com dado quase completo: Fortaleza 0,1%, Aracaju 0,1%, Campo Grande 0,0%.

## Regras candidatas novas
- `cor_nao_declarada_alta` (acima de 10% do total): avisar que qualquer leitura por raça é frágil.
- `quebra_declaracao_de_cor`: variação acima de 3× em matrículas de um grupo de cor entre edições, quando o "não declarado" cai mais de 30 pontos. Sempre ressalva.
- `escolarizacao_deficiencia_distante`: diferença entre com e sem deficiência (6–14) maior que a mediana das capitais.
- `educacao_especial_acima_dos_pares`: percentual de matrículas de educação especial acima da mediana das capitais, com texto neutro ("não mede qualidade").
- `inclusao_sem_acessibilidade`: escola com matrícula de educação especial e sem rampa nem banheiro acessível (já visto no CMEI Anne Cleide Pimentel, rodada 18). Calcular para as 158 escolas.

## Cuidados de redação
- Nunca afirmar discriminação ou causa; descrever distância entre grupos.
- Quando for população (Censo 2022) e não rede de ensino, dizer.
- Indicar edição única (2022) no texto.

## Pendências
- Calcular `inclusao_sem_acessibilidade` escola a escola em Maceió.
- Conferir se `matriculas_educacao_especial` inclui classes comuns e exclusivas (parece incluir; classes exclusivas em 2025 são só 9).
- Conferir o cálculo "6ª entre 26" do especial com a mediana exata.
