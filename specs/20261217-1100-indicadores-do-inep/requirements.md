# Requisitos: indicadores do Inep por escola

## Objetivo
Explicar melhor as diferenças entre escolas, para a tela e para a base de conhecimento do gestor. O Censo que temos descreve prédio e quantidades; faltam o contexto das famílias, os professores e a trajetória dos alunos.

## Indicadores
| Indicador | O que diz | Arquivo do Inep (`download.inep.gov.br/informacoes_estatisticas/indicadores_educacionais/`) |
|---|---|---|
| Nível socioeconômico (Inse) | condição das famílias dos alunos | `2023/nivel_socioeconomico/INSE_2023_escolas.xlsx` |
| Adequação da formação docente (AFD) | aulas dadas por quem é formado na disciplina | `2025/AFD_2025_ESCOLAS.zip` |
| Regularidade do corpo docente (IRD) | permanência dos professores na escola | `2025/IRD_2025_ESCOLAS.zip` |
| Complexidade de gestão (ICG) | porte, turnos e etapas, em 6 níveis | `2025/ICG_2025_ESCOLAS.zip` |
| Distorção idade-série (TDI) | alunos com 2 anos ou mais de atraso | `2025/TDI_2025_ESCOLAS.zip` |

Conferido em 17/12: os cinco arquivos abrem e a escola 27013928 está em todos. Código da escola em `CO_ENTIDADE` (`ID_ESCOLA` no Inse).
Cobertura nas 91 escolas municipais de Maceió com fundamental ou médio: Inse e complexidade 91, regularidade 90, formação e distorção 86.
O Inse só existe para escolas avaliadas no Saeb (39% de todas as escolas com matrícula no país, incluídas as só de educação infantil).

## Requisitos
1. **Carga:** tabela nova no esquema `observatorio`, por escola e ano, gerada por script que pode ser rodado de novo, sem tocar em outros esquemas.
2. **Alcance:** Brasil no ano mais recente; para Alagoas, também 2023 (Inse: 2021 e 2023).
3. **Sem dado:** fica vazio, nunca zero.
4. **Inse na comparação:** Ideb, aprendizagem e aprovação ganham uma segunda posição, entre escolas parecidas **também no nível socioeconômico**. A posição atual continua.
5. **Totais:** município, estado e Brasil, ponderados pelos alunos, com a quantidade de escolas que têm o dado.
6. **Tabela de posições:** guardar só Ideb, aprendizagem, aprovação, alunos por turma e por professor, índice e total de técnicos. Grupos de infraestrutura e setores são calculados na consulta.
7. **Fonte visível:** cada número diz o ano e que é do Inep. O Inse é de 2023.

## Fora desta versão
- Correlações e a análise "o que as melhores têm em comum" (spec seguinte).
- Tela e arquivos `.md`.
- Produção: só com confirmação, depois da validação no banco local.

## Decisão para aprovar
**Inse junto dos grupos** (requisito 4): proposto como segunda posição, sem substituir a primeira, para os grupos não ficarem pequenos demais.

## Critérios de aceite
1. A escola 27013928 mostra os cinco indicadores, conferidos contra as planilhas do Inep.
2. As 158 escolas municipais de Maceió têm a cobertura informada: quantas têm cada indicador.
3. Rodar duas vezes dá o mesmo resultado.
