# Design: salário dos profissionais da educação

## Carga
`scripts/observatorio/contexto/rais.py` (backend sis2tea), no padrão de `inep_alfabetizacao.py`: lê a fonte, grava `staging.inep_rais_municipio` (linha bruta por município, CBO e ano; prefixo `inep_` já permitido em `comum.gravar`) e `observatorio.contexto_municipio` / `contexto_uf`. Fonte nova no `catalogo.py` e textos no `dicionario_textos.py`; entra no `rodar_tudo.sh`.
Conexão de leitura da fonte por variável `ORIGEM_RAIS` (nunca no repositório). Consulta feita no servidor, já filtrada pelas CBOs e pelos anos, para trazer só as linhas necessárias (50 CBOs × 4,7 mil municípios × 8 anos).

## Indicadores
`rais_<grupo>_vinculos`, `rais_<grupo>_salario_40h`, `rais_<grupo>_salario_25h`, e por CBO `rais_<cbo>_vinculos`, `rais_<cbo>_salario_40h`. Grupos: `professores`, `apoio_estudante`, `pedagogico_gestao`. Fonte: "RAIS e CAGED (via base do NEES)". O de 25 h é derivado e marcado assim no dicionário.
Salário de 40 h = `vl_salario_medio_normalizado`; do grupo, média ponderada por `total_empregados`. Linha com menos de 5 vínculos grava só os vínculos.

## Pontos a conferir na carga
- Município da linha é o do empregador (`co_municipio`); o do trabalhador vem nulo.
- Códigos de município com 7 dígitos, como `observatorio.municipios`; os que não existirem lá são descartados e contados.
- Rodar a consulta de vínculos por ano e CBO antes de gravar e comparar o salto de 2022 a 2023 com a série nacional.

## Conferência de 18/12 (tarefa 3)
- **2025 é RAIS, não estimativa do CAGED.** `staging.tb_rais` tem microdados por vínculo de 2025 (91,7 milhões; 60,7 milhões ativos em 31/12, contra 57,8 milhões em 2024). **2026 em `fa_caged_rais_cbo_empregos_ano` é cópia de 2025** (admissões e demissões idênticas: 33.847.830 e 31.000.990), então não entra. Decisão: 2018 a 2025.
- **O salto de vínculos é mudança de cobertura, não de quadro.** Docentes do Censo Escolar (`docentes_basica_total`, Brasil): 2,36 milhões (2019) a 2,56 milhões (2025), +8%. Vínculos de professor na RAIS (CBO 2311, 2312, 2313, 2321, 3311, 3312, Brasil): 3,43 milhões (2018) a 5,23 milhões (2025), +52%. A razão RAIS/Censo vai de 1,4 (2019 a 2021) a 1,55 (2022), 1,79 (2023), 1,93 (2024) e 2,04 (2025). Em Alagoas, o Censo vai de 37 mil a 40,5 mil docentes e a RAIS de 20 mil (2020) a 46 mil (2025, só 231x a 233x). O crescimento está nos vínculos que não são CLT (estatutários e outros: 2,56 para 4,05 milhões); os CLT por prazo indeterminado crescem 0,81 para 1,06 milhão. Leitura provável: a rede pública passou a ser declarada de forma mais completa (eSocial); não confirmado em fonte oficial.
- **Efeito no salário:** a série tem quebra em 2022 (Brasil, média de 40 h: 4.230 em 2021, 4.953 em 2022, mistura de reajuste e de entrada de vínculos públicos).
- **Consequências para a carga:** (1) vínculos da RAIS não são número de professores (um professor com dois vínculos conta duas vezes; Censo é a referência de quantidade); (2) dicionário e tela avisam que a série de vínculos e de salário tem quebra a partir de 2022 e não deve ser lida como tendência; (3) a comparação entre municípios no mesmo ano continua válida.

### Correção (18/12, a pedido do usuário: de onde vem a diferença entre Censo e RAIS)
A razão de 1,4 a 2,0 comparava o **total de vínculos que passaram pelo ano** (inclui quem entrou e saiu) com os docentes do Censo. Parte da diferença é rotatividade: contratos temporários e substituições contam como vínculos separados. Comparando com a coluna `total_estavel` (que parece ser o vínculo que permanece, mas a fonte não documenta; confirmar), a razão sobre o Censo fica em 0,99 (2019), 1,02 (2020), 1,00 (2021), 0,96 (2022), 1,10 (2023), 1,16 (2024) e 1,29 (2025). Ou seja: o nível antes de 2023 bate com o Censo; o que sobra é o aumento depois de 2022, que a rotatividade não explica. Decisão pendente: qual coluna é a "quantidade de vínculos" que mostramos.

## Carga local de 18/12 (tarefa 4) e o que ela mostrou
- Série final: 23 indicadores (3 grupos, 4 etapas dos professores e 16 ocupações de apoio e de pedagógico e gestão). As 34 CBOs de professor por disciplina ficam só em `staging.rais_educacao_municipio`, porque o salário não deve variar por disciplina. 790.716 valores em `contexto_municipio` (2018 a 2025), 589.005 linhas de origem, 101 descartadas por município fora da base. Vínculos = `total_estavel`.
- Aceite: nenhum zero nem nulo; 25 h = 40 h × 0,625 em todas as linhas; nenhum salário com menos de 5 vínculos; rodar duas vezes dá a mesma impressão digital (`f914178a...`, 790.716 linhas).
- **Problema de cobertura por município (2025, 5.001 municípios com 50 docentes ou mais no Censo):** vínculos de professor da RAIS ÷ docentes do Censo: abaixo de 50% em 1.125 (22%), entre 50% e 150% em 3.615 (72%), acima de 150% em 240 (5%), 21 sem vínculo. Exemplos em Alagoas: Maceió 2,49 (20.847 contra 8.375), Girau do Ponciano 0,00 (1 contra 902), São Miguel dos Campos 0,18, Campo Alegre 0,31.
- **Causa provável:** a RAIS conta o vínculo no município do empregador (`co_municipio`; o do trabalhador vem nulo). Professor da rede estadual aparece onde fica o CNPJ da secretaria (a capital), e prefeituras que não declaram direito ou declaram por outro órgão aparecem com poucos vínculos. Não confirmado.
- **Consequência:** o salário médio do município é a média de quem foi declarado ali, e o número de vínculos não é o número de professores do município. Aviso obrigatório; decidir se publicamos vínculos por município (proposta: só o salário e a razão sobre o Censo como medida de cobertura).
