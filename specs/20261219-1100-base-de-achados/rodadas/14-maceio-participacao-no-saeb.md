# Rodada 14: participação no Saeb em Maceió (2019, 2021, 2023)

Data: 19/12/2026. Banco local, só leitura. Fonte: microdados do Saeb (`staging.inep_saeb_participacao_escola`, `TS_ESCOLA`), escolas públicas de Maceió. O código do município foi casado pela ordem do IBGE e conferido em Alagoas (rodada 06). Participação = presentes ÷ matriculados nas escolas que entraram no Saeb.

## Resultado
| Série | Edição | Escolas | Matriculados | Presentes | Participação | Escolas abaixo de 80% | Abaixo de 50% |
|---|---|---|---|---|---|---|---|
| 5º ano | 2019 | 120 | 6.359 | 5.904 | 92,8% | 3 | 0 |
| | **2021** | 120 | 8.493 | 5.940 | **69,9%** | **48** | **20** |
| | 2023 | 118 | 7.450 | 7.163 | 96,1% | 2 | 0 |
| 9º ano | 2019 | 76 | 6.776 | 6.115 | 90,2% | 2 | 0 |
| | **2021** | 74 | 7.898 | 6.252 | **79,2%** | 29 | 3 |
| | 2023 | 75 | 6.934 | 6.546 | 94,4% | 5 | 0 |
| Ensino médio | 2019 | 48 | 5.947 | 4.619 | 77,7% | 10 | 2 |
| | 2021 | 47 | 5.700 | 3.876 | 68,0% | 36 | 3 |
| | 2023 | 48 | 5.765 | 4.859 | 84,3% | 3 | 1 |

## Contra os pares (escolas públicas, mesma série)
| Série | Edição | Maceió | Alagoas sem Maceió | Brasil |
|---|---|---|---|---|
| 5º ano | 2019 | 92,8% | 94,0% | 92,2% |
| | 2021 | **69,9%** | 94,4% | 83,7% |
| | 2023 | 96,1% | 97,3% | 93,5% |
| 9º ano | 2021 | 79,2% | 90,3% | 80,2% |
| Médio | 2021 | 68,0% | 75,4% | 67,0% |
No 5º ano de 2021, a participação de Maceió foi **14 pontos abaixo da do Brasil e 25 pontos abaixo do resto de Alagoas**. No 9º ano e no médio, Maceió ficou perto do Brasil.

## O que isso muda na leitura das rodadas 08 e 12
1. **A queda de 2021 nos anos iniciais (Ideb 5,4 para 4,8; Saeb de matemática de 216 para 198) foi medida com 70% dos alunos do 5º ano.** Em 48 das 120 escolas, menos de 80% dos alunos fizeram a prova, e em 20 menos da metade. O dado de 2021 vale para quem fez a prova, e quem faltou pode ser diferente (o sentido do viés não é conhecido).
2. **A recuperação até 2023 e 2025 parte de uma base de comparação frágil.** O Ideb de 2019 (participação de 93%) e o de 2023 (96%) são comparáveis; o de 2021 não. Isso reforça a leitura de que, **de 2019 a 2025, a aprendizagem dos anos iniciais ficou estável** (216 e 216), mas a "queda e recuperação" de 2021 não deve ser contada como fato da pandemia sem esse aviso.
3. **A participação de 2023 não é problema em Maceió** (96,1% no 5º ano e 94,4% no 9º ano). Para 2025 não há dado de participação. O achado negativo dos anos finais (rodada 08) vale para 2023 com participação alta: **a queda de matemática de 253 em 2019 para 238 em 2023 não é artefato de participação.**
4. **Os alunos matriculados no 5º ano pelo Saeb em 2021 (8.493) são 34% a mais que em 2019 (6.359) e 14% a mais que em 2023 (7.450).** Não há explicação nos dados: pode ser acúmulo de alunos retidos, mudança de cadastro de turma, ou fluxo na pandemia. Ponto a conferir com o Censo antes de afirmar.
5. **No ensino médio, a participação é baixa em todas as edições** (78%, 68%, 84%): os resultados do ensino médio de Maceió dizem respeito a 78% (2019), 68% (2021) e 84% (2023) dos alunos matriculados.

## Regras candidatas
- `participacao_baixa`: participação do município abaixo de 80% em uma série e edição; o texto diz o percentual e o número de escolas abaixo de 80%.
- `participacao_abaixo_dos_pares`: participação a mais de 10 pontos abaixo do Brasil e do estado na mesma edição.
- `serie_comparavel`: só compara duas edições quando ambas têm participação de 85% ou mais; caso contrário, avisa.
- A ressalva "o resultado vale para N% dos alunos" aparece em todo achado de Ideb ou Saeb de Maceió em 2021 e no ensino médio.

## Limites
- Só escolas públicas (a coluna `in_publica` não separa municipal de estadual no 5º ano de Maceió, onde as estaduais têm poucos alunos).
- 2025: sem microdados, logo sem participação.
- Cobertura em relação ao Censo (alunos que o Saeb não enxergou) não foi calculada para Maceió (Censo do 5º ano só em 2023).

## Próxima rodada
15: anos finais por escola em Maceió (quem puxa a queda).
