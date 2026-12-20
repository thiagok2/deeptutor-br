# Rodada 06: participação e cobertura do Saeb nos municípios de salto

Data: 19/12/2026. Fonte nova: microdados do Saeb 2019, 2021 e 2023 (`fontes/saeb_microdados/`, tabela `staging.inep_saeb_participacao_escola`). Alagoas, 5º ano, escolas públicas. Resposta à pergunta da rodada 02.

## Duas medidas diferentes (importa não confundir)
- **Participação** = presentes ÷ matriculados *nas escolas que entraram no Saeb*.
- **Cobertura** = presentes no Saeb ÷ alunos do 5º ano do Censo no município. Mede quanto da rede o Saeb enxergou.

## Participação: alta em todos
Mediana municipal em 2023: 100% nos 7 municípios com salto e 98,3% nos demais (95). Ibateguara: 96,5% (2021) e 108% (2023, mais presentes do que matriculados na lista do Censo). Nenhum caso de participação baixa. A hipótese "avaliaram menos porque faltaram no dia" **não se sustenta**.

## Cobertura: baixa nos que saltaram
Alunos do 5º ano no Censo 2023 (rede municipal e estadual) contra presentes no Saeb 2023:
| Município | 5º ano (Censo 2023) | Presentes no Saeb | Cobertura | Salto no Saeb MT, 2019 a 2023 |
|---|---|---|---|---|
| Santana do Mundaú | 160 | 45 | 28% | +94 |
| Branquinha | 209 | 72 | 34% | +62 |
| Olho d'Água Grande | 113 | 47 | 42% | +130 |
| Ibateguara | 215 | 106 | 49% | +132 |
| São José da Laje | 435 | 273 | 63% | +67 |
| União dos Palmares | 835 | 577 | 69% | +106 |
| Colônia Leopoldina | 255 | 199 | 78% | +58 |
| Coruripe | 778 | 768 | 99% | +44 |

Dos 15 municípios de menor cobertura de Alagoas, 6 estão entre os de maior salto.

**Evolução (estimativa).** Presentes no Saeb ÷ (matrículas dos anos iniciais ÷ 5): nos 7 municípios com salto, 74,7% (2019) para 59,1% (2023); nos demais 95, 76,3% para 77,9%. É estimativa grosseira (divisão por 5 e redes misturadas), mas o contraste é nítido.
Ibateguara, alunos do 5º ano no Saeb: 236 (2019), 141 (2021), 98 (2023), em 6 escolas (2019) e 4 (2023), com 20 estabelecimentos no Censo nos dois anos. A queda ocorre na zona urbana e na rural.

## O que se conclui
1. **Resposta à pergunta da rodada 02:** diminuiu o número de alunos avaliados, e isso acompanha os maiores saltos. Não é falta no dia da prova (a participação é alta): são **menos escolas e alunos entrando no Saeb**.
2. **Causa não identificada.** Pode ser escola pequena ou multisseriada abaixo do mínimo de alunos da série, mudança de cadastro, fechamento ou nucleação de escolas, ou outro critério de seleção. Os dados não dizem qual. Não afirmar fraude nem intenção.
3. **O salto é real no que foi medido, mas a medida cobre uma fração menor da rede.** A pergunta honesta ao gestor é: "o que aconteceu com os alunos do 5º ano que não aparecem no Saeb?".
4. **Coruripe é o contraexemplo:** salto de 44 pontos com 99% de cobertura. Salto com cobertura alta é o mais confiável do estado.
5. Para saber *quais escolas* saíram do Saeb, os IDs de escola dos microdados são anonimizados e não casam com o Inep. Caminho: comparar as escolas com Ideb em 2019 e em 2023 (o Ideb por escola tem o código do Inep).

## Regras candidatas
- `cobertura_saeb`: presentes ÷ alunos da série no Censo, por município e edição. **Todo achado de salto ou queda no Saeb ou no Ideb traz a cobertura ao lado.**
- Salto com cobertura de 80% ou mais: achado positivo com ressalva leve. Com menos de 60%: "salto em parte da rede", que não vira destaque positivo do município inteiro.
- Texto sempre diz "vale para os alunos avaliados, N% dos alunos do 5º ano".

## Limites desta rodada
- Censo do 5º ano só existe na base para 2023; 2019 e 2021 usam estimativa.
- O casamento de município por posição foi conferido só em Alagoas.
- Microdados de 2025 não estão publicados no endereço do Inep; os saltos de 2025 ficam sem cobertura.
- O microdado anonimizado não separa rede municipal de estadual; usei escolas públicas, que no 5º ano de Alagoas são quase todas municipais.

## Próxima rodada
07: abrir o caso Ibateguara por escola, com o Ideb por escola (código do Inep) de 2019 a 2025 contra o Censo, para ver quais escolas deixaram de ter Ideb e o perfil delas (rural, pequena, multisseriada).
