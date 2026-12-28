# Relatório final da cobertura de questões (spec 20261228-1400, tarefa 15)

Gerado em 28/12/2026 a partir do banco local, com `scripts/cobertura_questoes.py --todos` e `--ano/--componente` para os anos leves. Os detalhes por descritor estão nos arquivos `<comp>-<n>ano.md` desta pasta.

## Situação por ano

| Ano | Comp. | Descritores | Abaixo da meta | Faltam | Ativas no banco | Novas (TUTOR_NOVO) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 3º | MT | 28 | 0 | 0 | 219 | 219 |
| 3º | LP | 24 | 0 | 0 | 187 | 187 |
| 4º | MT | 28 | 0 | 0 | 206 | 206 |
| 4º | LP | 27 | 0 | 0 | 211 | 211 |
| 5º | MT | 28 | 0 | 0 | 291 | 204 |
| 5º | LP | 15 | 0 | 0 | 195 | 96 |
| 6º | MT | 34 | 0 | 0 | 261 | 261 |
| 6º | LP | 23 | 0 | 0 | 184 | 184 |
| 7º | MT | 34 | 0 | 0 | 252 | 252 |
| 7º | LP | 20 | 0 | 0 | 160 | 160 |
| 8º | MT | 27 | 0 | 0 | 211 | 211 |
| 8º | LP | 20 | 0 | 0 | 160 | 160 |
| 9º | MT | 37 | 0 | 0 | 1 090 | 257 |
| 9º | LP | 21 | 0 | 0 | 1 136 | 113 |

## Leitura

- Anos leves (3º, 4º, 6º, 7º, 8º): todos os descritores com a meta de questões distintas e os níveis cobertos (R5). Quinzenas ligadas e conferidas (`montar_quinzenas.py --conferir` sem diferença).
- Anos de prova: **P7 atendido** (28/12, rodada final). Todos os descritores com 8 ou mais distintas e todos os níveis da faixa cobertos.
  - `niveis.json`: D20 do MT 9º passou de 2–4 para 3–4 e D34 de 4–6 para 5–6 (ok do Thiago), porque a escala não cita essas habilidades abaixo do N3 e do N5.
  - Por nível: MT 9º `9ano/cob-10-mt` (N9-MT-242..257, 16), MT 5º `5ano/cob-08-mt` (N5-MT-191..204, 14), LP 5º `5ano/cob-04-lp` (N5-LP-081..096, 16). Duas candidatas por vaga, para o caso de o juiz mudar o nível.
  - LP 9º (tarefa 11a): `9ano/cob-01..05-lp` (N9-LP-001..113), 113 questões, cada uma com texto próprio; 6 com tirinha ou charge em SVG.
  - Resolução cega certa em todas; ajustes do juiz aplicados (alternativa correta mais longa, nível baixo para a faixa, distratores fracos, nota com letra trocada pelo embaralhador).

## Testes

`pytest` dos módulos tocados (banco de questões, cobertura, especialistas por ano, livros de questões, pedido de questões, questões na sessão, quinzena): 117 passaram.
