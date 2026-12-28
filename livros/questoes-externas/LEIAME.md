# Questões externas para os livros

Uma questão por arquivo JSON, em `<componente>-<ano>/<id>.json` (ex.: `mt-9ano/INEP-2019-D12-01.json`). Mesmo esquema
das questões do Tutor, mais a fonte e a licença:

```json
{
  "id": "INEP-2019-D12-01",
  "componente": "MT",
  "ano_avaliado": "9º ano",
  "descritor_codigo": "D12",
  "nivel": 4,
  "texto_base": null,
  "enunciado": "...",
  "alternativas": ["...", "...", "...", "..."],
  "gabarito": "B",
  "nota_pedagogica": "Resolução comentada...",
  "figura_descricao": "...",
  "fonte": "INEP, itens liberados do Saeb, 2019 (link)",
  "licenca": "uso educacional, citar a fonte"
}
```

A figura vai em `livros/figuras/<componente>-<ano>/<id>.svg` (ou `.png`). Sem `fonte` e `licenca`, o script recusa a
questão (`livros/selecao.json`).
