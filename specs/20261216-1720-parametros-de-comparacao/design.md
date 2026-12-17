# Design: parâmetros de comparação

## Como é gerado
`scripts/observatorio/17_comparacoes.py` (backend) escreve SQL na saída; o `psql` aplica em uma transação. Recria só as três tabelas `observatorio.comparacao_*`.
Os pesos do índice vêm de `app/observatorio/historico.py`, a mesma fonte da tela.

## Tabelas
| Tabela | Uma linha por | Guarda |
|---|---|---|
| `comparacao_grupo` | nível, recorte (UF ou Brasil), rede, etapa, porte, indicador, ampliado | quantos no grupo, quarto inferior, mediana, quarto superior |
| `comparacao_posicao` | escola ou município, rede, etapa, indicador | valor e, para UF e Brasil: posição, tamanho do grupo, se foi ampliado |
| `comparacao_territorio` | Brasil, UF ou município, e rede | totais, razões pelo total, índice e % de alunos com cada item |

Todas guardam `edicao` (2025) e `versao_regra`.

## Regras
- **Porte da escola** (alunos): 1 até 50; 2 até 200; 3 até 500; 4 até 1000; 5 acima.
- **Porte do município** (alunos da rede): 1 até 500; 2 até 2.000; 3 até 5.000; 4 até 20.000; 5 acima.
- **Etapa:** indicadores da escola inteira usam a combinação (`AI+AF`, `EM`...); Ideb, aprendizagem e aprovação usam a etapa. No município, `TODAS` para os indicadores gerais.
- **Posição:** `ABAIXO` se o valor é pior que o do quarto pior; `ACIMA` se melhor que o do quarto melhor; senão `NA_FAIXA`. Empate no limite é `NA_FAIXA`.
- **Grupo pequeno:** menos de 10 → porte vizinho (um abaixo e um acima); ainda menos de 10 → sem posição.
- **Redes agregadas** (`PUBLICA`, `TOTAL`): só em município e território.
- **Ideb do estado e do município:** os oficiais (`ideb_do_territorio`, `ideb_do_municipio`); não são recalculados.

**Meta:** `comparacao_posicao` guarda, nas linhas de Ideb, `meta`, `meta_estimada` e `atingiu_meta` (comparação com uma casa decimal).

**Meta por ano:** `comparacao_meta_por_ano` (nível, código, rede, etapa, edição): com Ideb, com meta, atingiram, se a meta é estimada. Inclui a rede `PUBLICA`.

## Infraestrutura, técnicos e série
- `comparacao_escola` (escola, ano): Brasil em 2025 e Alagoas desde 2012. Grupos de 0 a 10, índice, técnicos por setor (desde 2020) e alertas.
- `comparacao_territorio` passa a ter uma linha por ano. Antes de 2025 não há total "Brasil".
- Nos alertas, a tela usa a contagem `_de` (escolas com informação): `_de = 0` é "sem dado", não zero.
- Posições só para 2025.

## Rodada futura: correlações
Depois da validação, em spec própria, com o nível socioeconômico (Inse, do Inep) carregado como controle.

## Depois (outra etapa)
A API passa a ler estas tabelas e a tela troca a média pelos recortes. A base `.md` do parceiro gestor lê as mesmas tabelas.
