# Rodada 23 — Inclusão sem acessibilidade, escola a escola (rede municipal de Maceió, Censo 2025)

Fonte: `censo_da_instituicao` (edição 2025) + `instituicoes`. Universo: 158 unidades municipais.

## Regra
`inclusao_sem_acessibilidade`: escola com matrícula de educação especial > 0 que declara **não ter** rampa e **não ter** banheiro acessível. Variantes: falta um dos dois; sem atendimento educacional especializado (AEE); sem sala de atendimento.

## Resultado
- As 158 unidades têm ao menos uma matrícula de educação especial (total 5.752).
- **55 escolas (35%) declaram não ter rampa nem banheiro acessível.** Elas somam **1.419 matrículas de educação especial (25%)**.
- 108 escolas (68%) não têm ao menos um dos dois itens; somam 3.352 matrículas de educação especial (58%).
- Sem rampa: 85. Sem banheiro acessível: 78. Sem AEE: 49. Sem sala de atendimento: 65.
- Só **38 escolas** declaram rampa, banheiro acessível e AEE ao mesmo tempo.
- Outros itens (de 158): corrimão 42, piso tátil 15, elevador 2, profissional de Libras 7, material de educação especial 28.

## Maiores casos (sem rampa nem banheiro acessível, por matrículas de educação especial)
| Escola | INEP | Matrículas | Educ. especial | AEE |
|---|---|---|---|---|
| EM Manoel Pedro dos Santos | 27037860 | 1.453 | 112 | sim |
| EM Prof.ª Hevia Valéria | 27219585 | 971 | 69 | sim |
| EM Dr. Henrique Equelman | 27034755 | 313 | 67 | não |
| EM Prof.ª Jarede Viana | 27046397 | 858 | 63 | sim |
| EM Cleto Marques Luz | 27036103 | 306 | 58 | sim |
| EM Hermínio Cardoso | 27038980 | 340 | 54 | sim |
| EEF Luiz Pedro da Silva | 27218155 | 499 | 54 | sim |
| CMEI Prof.ª Anne Cleide Pimentel | 27055671 | 1.341 | 36 | não |

(Hevia Valéria já aparece como uma das quatro escolas com queda forte no Saeb dos anos finais, rodada 12.)

## Cuidados (obrigatórios no texto)
1. O Censo é **declaratório**. "Não tem rampa" é o que a escola informou.
2. Escola térrea e sem desníveis pode não precisar de rampa. O dado não distingue. Dizer "declara não ter", nunca "descumpre".
3. Sem valor de nulos: nenhuma coluna veio vazia, o que sugere que "não" pode ser preenchimento padrão. Conferir em outra edição (2023) se os casos persistem antes de publicar.
4. A coluna `docentes_educacao_especial` é maior que zero nas 158 escolas, o que parece improvável. Não usar como indicador até esclarecer a definição.
5. Matrícula de educação especial inclui crianças com perfis muito diferentes; nem todas têm necessidade física de acessibilidade.
6. Comparação com outras capitais ainda não feita.

## Pendências
- Repetir com a edição 2023 e ver quais escolas mudam.
- Comparar com as capitais (percentual de escolas com educação especial sem rampa nem banheiro).
- Conferir `docentes_educacao_especial`.
