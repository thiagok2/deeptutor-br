# Relatório final da cobertura de questões (spec 20261228-1400, tarefa 15)

Gerado em 28/12/2026 a partir do banco local, com `scripts/cobertura_questoes.py --todos` e `--ano/--componente` para os anos leves. Os detalhes por descritor estão nos arquivos `<comp>-<n>ano.md` desta pasta.

## Situação por ano

| Ano | Comp. | Descritores | Abaixo da meta | Faltam | Ativas no banco | Novas (TUTOR_NOVO) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 3º | MT | 28 | 0 | 0 | 219 | 219 |
| 3º | LP | 24 | 0 | 0 | 187 | 187 |
| 4º | MT | 28 | 0 | 0 | 206 | 206 |
| 4º | LP | 27 | 0 | 0 | 211 | 211 |
| 5º | MT | 28 | 7 | 7 | 277 | 190 |
| 5º | LP | 15 | 6 | 9 | 179 | 80 |
| 6º | MT | 34 | 0 | 0 | 261 | 261 |
| 6º | LP | 23 | 0 | 0 | 184 | 184 |
| 7º | MT | 34 | 0 | 0 | 252 | 252 |
| 7º | LP | 20 | 0 | 0 | 160 | 160 |
| 8º | MT | 27 | 0 | 0 | 211 | 211 |
| 8º | LP | 20 | 0 | 0 | 160 | 160 |
| 9º | MT | 37 | 7 | 10 | 1 074 | 241 |
| 9º | LP | 21 | 21 | 113 | 1 023 | 0 |

## Leitura

- Anos leves (3º, 4º, 6º, 7º, 8º): todos os descritores com a meta de questões distintas e os níveis cobertos (R5). Quinzenas ligadas e conferidas (`montar_quinzenas.py --conferir` sem diferença).
- Anos de prova, MT 9º, MT 5º e LP 5º: todos os descritores têm 8 ou mais questões distintas. As 26 que faltam (10 + 7 + 9) são só de distribuição pelos níveis da escala do Saeb: o juiz mudou o nível de questões escritas para esses níveis. Elas não foram declaradas lacuna (nenhuma foi reprovada 3 vezes), então **o P7 ainda não fecha**.
  - MT 9º: D20 n2 ×3, D34 n4 ×2, D26 n6, D29 n7, D11 n5, D14 n6, D37 n3. Proposta pendente: tirar D20 n2 e D34 n4 de `niveis.json`, porque a escala não cita a habilidade nesses níveis.
  - MT 5º: D14 n4, D17 n8, D19 n4, D1 n4, D2 n4, D5 n5, D8 n7.
  - LP 5º: D1 n5, D4 n4 e n8, D12 n6 ×2, D5 n4, D9 n3 ×2, D14 n6.
- LP 9º: tarefa 11a, deixada para o fim por decisão de 28/12. Faltam 113, só para cobrir níveis, porque o banco já tem 1 023 questões ativas.

## Testes

`pytest` dos módulos tocados (banco de questões, cobertura, especialistas por ano, livros de questões, pedido de questões, questões na sessão, quinzena): 117 passaram.
