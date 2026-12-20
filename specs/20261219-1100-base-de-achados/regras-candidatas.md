# Regras candidatas de achado (consolidação das rodadas 01 a 13)

Data: 19/12/2026. Entrada para a Fase 2 (consolidação) e para o `design.md`. Cada regra tem nome, definição, limiar inicial, sinal, a ressalva obrigatória no texto e a rodada de origem. Os limiares são pontos de partida e devem ser testados em Alagoas inteira antes de fixar.

## Princípios que valem para todas as regras
1. **Dois pares, sempre:** mesma UF (ou mesmo estado) e Brasil de perfil parecido (rede, etapa, porte, nível socioeconômico) ou, para municípios grandes, as capitais. O texto diz quando os pares discordam e por quê (rodadas 03 e 09).
2. **Mediana, não média**, em comparações de grupo; **grupo mínimo de 10**, abaixo disso não há veredito.
3. **Todo achado cita valor, ano, fonte e a ressalva do dicionário.**
4. **Medida e cobertura:** achado de Saeb e Ideb diz a cobertura (alunos avaliados ÷ alunos da série) quando houver (rodada 06); sem cobertura, diz que não há.
5. **Dizer o que não se conclui:** causa, política e programa não estão nos dados.
6. **Escola ou município pequeno** (menos de 100 alunos na etapa, ou menos de 5 mil habitantes) leva aviso de volatilidade.
7. **Ideb em 9,5 ou mais** está no teto da escala: sem leitura de subida ou queda.

## Regras de resultado (aprendizagem e fluxo)
| Regra | Definição e limiar inicial | Sinal | Ressalva obrigatória | Rodada |
|---|---|---|---|---|
| `ideb_sobe_so_por_fluxo` | Ideb sobe 0,2 ou mais; Saeb (média MT e LP) varia menos de 3 pontos ou cai; aprovação sobe | Negativo moderado | A aprovação melhor pode ser retenção menor legítima ou promoção sem aprendizagem; os dados não separam | 08 |
| `nota_cai_fluxo_sobe` | Saeb cai mais de 5 pontos e aprovação sobe mais de 3 pontos; Ideb estável ou subindo | Negativo forte | Idem; o Ideb não mostra a queda | 08 |
| `ideb_sobe_com_nota_e_fluxo` | Ideb, Saeb e aprovação sobem juntos | Positivo | Cobertura do Saeb | 13 |
| `salto_de_aprovacao` | Aprovação sobe mais de 8 pontos em uma edição | Neutro (a explicar) | Sem explicação nos dados | 13 |
| `queda_clara` | Saeb cai mais de 10 pontos em 4 anos partindo de acima da mediana do estado | Negativo | Município pequeno oscila | 05 |
| `ideb_no_teto` | Ideb 9,5 ou mais | Neutro | Teto da escala | 07 |

## Regras de salto atípico (cuidado com o dado)
| Regra | Definição | Sinal | Ressalva | Rodada |
|---|---|---|---|---|
| `salto_saeb` | Saeb 5º ano mais de 60 pontos em 4 anos (município) | Neutro até classificar | Causa não identificada | 02 |
| `salto_sustentado` | `salto_saeb` e valor se mantém ou sobe na edição seguinte | Positivo com ressalva | Ver cobertura | 02 |
| `salto_revertido` | `salto_saeb` e queda de mais de 30 pontos depois | Neutro | Volatilidade | 02 |
| `salto_confirmado_em_duas_etapas` | Salto do 5º ano **e** alfabetização (2º ano) acompanham | Positivo com ressalva | Ver cobertura | 05 |
| `salto_em_uma_so_medida` | Só o 5º ano ou só a alfabetização | Neutro | Etapas divergem | 05 |
| `cobertura_saeb` | Presentes no Saeb ÷ alunos da série no Censo, por município | Aviso | Abaixo de 60%: o resultado vale para parte da rede | 06 |
| `salto_com_cobertura_baixa` | `salto_saeb` e cobertura abaixo de 60% | Neutro | "Salto em parte da rede" | 06 |
| `escola_perdeu_ideb` | Escola com Ideb em uma edição e sem divulgação depois | Aviso | Diz quantas escolas e alunos | 07 |
| `divergencia_de_medidas` | Mais de 40 posições de diferença no estado entre Saeb 5º e alfabetização | Neutro | Etapas diferentes, origem diferente | 05 |

## Regras de posição
| Regra | Definição | Sinal | Ressalva | Rodada |
|---|---|---|---|---|
| `lugar_entre_capitais` | Posição de 1 a N entre as capitais por indicador, com o N daquela edição e o sentido (maior melhor ou pior) | Pelo sentido | N muda entre edições | 08, 10 |
| `ponto_fora_do_padrao` | Valor a mais de 1,5 amplitude interquartílica da mediana das capitais | Pelo sentido | Dado direto do Inep | 10 |
| `escola_abaixo_dos_pares` / `escola_acima_dos_pares` | Veredito do grupo de perfil parecido (Brasil e UF), com tamanho do grupo | Pelo sentido | Só 2025; cita os dois pares | 09 |
| `parado_como_grandes_cidades` | Variação 0 ou negativa e a maioria das grandes cidades também parada | Neutro | O par muda o veredito | 03 |

## Regras de trajetória (escola)
| Regra | Definição | Sinal | Ressalva | Rodada |
|---|---|---|---|---|
| `escola_em_queda` | Ideb cai 0,8 ou mais entre duas edições | Negativo | Escola pequena oscila | 09 |
| `escola_em_alta_sustentada` | Ideb sobe 0,5 ou mais em duas edições seguidas, sem queda | Positivo | Cobertura não disponível por escola | 09 |
| `escola_pequena` | Menos de 100 alunos na etapa | Aviso | Volatilidade | 09 |
| `municipio_com_poucas_escolas_no_ideb` | Menos de 5 escolas com Ideb | Aviso | O Ideb do município é o de poucas escolas | 07 |

## Regras de contexto e oferta
| Regra | Definição | Sinal | Ressalva | Rodada |
|---|---|---|---|---|
| `variacao_oferta_por_rede` | Matrículas por rede e etapa em 2019, 2022 e 2025 com variação | Pelo sentido | Rede privada pode migrar | 11 |
| `ultimo_lugar_entre_capitais` | Posição última | Negativo | Denominador de 2022 | 11 |
| `meta_pne_creche` | Atendimento em creche contra 50% | Pelo sentido | Meta a confirmar em fonte oficial | 11 |
| `salario_com_ressalva_rais` | Salário e vínculos RAIS sempre com a razão vínculos ÷ docentes do Censo e o aviso de quebra em 2022 | Aviso | RAIS mistura redes | 10 |
| `gasto_por_aluno` | Gasto liquidado por aluno em R$ corrigidos, com série e posição | Pelo sentido | Inclui inativos; declarado pelo município | 10 |

## Regras do ensino médio e dos federais
| Regra | Definição | Sinal | Ressalva | Rodada |
|---|---|---|---|---|
| `turmas_grandes` | Média de mais de 35 alunos por turma no grupo | Negativo | Média do grupo | 13 |
| `federal_sem_ideb` | Campus sem Ideb divulgado | Aviso | Mostra o rendimento no lugar | 13 |
| `campus_com_aprovacao_em_queda` | Aprovação cai mais de 5 pontos entre 2019 e 2025 | Negativo | Modalidades mistas | 13 |

## Relevância (ordenação dos achados)
Proposta inicial, a testar: relevância = sinal forte (negativo ou positivo com confiança alta) > sinal moderado > neutro > aviso. Dentro do mesmo nível, ordenar por distância à mediana do par (em amplitudes interquartílicas) e por número de alunos afetados.

## Conferências antes de fixar (Fase 2)
1. Rodar cada regra em Alagoas inteira (102 municípios) e ver quantos achados saem por regra; regra que dispara em mais de 40% dos municípios precisa de limiar mais alto.
2. Conferir à mão três achados por regra contra o banco.
3. Rodar duas vezes e comparar o resultado (reprodutibilidade).
4. Validar com o usuário o tom e a ressalva de cada regra com sinal negativo.

## Regras acrescentadas após as rodadas 14 a 19 (Maceió)
- `participacao_baixa`: participação do Saeb abaixo de 80% na edição; marcar a edição como frágil.
- `participacao_abaixo_dos_pares`: participação do município abaixo da mediana dos pares na mesma edição.
- `serie_comparavel`: só comparar edições com participação aceitável e número de escolas parecido.
- `queda_concentrada`: queda do município explicada por poucas escolas grandes (dar o número de escolas e de alunos).
- `queda_sem_compensacao` e `queda_mascarada_por_fluxo`: Saeb cai enquanto aprovação sobe e o Ideb fica estável.
- `queda_de_aprendizado_com_fluxo_alto`: Ideb cai com aprovação alta (queda é de Saeb).
- `escola_referencia_na_rede`: escola acima dos pares do Brasil com subida contínua.
- `serie_instavel`: aprovação ou Ideb com variações grandes entre edições; cautela com tendência.
- `veredito_depende_do_grupo`: veredito muda entre pares do Brasil, de Alagoas e de mesmo INSE; dizer qual.
- `etapas_divergem_na_mesma_escola`: uma etapa sobe e outra cai.
- `dado_improvavel_no_censo`: variação acima de 3 vezes entre censos consecutivos (ex.: 11 para 78 salas); não usar.
- `ideb_sobe_so_por_fluxo` vale também para ensino médio e rede estadual.
- `escola_de_ingresso_seletivo`: colégios militares ou seletivos não servem de referência de pares.
- `rede_da_capital_abaixo_do_estado`: rede estadual da capital com Saeb abaixo da tendência da rede estadual da UF.
- `posicao_alta_mas_em_queda`: pior posição entre as capitais, mas indicador melhorando (distorção).
