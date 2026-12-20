# Rodada 11: educação infantil em Maceió

Data: 19/12/2026. Banco local, só leitura. Fonte: `contexto_municipio` (Sinopse Estatística do Inep: matrículas, docentes e estabelecimentos; população por faixa do Censo 2022). Educação infantil não tem Ideb nem Saeb: os achados vêm de oferta (matrículas, estabelecimentos, docentes) e de formação.

## Matrículas por rede
| | 2019 | 2022 | 2025 | Variação 2019 a 2025 |
|---|---|---|---|---|
| Creche, municipal | 2.978 | 3.581 | 6.379 | **+114%** |
| Creche, privada | 5.312 | 4.621 | 4.433 | -17% |
| Creche, total | 8.290 | 8.202 | 11.043 | +33% |
| Pré-escola, municipal | 6.177 | 7.032 | 9.217 | +49% |
| Pré-escola, privada | 10.230 | 7.905 | 7.656 | **-25%** |
| Pré-escola, estadual | 0 | 0 | 316 | novo em 2025 |
| Pré-escola, total | 16.407 | 14.937 | 17.229 | +5% |

Estabelecimentos municipais: creche 43 (2019), 51 (2022), 60 (2025); pré-escola 62, 69, 78. Docentes municipais: creche 219, 267, 460; pré-escola 298, 325, 453.
Tempo integral na rede municipal: **creche 43% (2019), 38% (2022), 62% (2025); pré-escola 2,6%, 2,2%, 21,4%**.
População de referência (Censo 2022): 49.562 crianças de 0 a 3 anos e 25.962 de 4 e 5 anos.

## O que mostram
1. **A rede municipal cresceu muito**, em especial a creche (mais que dobrou) e o tempo integral. É o maior destaque positivo de oferta de Maceió.
2. **A rede privada encolheu** (pré-escola -25%, creche -17%). Parte do crescimento municipal absorve crianças que antes estavam em escolas privadas; por isso o total da pré-escola cresceu apenas 5% em seis anos, e o da creche 33%.
3. **Pré-escola total: 17.229 matrículas para 25.962 crianças de 4 e 5 anos** (população de 2022). Razão simples de 66%, enquanto a base calcula 59,5% pela contagem de matrículas por idade. Em qualquer dos cálculos, **é a última entre as capitais** (mediana 79,1%). A pré-escola é obrigatória a partir dos 4 anos: esse é o ponto de política mais claro da educação infantil.
4. **Creche: 11.043 matrículas para 49.562 crianças** (22%), 21ª entre as capitais. Creche não é obrigatória, mas há meta do PNE de 50%.
5. **Formação adequada na educação infantil municipal:** 85,7%, acima da mediana das capitais (80,6%). Ponto favorável.
6. **Crescimento recente em um ano:** a creche passou de 15,3% (2023) para 21,1% (2024) em atendimento; o salto de 2024 combina expansão da rede municipal e possível mudança de cadastro. Conferir antes de tratar como tendência.

## Cuidados
- Atendimento = matrículas por idade ÷ população da faixa em 2022, **não** é a taxa de frequência do Censo do IBGE; o denominador é de 2022 e a população de 2025 pode ser maior ou menor.
- Matrícula não mede qualidade nem frequência.
- A queda da rede privada pode ser fechamento, migração para a rede pública ou mudança de cadastro; os dados não separam.

## Regras candidatas
- `variacao_oferta_por_rede`: matrículas por rede e etapa em 2019, 2022 e 2025, com a variação percentual; o texto cita quem cresceu e quem encolheu.
- `ultimo_lugar_entre_capitais`: quando a posição for a última entre as capitais, avisar no topo do trecho.
- `meta_pne_creche`: comparar o atendimento da creche com a meta de 50% (fonte oficial do PNE a confirmar).

## Próxima rodada
12: síntese de Maceió: o que melhorou de verdade, o que piorou, o que não dá para afirmar, com a lista de achados candidatos e o grau de confiança de cada um.
