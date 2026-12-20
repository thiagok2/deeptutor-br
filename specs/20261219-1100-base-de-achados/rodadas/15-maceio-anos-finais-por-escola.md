# Rodada 15: anos finais da rede municipal de Maceió, escola por escola

Data: 19/12/2026. Banco local, só leitura. Fontes: `ideb_da_instituicao` (Ideb, Saeb e rendimento por escola, anos finais), `censo_da_instituicao` (matrículas dos anos finais em 2024). 18 escolas municipais em atividade têm Ideb dos anos finais em alguma edição; 11 têm Saeb de matemática em 2019 e em 2025.

## Escolas com os dois pontos (2019 e 2025)
| Escola | Matrículas anos finais 2024 | Ideb 2019, 2023, 2025 | Saeb MT 2019 para 2025 | Aprovação 2019 para 2025 |
|---|---|---|---|---|
| Jaime Amorim Miranda | 734 | 4,7, 3,9, 4,4 | 276 para 236 (**-40**) | 84% para 95% |
| Professora Hevia Valeri | 395 | 4,3, 4,6, 3,7 | 255 para 225 (**-30**) | 84% para 83% |
| Padre Pinho | 520 | 4,2, 4,1, 3,4 | 257 para 228 (**-29**) | 79% para 79% |
| Doutor José Haroldo da Costa | 605 | 5,1, 4,7, 4,6 | 271 para 245 (**-26**) | 88% para 93% |
| Silvestre Péricles | 109 | 4,1, 4,7, 4,5 | 258 para 237 (-21) | 81% para 89% |
| Zumbi dos Palmares | 394 | 4,3, sem, 4,2 | 240 para 229 (-10) | 91% para 94% |
| Doutor Pompeu Sarmento | 427 | 3,9, 3,9, 4,1 | 250 para 241 (-9) | 78% para 86% |
| Professor Antídio Vieira | 350 | 4,4, 3,9, 4,7 | 246 para 244 (-2) | 89% para 94% |
| Arnon Afonso Farias de Melo | 292 | 4,3, 4,1, 5,0 | 253 para 254 (+1) | 84% para 93% |
| Pio X | 259 | 3,8, 3,7, 4,4 | 247 para 259 (**+12**) | 77% para 85% |
| Tradutor João Sampaio | 381 | 3,7, 4,4, 4,8 | 230 para 245 (**+15**) | 88% para 95% |

## O que mostram
1. **A queda de aprendizagem dos anos finais está concentrada em poucas escolas grandes.** Das 11 escolas comparáveis, 8 caíram na prova de matemática, e **quatro escolas que juntas somam 2.254 alunos nos anos finais caíram de 26 a 40 pontos** (Jaime Amorim, Hevia Valeri, Padre Pinho, José Haroldo).
2. **Duas escolas subiram de forma clara** (Pio X, +12; João Sampaio, +15), e uma (Arnon) ficou estável e passou o Ideb de 4,3 para 5,0 (maior Ideb dos anos finais municipais em 2025). Há escolas que melhoraram na mesma rede.
3. **Em três das quatro maiores quedas a aprovação subiu ou segurou o Ideb**: Jaime Amorim (aprovação de 84% para 95%, Ideb de 4,7 para 4,4, mesmo com nota -40) e José Haroldo (88% para 93%). **Em Hevia Valeri e Padre Pinho a aprovação não compensou**: o Ideb caiu para 3,7 e 3,4, os dois menores de 2025 entre as comparáveis.
4. **Padre Pinho** tem a pior combinação: aprovação de 79% (a menor), Saeb em queda de 29 pontos e Ideb de 3,4.
5. Sete escolas só têm 2025 (ou 2023 e 2025), então não dá para dizer se subiram ou caíram. Entre elas, **Padre Brandão Lima** passou de 5,2 (2023) para 4,3 (2025) (queda de 0,9 em duas edições).
6. **Nenhuma escola municipal dos anos finais tem Ideb de 5,0 ou mais em 2025, exceto Arnon (5,0)**; a meta da rede não foi atingida por nenhuma das 17 (rodada 09).

## Cuidados
- Saeb por escola de 2019 e 2025: sem participação nem cobertura disponíveis por escola (IDs anonimizados e microdados de 2025 inexistentes). Em 2023 a participação do 9º ano em Maceió foi de 94% (rodada 14).
- Escola com 109 alunos nos anos finais (Silvestre Péricles) oscila mais.
- O Ideb é de escola; a mudança de alunos entre escolas (matrícula, transferência, reorganização da rede) não está nos dados.

## Regras candidatas
- `queda_concentrada`: quando as 4 maiores quedas respondem por mais de metade da queda do município, nomear as escolas e dizer quantos alunos têm.
- `queda_sem_compensacao`: Saeb cai mais de 20 pontos e a aprovação não sobe mais de 3 pontos; Ideb cai (Hevia Valeri, Padre Pinho).
- `queda_mascarada_por_fluxo`: Saeb cai mais de 20 pontos e a aprovação sobe mais de 5 pontos; Ideb estável ou levemente menor (Jaime Amorim, José Haroldo).
- `escola_referencia_na_rede`: escola que sobe na prova (mais de 10 pontos) em rede que cai (Pio X, João Sampaio).

## Próxima rodada
16: rede estadual dentro de Maceió (anos finais e ensino médio) e equidade (localização, deficiência).
