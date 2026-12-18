# Requisitos: salário dos profissionais da educação

## Objetivo
O contexto do município não tem salário de professor nem de quem apoia a sala (meta 17 do PNE ficou como lacuna). Trazer da base do NEES (RAIS e CAGED por município e ocupação) o número de vínculos e o salário médio de 50 ocupações (CBOs) da educação.

## Fonte
`dw.fa_caged_rais_cbo_empregos_ano` (base `soutec-dados-dev`, host `iorpbj9c-pg-dev.nees.ufal.br`; acesso por VPN, só leitura). Uma linha por município do empregador, ocupação (CBO) e ano. Brasil inteiro, 2018 a 2026, cerca de 4.600 a 4.900 municípios por ano em professor.
`vl_salario_medio_normalizado` é o salário **já normalizado para 40 horas semanais** (confirmado pelo usuário em 18/12); `vl_salario_medio` é o bruto.

## Ocupações (decisão de 18/12: A, B e C, 50 CBOs; D fica para depois)
| Grupo | CBOs |
|---|---|
| Professores | 231105, 231110, 231205, 231210, 231305 a 231340, 232105 a 232170, 331105, 331205, 332105, 239205 a 239225 |
| Apoio ao estudante | 331110 (auxiliar de desenvolvimento infantil), 334110 (inspetor de alunos), 334115 (monitor de transporte escolar), 261425 (intérprete de Libras), 515305 (educador social), 515325 (socioeducador) |
| Pedagógico e gestão | 239405, 239410, 239415, 239425, 239430, 131310, 131320, 251505, 261205, 252320 |

Em Alagoas, 2024: professores cerca de 50 mil vínculos (os de nível médio, 331205 e 331105, somam 15 mil); apoio ao estudante cerca de 11 mil; pedagógico e gestão cerca de 3,5 mil.
Ficam de fora (bloco D): merenda, limpeza, segurança e administrativo, porque a ocupação é genérica e a fonte não separa escola de outros órgãos. Também fora: ensino superior (234x) e cursos livres.

## Requisitos
1. **Indicadores em `observatorio.contexto_municipio`**, por município e ano, no mesmo formato das outras cargas. Por grupo: vínculos, salário médio (40 h) e salário médio (25 h). Por ocupação: vínculos e salário médio (40 h).
2. **25 horas** é o salário de 40 h × 25/40 (0,625), mostrado ao lado do de 40 h, com a conta explicada. Jornada de 25 h é a mais comum entre professores.
3. **Salário do grupo** é a média das ocupações ponderada pelos vínculos.
4. **Sigilo estatístico:** município com menos de 5 vínculos na ocupação não mostra salário (o vínculo mostra). Nunca zero: sem dado fica vazio.
5. **Total da UF e do Brasil** em `contexto_uf`, ponderado pelos vínculos.
6. **Aviso visível** no dicionário e na tela (decisão de 18/12: texto curto junto do número e o texto inteiro, com as hipóteses, no ícone de informação; os vínculos por município continuam publicados, com o aviso): média da RAIS e do CAGED; inclui rede privada e pública juntas; não é piso do magistério; quem trabalha como apoio sem CBO de educação não aparece.
7. **Carga repetível** (rodar duas vezes dá o mesmo resultado), sem tocar em outros esquemas; produção só com confirmação.

## Antes de carregar, decidir
- **Anos:** 2018 a 2025. 2026 é parcial e fica de fora. Preciso confirmar se 2025 já é RAIS fechada ou ainda estimativa do CAGED.
- **Salto de vínculos:** os vínculos de professor no Brasil passam de 1,22 milhão (2022) para 1,55 milhão (2023) e 1,96 milhão (2025). Em Alagoas, de 20 mil (2020) para 37 mil (2022). Não sei se é contratação ou mudança de cadastro; o dicionário avisa, e a tela não deve tratar como tendência até eu explicar.

## Fora desta versão
- Separar rede pública e privada (a tabela com CNAE só traz vínculos, sem salário).
- Bloco D (apoio operacional).
- Tela: aparece quando as abas do contexto lerem a tabela (spec 20261217-2000).

## Critérios de aceite
1. Maceió, 2024: vínculos e salário dos três grupos, conferidos contra a fonte.
2. Município com menos de 5 vínculos não mostra salário; nenhum zero na carga.
3. Salário de 25 h = salário de 40 h × 0,625 em todas as linhas.
4. Contagem e impressão digital por ano iguais nas duas cargas seguidas.
