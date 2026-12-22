# Design: ranking das redes pelo ganho com o resultado

## Backend (`sis2tea-backend`)

`plano.municipais_do_estado` (rota `GET /ufs/{uf}/plano/municipais`) ganha, por rede:

- `recebido_2023`: VAAR de 2023 (`vaar_da_rede`).
- `ideb_af_2019`, `ideb_af_2025`: Ideb dos anos finais da rede municipal.
- `adequado_5_2019`, `adequado_5_2025`: % de alunos com aprendizado adequado no 5º ano, média de português e matemática, com os cortes de `comparar.SAEB_CORTE` (200 e 225), a partir de `saeb_do_municipio` (rede municipal).

Uma consulta a mais para o Saeb do estado inteiro, calculada em Python; o resto entra na consulta que já existe.

## Frontend (`sis2tea-frontend`)

- `RankingDoGanho` (em `GanhoDaRede.tsx`) substitui `RedesQueGanham`: tabela com cabeçalhos que ordenam (`aria-sort`), a posição recalculada, barra só no critério escolhido, "Comparar" (`BotaoComparar`) em cada linha.
- Os critérios são uma lista (rótulo, valor da linha, formato, termo do glossário), para acrescentar outro sem mexer na tabela.
- Sem dado vai para o fim em qualquer ordem.
- Tipos em `api.ts` (`MunicipioDoPlano`).

## Testes

- Backend: os campos novos vêm para Alagoas, com o Saeb entre 0 e 100.
- Frontend: ordenar por outra coluna muda a ordem e a posição; sem dado fica no fim; "Comparar" está em cada linha; toda tabela rola.
