# Design: indicadores do Inep

## Carga
`scripts/observatorio/18_indicadores_inep.py <pasta>` (backend, precisa de `openpyxl`) baixa o que faltar e escreve SQL; o `psql` aplica em uma transação. Recria só `observatorio.indicadores_da_instituicao` (escola, ano).
Alcance (decisão de 17/12: Brasil inteiro): AFD, IRD, ICG e TDI de 2023 a 2025; Inse de 2021 e 2023.

## Comparações (`17_comparacoes.py`, rodar depois do 18)
- `comparacao_escola` e `comparacao_territorio` ganham os indicadores. O Inse usado é o mais recente até o ano.
- Totais: média ponderada pelas matrículas totais das escolas que têm o dado (aproximação: não é a matrícula da etapa), com `_de` = escolas com o dado.
- `comparacao_grupo` ganha a coluna `inse` (0 = sem o recorte). `comparacao_posicao` ganha `inse_nivel`, `posicao_uf_inse` e `posicao_br_inse`, com o tamanho do grupo.
- Posições só dos indicadores principais.
- Total "Brasil" continua só em 2025, porque o Censo nacional carregado é desse ano.
