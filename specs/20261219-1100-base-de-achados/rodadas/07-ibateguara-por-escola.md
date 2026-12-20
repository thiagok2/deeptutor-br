# Rodada 07: Ibateguara, escola por escola (anos iniciais, rede municipal)

Data: 19/12/2026. Banco local, só leitura. Fontes: `ideb_da_instituicao` (Ideb por escola, Inep), `instituicoes`, `censo_da_instituicao` (Censo Escolar, 2019 a 2024), mais a rodada 06. Esta é a única rodada dedicada a Ibateguara; o foco seguinte é Maceió.

## Quais escolas têm Ideb
O município tem 29 cadastros na rede municipal e estadual (inclusive 4 creches e 2 escolas extintas). Só **6 tiveram Ideb de anos iniciais em algum momento**, e só **4 em todas as edições**:
| Escola (Inep) | Zona | Matrículas anos iniciais 2023 | Ideb 2019 | 2021 | 2023 | 2025 |
|---|---|---|---|---|---|---|
| João Francisco de Araújo (27022846) | urbana | 290 | 5,8 | 7,8 | 9,8 | 10,0 |
| Pedro Veloso (27022870) | rural | 189 | 4,5 | 7,7 | 9,2 | 9,7 |
| Elisa Caldas (27047555) | urbana | 175 | 4,6 | 7,5 | 9,6 | 9,6 |
| Marly Farias Lessa (27215563) | urbana | 175 | 4,7 | 8,7 | 9,3 | 9,6 |
| Cícero de Góes Monteiro (27022579) | rural | 39 | 3,8 | sem | sem | sem |
| São Sebastião (27022820) | rural | 38 | 4,3 | sem | sem | sem |
As outras escolas são pequenas: cerca de 10 a 20 alunos nos anos iniciais cada, o que fica abaixo do mínimo de alunos para divulgar Ideb.

## O que as escolas mostram
1. **Não é efeito de composição.** As duas escolas que perderam o Ideb depois de 2019 eram as de nota mais baixa (3,8 e 4,3) e ficaram com menos alunos (54 para 27 e 61 para 33). Mas as quatro escolas que sobraram também subiram de forma enorme: média de 4,9 (2019) para 9,8 (2023). Tirar as duas fracas do cálculo explica pouco do salto.
2. **As quatro subiram juntas, em todas as zonas.** A rural Pedro Veloso foi de 4,5 para 9,7; as três urbanas foram de 4,6–5,8 para 9,6–10,0. Três escolas de portes e zonas diferentes subindo de forma quase idêntica não é o perfil de oscilação aleatória.
3. **Já em 2021 estava em 7,5 a 8,7** (ano de pandemia, quando o resto do estado e Maceió caíram).
4. **O Ideb de 2025 em 9,6 a 10,0 está no teto da escala.** A escala do Ideb vai até 10; escolas no teto não conseguem mais subir, e a comparação no tempo perde sentido.

## O que os dados não permitem concluir
- Se o aprendizado subiu tanto de verdade, ou se mudou quem faz a prova ou como a prova é aplicada. A cobertura do Saeb na rodada 06 é de 49% no município em 2023 (42% nas escolas urbanas, pela contagem do Saeb contra o Censo), mas a rodada 06 estimou a queda na cobertura sobre o município todo; **não consegui ligar as escolas do Saeb (anonimizadas) às escolas do Ideb**, então não sei se as quatro escolas avaliadas deixaram de avaliar parte dos seus alunos de 5º ano.
- A coluna `matriculas_ano_5` do Censo é confiável em 2023 (as quatro escolas somam 184, coerente com cerca de 915 alunos de anos iniciais divididos por 5), mas em 2024 cai para 69, enquanto o total dos anos iniciais fica estável. Provável mudança de preenchimento; **não usar `matriculas_ano_5` de 2024** sem explicar.

## Regras candidatas
- `escola_perdeu_ideb`: escola com Ideb em uma edição e sem divulgação nas seguintes; o texto conta quantas escolas deixaram de aparecer e quantos alunos elas tinham.
- `ideb_no_teto`: Ideb de 9,5 ou mais; texto: "no teto da escala; não há como comparar subida ou queda".
- `municipio_com_poucas_escolas_no_ideb`: menos de 5 escolas com Ideb; o Ideb do município é o de poucas escolas, não da rede.

## Conclusão para este caso
Ibateguara é **destaque positivo com ressalva forte**: quatro escolas subiram juntas, em zonas diferentes, em duas medidas do Inep; mas a cobertura do Saeb é baixa, o Ideb do município reflete só 4 de 29 estabelecimentos, e a causa não está nos dados. O caso fecha aqui. Não há rodada adicional prevista para Ibateguara.

## Próxima rodada: Maceió, no detalhe (piloto)
08: retrato de Maceió (rede municipal, estadual e federal; quantas escolas, matrículas, regiões), a série do Ideb e do Saeb desde 2005 e a posição entre as capitais.
09: escolas de Maceió, por etapa: quem está bem e quem está mal contra pares do mesmo perfil (`comparacao_*`), com a cobertura do Saeb por escola.
10: Maceió e o contexto: financiamento (gasto por aluno, VAAR), salário dos profissionais (RAIS), formação docente, tempo integral.
11: infantil (creche e pré-escola): atendimento, docentes, formação.
12: Maceió no tempo e contra capitais parecidas: o que melhorou de verdade, o que piorou, o que não dá para afirmar.
