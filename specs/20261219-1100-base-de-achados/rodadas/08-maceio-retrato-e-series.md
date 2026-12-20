# Rodada 08: Maceió (piloto), retrato, séries do Ideb e posição entre as capitais

Data: 19/12/2026. Banco local, só leitura. Fontes: `instituicoes`, `ideb_do_municipio` (Inep, Ideb 2005–2025), população IBGE 2022 (957.916 habitantes). Comparação com as 26 capitais (Brasília e as capitais sem valor na edição ficam de fora; `n` varia por edição).

## Retrato da rede
Estabelecimentos cadastrados em Maceió: **158 escolas municipais em atividade** (159 cadastradas), **103 estaduais em atividade** (111), **4 federais**, 252 privadas em atividade (676 cadastradas, o resto extinto ou paralisado).

## Séries do Ideb, rede municipal (nota Saeb × rendimento)
| Etapa | | 2005 | 2009 | 2013 | 2017 | 2019 | 2021 | 2023 | 2025 |
|---|---|---|---|---|---|---|---|---|---|
| Anos iniciais | Ideb | 3,1 | 3,8 | 4,1 | 5,0 | 5,4 | 4,8 | 5,3 | 5,6 |
| | Saeb MT | 172 | 184 | 190 | 211 | 216 | 198 | 208 | 216 |
| | Saeb LP | 164 | 167 | 177 | 204 | 205 | 189 | 200 | 209 |
| | Aprovação | 74% | 84% | 85% | 88% | 92% | 94% | 95% | 96% |
| Anos finais | Ideb | 2,3 | 2,6 | sem | 3,8 | 4,3 | 4,4 | 4,1 | 4,3 |
| | Saeb MT | 222 | 229 | sem | 245 | 253 | 243 | 238 | 238 |
| | Saeb LP | 208 | 222 | sem | 250 | 254 | 249 | 245 | 245 |
| | Aprovação | 60% | 62% | 62% | 78% | 84% | 90% | 86% | 91% |
Rede estadual de Maceió: anos iniciais 5,2 (2019) para 5,7 (2025); anos finais 4,2 para 4,5; ensino médio 3,6 para 4,0.

## Achados desta rodada

**1. O Ideb de 2025 voltou ao nível de 2019 por causa da aprovação, não da aprendizagem.**
- Anos iniciais: Saeb de matemática 216,2 (2019) e 215,9 (2025); português 205,4 e 209,0. Mesmo nível de aprendizagem. A aprovação subiu de 92,1% para 95,9%. O Ideb sobe de 5,4 para 5,6 só pelo fluxo.
- Isso vale a pena dizer ao gestor sem culpar ninguém: **o Ideb subiu 0,2, mas a nota nas provas ficou parada**.

**2. Anos finais: Ideb estável (4,3) esconde queda de aprendizagem.**
- Saeb matemática 252,9 para 238,4 (-14 pontos) e português 253,6 para 244,7 (-9) de 2019 a 2025.
- A aprovação subiu de 83,7% para 90,8%. O fluxo melhor compensa a nota pior e o Ideb não se mexe. Destaque negativo relevante e contraintuitivo.
- Cautela: não é possível dizer, pelos dados, se mais aprovação veio de promoção automática, de ciclo, de menos retenção legítima ou de melhor ensino. O que se vê é nota menor com aprovação maior.

**3. Posição entre as capitais (rede municipal).**
- Anos iniciais: 17ª de 26 (2019) para **22ª de 26 (2025)**. Capitais que passaram Maceió: Porto Velho, Campo Grande, João Pessoa, Recife, São Luís, Aracaju, entre outras. Estão atrás só Belém, Porto Alegre e Natal.
- Anos finais: 20ª de 26 (2019, quatro sem Ideb) para **20ª de 23 (2025)**.
- No Nordeste, em 2025, anos iniciais: Teresina (6,9), Fortaleza (6,1), São Luís (6,0), Aracaju (5,8), Recife (5,8), João Pessoa (5,7), Salvador (5,6), Maceió (5,6), Natal (4,8). Anos finais: Teresina 5,9, Fortaleza 5,2, Recife 4,9, João Pessoa e Salvador 4,5, São Luís e Aracaju 4,4, Maceió 4,3, Natal 3,7.

**4. Pandemia.** Em 2021 os anos iniciais caíram de 5,4 para 4,8 (Saeb MT de 216 para 198) e voltaram a 5,6 em 2025; o ritmo de recuperação (+0,8 em 4 anos) é parecido com o das capitais do mesmo patamar, mas elas saíram de patamares mais altos.

**5. Escola em Maceió não é só rede municipal.** A rede estadual atende parte do fundamental e todo o médio; o município tem 3,6 a 4,0 no médio estadual e nenhuma escola municipal no médio.

## Regras candidatas
- `ideb_sobe_por_fluxo`: Ideb sobe, mas a nota do Saeb (média de MT e LP) fica dentro de ±3 pontos ou cai. O texto mostra as duas séries lado a lado.
- `nota_cai_fluxo_sobe`: Saeb cai mais de 5 pontos enquanto a aprovação sobe mais de 3 pontos; texto "o Ideb não mostra a queda".
- `posicao_entre_capitais`: posição entre as capitais por etapa e rede, com o número de capitais com dado naquela edição.

## Limites
- Capitais sem valor na edição ficam fora do ranking; o ranking de 2019 e o de 2025 têm tamanhos diferentes e a posição é aproximada.
- Aprovação = indicador de rendimento do Ideb (aprovação, reprovação e abandono juntos); não separa progressão por ciclo.
- Anos finais de 2013 sem Ideb (motivo não registrado na base).

## Próximas rodadas (Maceió)
09: escolas de Maceió por etapa, quem está bem e quem está mal contra pares (`comparacao_*`), com a cobertura do Saeb.
10: contexto: financiamento, salário RAIS, formação docente, tempo integral.
11: educação infantil: atendimento, docentes, formação.
12: síntese do que melhorou de verdade, do que piorou e do que não dá para afirmar.
