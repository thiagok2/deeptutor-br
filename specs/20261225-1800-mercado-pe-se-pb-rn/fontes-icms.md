# Fontes do ICMS educacional (tarefa 5)

> Levantado em 25/12/2026. Arquivos baixados em `deeptutor-br/fontes/icms_<uf>/`. "Parte" = fatia da cota municipal do
> ICMS (os 25% que o Estado entrega aos municípios) repartida pelo critério de educação.

| UF | Parte | Índice | Lei vigente | Índice por município | Arquivo |
|---|---|---|---|---|---|
| AL | 18% (2026) | IQEAL | Lei 5.981/1997 com Lei 9.763/2025 | sim, portaria da Sefaz-AL (PDF) | `icms_al/` (já carregado) |
| PE | **18% a partir de 2026** (14% em 2024, 16% em 2025) | IDE, Índice de Desempenho da Educação (aprendizagem, equidade, vagas em creche e pré-escola, tempo integral no fundamental, com o nível socioeconômico) | Lei 10.489/1990, art. 2º, II, h, 7, na redação da Lei 18.425/2023 | **sim**: Portaria SF 101/2025 (indicadores para 2026), coluna "Índice de Desempenho da Educação – IDE", em participação (184 municípios, soma 1). Portaria SF 096/2024 traz o de 2025. Índice final: Portaria SF 167/2025 | `icms_pe/Port101_2025.htm`, `Port096_2024.htm`, `Port167_2025.htm`, `Lei10489_90.htm` |
| SE | **18%** (CQSoc = 18% IQE + 3% IQS + 4% parte fixa; 75% fica no valor adicionado) | IQE = 0,95 IMA (melhora da aprendizagem no Saese, 2º e 5º anos, e aprovação) + 0,05 IAE (equidade pelo Inse), a partir da distribuição de 2027 | Lei 8.628/2019 (ICMS-Social), Leis 9.090/2022 e 9.509/2024; Dec. 40.540/2020 | **sim**: planilha oficial "Resultado ICMS Social 2026 completo", aba "1. RESULTADO RESUMIDO" (IQEi em participação e coeficiente × 18%), com o cálculo aberto nas abas 2 e 3. Há trava de ±25% de variação ao ano no CQSoc. Portaria Sefaz 356/2025 (definitivos de 2026); provisórios de 2027 na Portaria 372/2026 | `icms_se/Resultado-ICMS-Social-2026-completo.xlsx`, `Portaria-356-2025.pdf` |
| PB | **18%** (65% valor adicionado, 18% melhoria da educação, 17% fator populacional) | Índice de Melhoria da Educação (IQE: aprovação do 1º ao 5º ano e Siave-PB; exige adesão ao Integra Educação e ao Alfabetiza Mais Paraíba) | Lei 12.373/2022, Dec. 45.139/2024 (citados nas portarias); Lei 9.674/2022 (MEC) | **sim**: anexo da Portaria 162/2025 (IPM 2026 definitivo), colunas "Índ. Melhoria da Educação (%)" e "18% do Índ. Melhoria Educ." (PDF com texto, 7 páginas) | `icms_pb/IPM-2026-definitivo.pdf` |
| RN | **10%** (4% IMATIN, 3% IMALFA, 2% IMOEJA, 1% IMNSE) | IMATIN (aumento de matrículas na educação infantil), IMALFA (variação do Ideb dos anos iniciais), IMOEJA (matrículas de EJA), IMNSE (Inse) | Lei 11.253/2022 com Lei 11.657/2023; Dec. 33.438/2024 | **sim**: Portaria-SEI 6605/2026 da SEEC, DOE-RN de 05/11/2026 (republicada), Anexo Único, para 2027. Baixado em texto pela rota pública do Diário (`https://diariooficial.cepe.com.br/diariooficial/public/buscarMateria?codigoMateria=387033`, salvo em `fontes/icms_rn/materia_387033.json`): 167 municípios, IPM-Educação soma 100 (Natal 6,14%, Mossoró 2,07%, Parnamirim 1,95%). Sem índice final por município: a cota em reais vem do repasse do governo do estado na MSC (conta 6.2.1.3.1.02, R$ 2,35 bi em 2025) | carregado 25/12 |

## O que isso muda no modelo (§4.2 do design)

- Todos os 4 estados dão o índice como **participação do município** (soma 1 ou 100%), não como nota com escala
  própria, como no IQEAL. Então `icms_nota_educacional` é a participação. O "passo" de AL (0,01 de IQEAL) vira, nos
  outros estados, **1 ponto percentual de participação a mais**, ou outro rótulo, definido por estado na regra.
- PB, PE e SE repartem 18%, como AL. O RN reparte 10%.
- SE tem trava de ±25% ao ano. O ganho estimado pela participação é um teto e a regra precisa avisar isso.
- O "retorno da melhoria" em reais (R3.3) sai igual em todos: cota do ICMS do município no ano anterior (MSC) ÷
  índice final do município × parte educacional × participação.

## Fontes
- PE: [Lei 10.489/1990](https://www.sefaz.pe.gov.br/Legislacao/Tributaria/Documents/legislacao/Leis_Tributarias/1990/Lei10489_90.htm), [Portaria SF 101/2025](https://www.sefaz.pe.gov.br/Legislacao/Tributaria/Documents/Legislacao/Portarias/2025/Port101_2025.htm), [Portaria SF 167/2025](https://www.sefaz.pe.gov.br/Legislacao/Tributaria/Documents/Legislacao/Portarias/2025/Port167_2025.htm)
- SE: [ICMS Social, apuração 2025](https://icmssocial.se.gov.br/resultados-e-controle-social/apuracao-dos-resultados-em-2025/), [planilha completa 2026](https://icmssocial.se.gov.br/wp-content/uploads/2026/01/Resultado-ICMS-Social-2026-completo.xlsx), [resultados 2026 (provisórios de 2027)](https://icmssocial.se.gov.br/resultados-2026/)
- PB: [Portaria 162/2025](https://www.sefaz.pb.gov.br/legislacao/382-portarias/portarias-2025/16718-portaria-n-00162-2025-sefaz)
- RN: [Decreto 33.438/2024](https://www.legisweb.com.br/legislacao/?id=456716), [notícia da Portaria-SEI 6605/2026](https://atlaspublico.com.br/estados/rn/noticias/secretaria-de-educacao-do-rn-divulga-indices-definitivos-de-99336)
