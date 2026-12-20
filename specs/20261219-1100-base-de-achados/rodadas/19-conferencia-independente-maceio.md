# Rodada 19 — Conferência independente dos achados de Maceió

Cada achado foi refeito por **outro caminho** (outra tabela ou outro cálculo) e comparado ao valor das rodadas anteriores.

| Achado | Valor anterior | Conferência | Resultado |
|---|---|---|---|
| Anos iniciais municipais: Saeb MT estável | 216 (2019) → 216 (2025) | Média simples das escolas (`ideb_da_instituicao`, 84 escolas em 2019, 86 em 2025): 215,2 → 216,2; série municipal (`saeb_do_municipio`): 216,0 → 215,8 | Confirmado |
| Anos iniciais: Ideb sobe por fluxo | aprovação 92,1% → 95,9% | Média das escolas: 92,2% → 96,2%; Ideb médio 5,37 → 5,67 | Confirmado (o Ideb médio das escolas sobe 0,30; o do município sobe 0,2) |
| Anos finais: Saeb MT cai | 253 → 238 | Média das escolas: 251,6 → 239,6 (12 escolas em 2019, 17 em 2025); município: 252,9 → 238,4; LP 253,6 → 244,7 | Confirmado em direção; a média das escolas muda de composição (12 → 17), então o valor da queda (−12) é menor que o do município (−14,5) |
| Anos finais: aprovação mascara a queda | 83,7% → 90,8%, Ideb 4,3 estável | Média das escolas: 84,0% → 89,8%, Ideb médio 4,23 → 4,31 | Confirmado |
| Distorção idade-série, anos iniciais municipais, a pior entre as capitais | 17,4% (2025) | `contexto_municipio`: 17,4% (21,7 em 2023, 19,4 em 2024); nenhuma das 26 capitais tem valor maior | Confirmado. A tendência é de queda de 4,3 pontos em dois anos; "a pior" é a posição, não a direção |
| Pré-escola: atendimento baixo | 59,5% (26ª de 26) | `contexto_municipio`: 59,54% em 2025 (60,34% em 2024; 46,26% em 2021) | Confirmado. Ressalva: denominador do Censo 2022, não é cobertura exata |
| Rede estadual em Maceió: Ideb do médio sobe pelo fluxo | 3,68 → 4,02; Saeb MT 260 → 257 | Rodada 16, só uma consulta, composição muda (36 → 47 escolas) | **Não conferido por segundo caminho**; manter como "indício" |

## Correção ao registro

Na rodada 12 e no que usei até aqui, as médias de escola e as do município diferem por pesos e composição; no texto final citar sempre a série **do município** (`saeb_do_municipio` ou `ideb_do_territorio`) e usar a média das escolas só como conferência. A consulta a `ideb_do_territorio` com `nivel='MUNICIPIO'` não retornou linhas: o nome do nível ou do código territorial é diferente. Os valores municipais vieram de `saeb_do_municipio` e `ideb_do_municipio`.

## Pendência de dado

- O número de escolas com Ideb em anos finais sobe de 12 (2019 e 2023) para 17 (2025): parte da "melhora de cobertura" vem de escolas que passaram a ter resultado divulgado. Não comparar contagens de escolas entre edições sem esta ressalva.
