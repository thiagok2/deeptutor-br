# Tarefas: salário dos profissionais da educação

- [x] 1. Achar a fonte e as ocupações (A, B e C aprovadas em 18/12)
- [x] 2. Aprovar requisitos e design (18/12)
- [x] 3. Conferir 2025 (RAIS ou CAGED) e o salto de vínculos 2022-2023 (resultado no design)
- [x] 4. Carga no banco local (`rais.py`, staging e contexto); cobertura por município a decidir (ver design)
- [x] 5. Dicionário e catálogo (hipóteses de cobertura e de quebra em 2022 vão nos textos das telas; salários ganharam o campo corrigido pelo IPCA)
- [x] 6. Usuário valida (números conferidos contra a fonte em 18/12; texto do salário corrigido)
- [x] 7. Produção, com confirmação do usuário em 18/12/2026: só as linhas `rais_*` (1.196.802 em `contexto_municipio`, 18.490 em `contexto_uf`, 83 em `dicionario`), por `COPY` numa transação que para se já existir alguma. 39 s. Contagem (contexto_municipio 12.247.865 para 13.444.667) e impressão digital iguais às do local. Nada de `staging`.
