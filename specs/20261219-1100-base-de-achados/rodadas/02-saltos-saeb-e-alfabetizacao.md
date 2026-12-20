# Rodada 02: os saltos de Ibateguara e outros, conferidos por Saeb, alfabetização e matrículas

Data: 19/12/2026. Banco local, só leitura. Fontes: `saeb_do_municipio` (Inep, Saeb 5º ano, rede municipal, matemática), `contexto_municipio` (Criança Alfabetizada, Sinopse, Indicadores Educacionais), `ideb_do_municipio`.

## Perguntas
1. O salto do Ideb aparece em outras medidas independentes, ou é artefato do cálculo do Ideb?
2. Diminuíram o número de alunos avaliados ou de matriculados?
3. Esses municípios têm algo observável que os distinga dos demais?

## Resultados
**1. O salto aparece nas três medidas do Inep.**
- Saeb 5º ano, matemática, Ibateguara: 197 (2019), 285 (2021), 330 (2023), 338 (2025). Distribuição por nível: em 2023, 30% dos alunos no nível mais alto, contra 0% em 2019.
- Criança Alfabetizada (2º ano): Ibateguara 93,5% (2023), 54% (2024), 100% (2025); Coruripe 94%, 92%, 99%; União dos Palmares 89%, 95%, 98%; Maceió 39%, 41%, 50%. O ano de 2024 vem de outra origem (sistema estadual, segundo o dicionário) e oscila muito em Ibateguara.
- Logo, não é erro de conta do Ideb. Ou o ganho é real, ou algo na origem da medida mudou, e as três medidas herdam isso.

**2. Alunos avaliados e matriculados.**
- Participação na alfabetização: 99 a 100% em Ibateguara, União dos Palmares e Colônia Leopoldina; Maceió 84% (2023) e 88% (2025). **Não há queda de participação nos casos.** O contrário: Maceió é quem tem a menor participação.
- Participação do Saeb do 5º ano **não existe na nossa base** (pendência: carregar).
- Matrículas dos anos iniciais, rede municipal, 2019 a 2023: mediana de queda de 14,4% entre os 95 municípios sem salto e 12,3% entre os 7 com salto. Ibateguara: 1.153 para 1.006 (-13%). **A queda de matrícula não distingue os saltadores.**

**3. O que os distingue.** Comparação das medianas em 2023, 7 saltadores contra 95 outros:
| | Saltaram | Demais |
|---|---|---|
| Aprovação (rendimento do Ideb) | 1,000 | 0,998 |
| Distorção idade-série, anos iniciais | 7,7% | 6,7% |
| Formação docente adequada | 60,4% | 73,0% |
| Variação de matrículas 2019–2023 | -12,3% | -14,4% |
Nenhum desses fatores aparece como diferença. Formação docente é até menor entre quem saltou. A aprovação é perto de 100% em quase todo o estado, então não diferencia.

## Padrão por UF (Saeb 5º matemática, municipal, salto de mais de 60 pontos de 2019 a 2023)
Alagoas 7 de 102 (6,9%); Ceará 6 de 184 (3,3%); Maranhão 2 de 217; Pernambuco 2 de 184; Minas 1 de 840; demais UFs com 0 ou 1. Alagoas concentra o fenômeno; Ceará é o segundo.

## Persistência (distingue salto sustentado de oscilação)
- Sustentado em 2025: Ibateguara (330 para 338), Coruripe (341 para 346), União dos Palmares (326 para 331), Santana do Mundaú (357 para 348).
- Reverteu: **Olho d'Água Grande** 325 (2023) para 267 (2025), município de 4,3 mil habitantes, com formação docente caindo de 63% para 36% em dois anos.
- Subiu em duas etapas (2021 e 2025): Branquinha, São José da Laje, Murici, Colônia Leopoldina (244 em 2023, 314 em 2025).

## Conclusão desta rodada
- **Não encontrei sinal de que reduziram o número de alunos avaliados** nos dados que temos; falta justamente a participação do Saeb do 5º ano.
- **Não encontrei fator observável** que explique os saltos. Programa, mudança de gestão de avaliação, política de aprovação ou ganho real de aprendizagem não estão nos dados, e não devem ser afirmados.
- O que se pode dizer com evidência: a melhora é **grande, aparece em três medidas, é sustentada em quatro dos casos e se concentra em Alagoas**. É destaque positivo **com ressalva**: "salto fora do padrão, confirmado por Saeb e alfabetização, causa não identificada, convém verificar com a rede".

## Regras candidatas (para a Fase 2)
- `salto_saeb`: variação de mais de 60 pontos em 4 anos no Saeb 5º, matemática, rede municipal.
- Classificar em **sustentado** (se mantém ou sobe na edição seguinte), **revertido** (cai mais de 30 pontos) ou **sem seguimento**.
- Texto sempre com "confirmado por mais de uma medida" ou "só em uma", e a causa dita como não identificada.
- Município com menos de 5 mil habitantes: avisar volatilidade (Olho d'Água Grande).

## Próxima rodada
03: Maceió em profundidade e contra as capitais e municípios grandes do país (o Saeb tem outras UFs), para ver se a estagnação é do município ou de um padrão de capitais.
