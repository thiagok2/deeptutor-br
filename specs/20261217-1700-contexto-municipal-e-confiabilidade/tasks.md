# Tarefas: confiabilidade do Ideb e contexto do município

- [x] 1. **Base comum e rendimento por escola:** `comum.py`, `fontes.py`, taxas 2025 (e 2023 de AL); conferir a 27013928. _Requisitos 1, 3 a 6; aceite 2._
- [x] 2. **Saeb e regras do Fundeb:** VAAR (com a edição do Saeb confirmada na norma) e níveis de proficiência por município. _Requisitos 1, 4, 5._
- [x] 3. **Gasto:** Siconfi e SIOPE de AL, três campos, sinal de valor estranho; conferir Maceió. _Requisitos 2, 7; aceite 1._
- [x] 4. **Programas sociais:** MDS, 2019 ao mais recente; conferir Maceió. _Requisito 2; aceite 1._
- [x] 5. **IBGE:** Censo 2022 e PIB. _Requisitos 1, 5._
- [x] 6. **Novos indicadores do Inep e secretário:** HAD, IED, ATU, DSU, vínculo, questionário. _Requisito 1._
- [ ] 7. **Publicar no observatorio e dicionário**, rodar duas vezes, cobertura por tabela. _Requisitos 6, 8; aceites 3 a 5._
- [ ] 8. **Correção pela inflação:** campo novo, já calculado, sem substituir o original, para os campos em dinheiro listados no `design.md`.
- [x] 7b. **Alfabetização (Criança Alfabetizada)** por município 2023–2025, metas 2024–2030 e UF: carregada no banco local (5.518 municípios; Maceió 39,23% / 41% / 50%).
- [ ] 10. **Dados citados nos planos (PME e PEE):** carregar o que falta da tabela do `design.md` (seção "Dados dos planos de educação"). Feito (local): população por idade simples e por faixa (0–3, 4–5, 6–14, 15–17, 18–24), matrículas por etapa e rede (Brasil, 2024) com EJA e educação especial, atendimento da creche e pré-escola, despesa sobre o PIB, adequação da formação docente 2023–2025 (grupos 1 e 5, por etapa, redes total, municipal e estadual). Totais do estado e do Brasil em `observatorio.contexto_uf` (IBGE por UF, matrículas e programas somados dos municípios, formação docente e alfabetização do Inep, despesa e gasto por aluno da rede estadual só de AL). Também carregados: anos de estudo e analfabetismo por faixa de idade e cor (Censo 2022), frequência escolar por cor e nascidos vivos 2015–2024 (Registro Civil do IBGE, no lugar do Sinasc). Falta: renda por faixa de idade, MUNIC (conselhos, plano de carreira), série de matrículas de anos anteriores, gasto estadual das outras UFs (segunda rodada).
- [ ] 11. **Indicadores oficiais do PNE como espinha** (seção do `design.md`). Feito (local): distorção idade-série 2023–2025 (município, UF, Brasil), estabelecimentos, turmas e docentes por etapa e rede (Sinopse 2024), taxa de escolarização com e sem deficiência e ensino médio dos 15 a 17 anos (Censo 2022). Falta: AEE e EJA integrada (o microdado aberto do Censo Escolar só traz escolas, sem matrícula por aluno; ver Sinopse), pós-graduação e formação continuada de docentes (sem fonte aberta por município), MUNIC, série de matrículas de anos anteriores.
- [x] 12. **Catálogo dos dados** (`conhecimento/catalogo.md`, gerado por `catalogo.py` a partir de `segmentos.py`): áreas, grupos, fontes, cobertura e o que falta.
- [ ] 9. **Produção**, só com confirmação.

## Segunda rodada (depois desta)
- **Feito:** Siconfi do Brasil de 2023 a 2025 pelos arquivos do Finbra (`finbra.py`; download manual por causa do captcha;
  conferido contra a API em Alagoas: valores idênticos). Gasto por aluno do Brasil em 2024 (matrículas da Sinopse) e 2025 (Censo).
- **Falta:** Finbra de 2019 a 2022 (baixar os arquivos); Sinopse de cada ano para as matrículas e a série do gasto por aluno;
  SIOPE dos outros anos e do Brasil; Siconfi dos estados fora de Alagoas (`uf_tesouro.py` só carrega AL).

## Em aberto, sem travar as tarefas
- **Prova de repetição completa (tarefa 7):** encerrada no SIOPE porque o serviço do FNDE leva até 10 min por chamada. Refazer `rodar_tudo.sh` duas vezes e comparar o conteúdo quando o serviço responder; aproveitar para carregar o SIOPE de 2019–2023 e 2025.
- **SIOPE de 2019 a 2023 e 2025:** o serviço do FNDE estava fora do ar em 17/12 (só 2024 carregado). Rodar `siope.py` de novo.
- Percentual de participação no Saeb por município: não achado nos arquivos abertos. Dá para pedir ao Inep pelo Fala.BR
  ou olhar no Sistema Saeb com a secretaria de Maceió.
- Como o FNDE monta o indicador do SIOPE: perguntar ao FNDE, se o número dele for usado em público.
- Sem declaração ao Tesouro em AL: 2707701 em 2020 e 2701506 em 2022.
- Alguns municípios entregaram a declaração sem a função Educação (4 em 2019, 3 em 2021, 1 em 2020, 2022 e 2024):
  ficam sem gasto, não com zero.
- Programas sociais: dezembro de cada ano (2026: outubro, último mês completo). Falta o percentual sobre a população (vem
  com o IBGE, tarefa 5). Valor médio de 2020 é distorcido pelo Auxílio Emergencial (Maceió: R$ 16); não usar. A taxa de
  frequência acompanhada não vem em 2021 e 2022.
- IBGE: 63 indicadores de 2022 e PIB de 2019 a 2023. Os percentuais de tempo de deslocamento somam um pouco menos de 100
  (Maceió: 98,3). Na tarefa 7, calcular programas sociais sobre a população de 2022.
- Indicadores do Inep por escola: 2023 (AL) e 2025 (Brasil). Vínculo: Sinopse 2024, rede municipal. Questionário: 2023.
- Gasto está em reais de cada ano, sem correção pela inflação: corrigir antes de comparar anos.
