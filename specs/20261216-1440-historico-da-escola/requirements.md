# Requisitos: histórico da escola pelo Censo

## Objetivo
Na página da escola do Observatório, mostrar como ela mudou ao longo dos anos: alunos, professores, turmas, equipe e infraestrutura.

## Situação
A série 2011 a 2025 das escolas de Alagoas está carregada no banco local e no de produção (passos 14 e 15 de `scripts/observatorio/`). A tela mostra só o Censo mais recente.

## Requisitos
1. **Números por ano:** alunos, professores e turmas, um gráfico para cada um.
2. **Equipe não docente:** administrativos, serviços gerais, coordenação, gestão e apoio. Só existe de 2019 em diante.
3. **Índice de infraestrutura:** nota de 0 a 100 por ano, somando os pesos dos itens que a escola declarou ter.
4. **Visual em bolhas:** eixo horizontal = ano, vertical = índice, tamanho da bolha = número de alunos.
5. **Detalhe do índice:** grade item × ano (bolha cheia = tem, vazia = não tem), para ver o que entrou e o que saiu.
6. **Comparável entre anos:** o índice usa só itens perguntados em todo o período, por isso começa em 2012.
7. **Ausência:** ano sem informação fica em branco, nunca zero.
8. **Escolas fora de Alagoas:** com um só Censo, a seção não aparece.
9. **Sempre com referência:** cada gráfico e indicador da escola mostra também o município e a média dos municípios do estado, na mesma rede (pedido de 16/12).
10. Os pesos ficam em um único lugar do código e aparecem na tela ("como é calculado").

## Pesos propostos (total 100)

| Dimensão | Itens e pontos | Total |
|---|---|---|
| Básico | água de rede ou poço 4, energia de rede 4, esgoto de rede 4, coleta de lixo 3, cozinha 3, alimentação 2 | 20 |
| Pedagógico | biblioteca ou sala de leitura 10, laboratório de informática 10, laboratório de ciências 10 | 30 |
| Tecnologia | internet 8, banda larga 7, computador 6, projetor/multimídia 4 | 25 |
| Esporte e convivência | quadra 6, quadra coberta 4, pátio coberto 3, refeitório 2 | 15 |
| Acessibilidade e docentes | banheiro acessível 4, sala de atendimento especial 4, sala de professores 2 | 10 |

Quantidade de computadores e tablets, internet para alunos e lousa digital só existem desde 2019: aparecem na grade, mas não contam no índice.

## Exemplo real (Pedro Tenório Raposo, Murici, 27030644)

| Ano | Alunos | Índice |
|---|---|---|
| 2012 | 1.506 | 81 |
| 2013 | 1.877 | 71 |
| 2017 | 1.376 | 85 |
| 2025 | 1.167 | 75 |

## Limites
- O índice é nosso, não é do Inep, e a tela deve dizer isso.
- Mede o que a escola **declarou** ter, não se funciona. Há escolas em que um item some e volta de um ano para outro.

## Critérios de aceite
1. A escola 27030644 mostra 2012 a 2025 no local, com os valores da tabela acima.
2. Uma escola de outro estado abre como hoje.
3. Testes do Observatório passam, com casos para o cálculo do índice.
