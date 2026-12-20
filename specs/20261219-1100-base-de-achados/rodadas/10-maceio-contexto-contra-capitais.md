# Rodada 10: Maceió contra as capitais, contexto do município

Data: 19/12/2026. Banco local, só leitura. Fonte: `contexto_municipio` (indicadores do Inep, Sinopse, Siconfi, RAIS/CAGED do NEES, IPCA do IBGE), 26 capitais (sem Brasília). Posição 1 = valor mais alto. Último ano de cada indicador (2025).

## Maceió entre as capitais
| Indicador (rede municipal salvo indicação) | Maceió | Posição | Mediana das capitais |
|---|---|---|---|
| Distorção idade-série, anos iniciais (% com 2 anos ou mais de atraso) | **17,4%** | **1ª (a pior)** de 26 | 8,5% |
| Atendimento em pré-escola (matrículas ÷ população de 4 e 5 anos, Censo 2022) | **59,5%** | **26ª (a última)** | 79,1% |
| Atendimento em creche (idem, 0 a 3 anos) | 20,0% | 21ª | 33,6% |
| Salário dos professores do fundamental e EJA, 40 h, R$ de 2025 | R$ 4.372 | 24ª | R$ 5.986 |
| Salário de todos os professores, 40 h, R$ de 2025 | R$ 4.617 | 23ª | R$ 6.393 |
| Gasto em educação por aluno (liquidado), R$ de 2025 | R$ 13.082 | 21ª | R$ 15.441 |
| Professores com formação adequada, anos iniciais | 78,2% | 22ª | 88,1% |
| Professores com formação adequada, anos finais | 68,2% | 14ª | 69,5% |
| Professores com formação adequada, educação infantil | 85,7% | 12ª (acima da mediana) | 80,6% |
| Tempo integral, anos iniciais (% das matrículas) | 10,9% | 16ª | 12,8% |

## Séries de Maceió
- **Distorção idade-série, anos iniciais:** 21,7% (2023), 19,4% (2024), 17,4% (2025). Melhorando, mas ainda a pior entre as capitais.
- **Pré-escola:** 55,4% (2019), 46,3% (2021, pandemia), 59,5% (2025). **Creche:** 15,1% (2019), 12,1% (2021), 20,0% (2025).
- **Gasto por aluno (R$ de 2025):** 9.479 (2019), 8.967 (2020), 9.425 (2021), **15.194 (2022)**, 12.636 (2023), 12.635 (2024), 13.082 (2025). Alta de 38% em relação a 2019, com um pico em 2022.
- **Salário dos professores do fundamental (R$ de 2025, 40 h):** 3.722 (2019), 4.528 (2021), 5.699 (2022), 4.516 (2023), 4.450 (2024), 4.372 (2025).
- **Formação adequada, anos iniciais:** 76,0% (2023), 77,9% (2024), 78,2% (2025).

## Cuidados que se aplicam (do dicionário)
- **Salário (RAIS):** média de rede pública e privada juntas, não é o piso do magistério nem a tabela da rede. **Os vínculos de professor em Maceió são 2,5 vezes os docentes do Censo** (o município conta a secretaria estadual e outros empregadores), então o valor reflete um conjunto mais amplo que a rede municipal. A série tem quebra a partir de 2022 (a rede pública passou a ser declarada de forma mais completa, hipótese não confirmada): **não ler 2022 em diante como tendência**. Comparar capitais no mesmo ano continua válido, com a ressalva de que as capitais também concentram vínculos estaduais.
- **Gasto por aluno:** declarado pelo município; despesa da função Educação inclui inativos e outras despesas; denominador é a matrícula da rede municipal (Censo por escola em 2025). O pico de 2022 não tem explicação nos dados.
- **Atendimento em creche e pré-escola:** denominador sempre de 2022 e idade contada em datas diferentes; não é cobertura exata (passa de 100% em muitos municípios). Em Maceió o valor é baixo, o que torna a leitura mais segura do que nos municípios acima de 100%, mas ainda é indicativo.
- **Distorção:** Inep, dois anos ou mais de atraso, todas as localizações; é medida de resultado de anos anteriores (retenção acumulada).

## Achados desta rodada
1. **Distorção idade-série é o ponto mais fora do padrão de Maceió** (1ª de 26, o dobro da mediana). Combinada com a rodada 09 (aprovação abaixo dos pares em 60 de 104 escolas), mostra um município onde muitos alunos estão atrasados e a aprovação ainda é menor que a dos pares, mesmo com taxa de aprovação de 96% no Ideb. Os dois números não se contradizem: a distorção reflete retenções passadas.
2. **Educação infantil é a lacuna maior entre as capitais**: pré-escola em último lugar, creche em 21º. A rodada 11 detalha.
3. **Salário e gasto por aluno ficam abaixo da mediana das capitais** (23ª e 21ª), com os cuidados acima. Não se deve afirmar que o salário baixo causa o resultado: nada nos dados mostra essa relação em Maceió.
4. **Formação de professores é desigual por etapa**: infantil acima da mediana, anos iniciais bem abaixo (22ª), anos finais na mediana.
5. **Tempo integral nos anos iniciais** está perto da mediana das capitais; não é destaque.

## Regras candidatas
- `lugar_entre_capitais` para cada indicador com direção (maior melhor ou pior) e a posição de 1 a 26.
- `ponto_fora_do_padrao`: valor a mais de 1,5 desvio interquartílico fora da mediana das capitais (distorção de Maceió).
- `salario_com_ressalva_rais`: sempre acompanhado da razão vínculos ÷ docentes do Censo (2,5 em Maceió) e do aviso de quebra em 2022.

## Próxima rodada
11: educação infantil de Maceió em detalhe (quem atende, quanto cresceu, quem perdeu).
