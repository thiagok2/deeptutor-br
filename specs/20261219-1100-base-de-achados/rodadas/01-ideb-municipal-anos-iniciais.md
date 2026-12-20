# Rodada 01: Ideb dos municípios de Alagoas, anos iniciais, rede municipal

Data: 19/12/2026. Banco local, só leitura. Fonte: `observatorio.ideb_do_municipio` (Inep, Ideb 2005–2025), população `contexto_municipio.populacao` (IBGE, Censo 2022).

## Pergunta
Quais municípios melhoraram mais ou menos do que os parecidos entre 2019 e 2025?

## Método
Ideb 2019 e 2025 de cada município (101 a 102 com valor). Pares = terço do Ideb de 2019 (cerca de 34 municípios cada), para não premiar quem partiu de baixo. Destaque = variação do município menos a média do terço.

## Resultado bruto
- Média de Alagoas, municipal, anos iniciais: 5,27 (2019), 5,32 (2021), 5,91 (2023), 6,52 (2025).
- Variação média por terço: 1,40 (terço mais baixo), 1,04 (meio), 1,30 (mais alto).
- Acima dos pares: Ibateguara (+3,76), Colônia Leopoldina (+3,50), União dos Palmares (+2,80), São José da Laje, Branquinha, Murici.
- Abaixo dos pares, entre os de mais de 40 mil habitantes: Maceió (-0,84; 5,4 para 5,6), Delmiro Gouveia (-0,80), Penedo (-0,60), Rio Largo (-0,44).
- Municípios com Ideb de 9 ou mais: 0 (2019 e 2021), 5 (2023), 10 (2025). Três com 10,0 em 2025.

## Achado de qualidade do dado (o mais importante da rodada)
Os saltos dos "campeões" não parecem crescimento de aprendizagem comum:
- Ibateguara: proficiência em matemática de 202,8 (2019) para 331,2 (2023) e 345,1 (2025); Ideb de 5,0 para 9,6 e 9,8. Já em 2021 estava em 8,0.
- União dos Palmares: matemática de 223,3 para 328,8 (2023). Coruripe: de 307,0 para 345,4.
- Rendimento (aprovação) de 1,00 nesses municípios em 2023 e 2025.
- Maceió, no mesmo período: matemática 216,2, 207,9, 215,9.
- Saltos de 100 a 130 pontos na escala em quatro anos, com aprovação total, não se explicam só por ensino melhor. Não dá para afirmar a causa com os dados que temos (pode ser mudança de quem faz a prova, de participação, de método, ou ganho real).
- `nota_de_avaliacao_estadual` está falso nessas linhas, então não é o caso de nota substituída por avaliação estadual conforme a nossa coluna.

## O que se conclui
1. **Não gerar destaque positivo automático** para salto de proficiência fora do plausível. Regra candidata: variação de mais de 60 pontos em matemática em 4 anos, ou Ideb de 9 ou mais, entra como **"salto atípico: verificar antes de interpretar"**, com sinal neutro.
2. O contraste honesto é Maceió: ficou praticamente parada (5,4 para 5,6) enquanto o estado subiu 1,2 ponto. Isso é achado negativo relativo, e é sólido porque o dado de Maceió é estável.
3. O Ideb médio do estado sobe em boa parte por esses saltos; a média estadual (6,52) deve ser lida com cuidado, e a **mediana** é mais segura.

## Descartado ou pendente
- Não consultei `saeb_do_municipio` (a coluna `serie` é numérica; a consulta falhou por usar `ilike`). Próxima rodada: conferir se o Saeb confirma os saltos.
- Participação no Saeb por município (taxa) não foi vista e pode explicar parte do salto.

## Próxima rodada sugerida
02: confirmar os saltos pelo Saeb (média por série e componente, participação) e olhar `alfabetizacao_alunos_percentual` (Inep, Criança Alfabetizada, 2023 a 2025) como segunda fonte independente.
