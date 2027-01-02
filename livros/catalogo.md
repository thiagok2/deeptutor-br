# Catálogo dos livros do professor

Spec: `specs/20261228-0851-acervo-dos-livros/`. Atualizado em 02/01/2027.

**O leitor é sempre o professor**, nunca o aluno. A única exceção é o livro do gestor, cujo leitor é o gestor da rede
(secretaria ou escola).

**Decisão de 28/12 (custo):** por ora só se geram com IA os dois livros de série do 9º ano (MT e LP, US$ 5–10 cada no Sonnet 5.5). Os livros de questões e resoluções, montados sem IA, seguem livres. Os demais livros de série e os do gestor ficam para depois (a decisão vale para hoje) (previsão da cobertura completa: US$ 70–130).

**Situação em 02/01/2027 (vale sobre a tabela abaixo para o 1º ao 9º ano):** spec `specs/20270102-1141-livros-do-5ano-e-livretos/`.

| Grupo | Livros | Tamanho | Situação |
|---|---|---|---|
| 1º, 2º, 3º, 4º, 6º, 7º e 8º | Livreto de LP e de MT (14) | ~2,4 a 2,7 mil palavras | prontos no local |
| 5º ano ★ | Série LP e MT | ~7,7 mil palavras | prontos no local |
| 5º ano ★ | Questões LP (120) e MT (221) | do banco | prontos no local |
| 9º ano ★ | Série e Questões, LP e MT (4) | — | publicados |

Os 18 novos foram escritos sem API paga; o gasto foi o das capas (~US$ 0,70, estimado). Autoria, edição e palavras-chave: `livros/fichas.yaml`.

## Tipos de livro

| Tipo | Para quê | Como nasce |
|---|---|---|
| **Série** | O professor domina o que ensinar e como ensinar, por estação e descritor. Tem um capítulo de neurodivergência e uma linha de adaptação em cada atividade. | Gerado pela IA a partir do esqueleto e das bases |
| **Questões e resoluções** | Questões no estilo da prova, com figura original, gabarito exato e resolução comentada, por descritor. Só nos anos de prova. | **Montado** por script a partir do banco (sem IA nas questões) |
| **Gestor** | Números e insights curtos: onde a rede está, quanto vale em recursos (Fundeb, VAAR, ICMS educacional), onde agir primeiro e um plano. Sem definições longas. Um livro geral e um por rede (o primeiro: Maceió). | Gerado pela IA a partir do esqueleto e das bases do gestor |

## Situações

`planejado` → `recursos prontos` → `gerado` → `revisado` → `publicado`

## Catálogo completo

Os anos de prova estão marcados com ★. Os livros são por componente: Língua Portuguesa (LP) e Matemática (MT).

| Grupo | Livro | Tipo | Situação | Bases (hoje) | Questões no banco (hoje) |
|---|---|---|---|---|---|
| 1º ano | LP 1º | Série | planejado | **falta base** | nenhuma |
| 1º ano | MT 1º | Série | planejado | **falta base** | nenhuma |
| 2º ano ★ | LP 2º | Série | planejado | **falta base** | nenhuma |
| 2º ano ★ | MT 2º | Série | planejado | **falta base** | nenhuma |
| 2º ano ★ | LP 2º | Questões | planejado | — | **nenhuma** |
| 2º ano ★ | MT 2º | Questões | planejado | — | **nenhuma** |
| 3º e 4º | LP 3º–4º | Série | planejado | `lp-3ano`, `lp-4ano` (leves), `comum` | 200 do Tutor |
| 3º e 4º | MT 3º–4º | Série | planejado | `mt-3ano`, `mt-4ano` (leves), `comum` | 200 do Tutor |
| 5º ano ★ | LP 5º | Série | planejado | `lingua-portuguesa-5ano`, `comum` | — |
| 5º ano ★ | MT 5º | Série | planejado | `matematica-5ano`, `comum` | — |
| 5º ano ★ | LP 5º | Questões | planejado | — | 52 sementes (15 descritores) + 47 do Tutor |
| 5º ano ★ | MT 5º | Questões | planejado | — | 52 sementes (24 descritores) + 35 do Tutor |
| 6º a 8º | LP 6º–8º | Série | planejado | `lp-6ano`, `lp-7ano`, `lp-8ano` (leves), `comum` | 300 do Tutor |
| 6º a 8º | MT 6º–8º | Série | planejado | `mt-6ano`, `mt-7ano`, `mt-8ano` (leves), `comum` | 300 do Tutor |
| **9º ano ★** | **MT 9º** | **Série** | **recursos em preparo** | `matematica-9ano`, `comum` | — |
| **9º ano ★** | **MT 9º** | **Questões** | **recursos em preparo** | `livros-questoes-mt-9ano` (a criar) | 231 sementes (**23 de 37 descritores**) + 602 do Tutor |
| **9º ano ★** | **LP 9º** | **Série** | **recursos em preparo** | `lingua-portuguesa-9ano`, `comum` | — |
| **9º ano ★** | **LP 9º** | **Questões** | **recursos em preparo** | `livros-questoes-lp-9ano` (a criar) | 240 sementes (21 de 21 descritores) + 783 do Tutor |
| 1ª e 2ª série EM | LP 1ª–2ª | Série | planejado | **falta base** | nenhuma |
| 1ª e 2ª série EM | MT 1ª–2ª | Série | planejado | **falta base** | nenhuma |
| 3ª série EM ★ | LP 3ª | Série | planejado | **falta base** | nenhuma |
| 3ª série EM ★ | MT 3ª | Série | planejado | **falta base** | nenhuma |
| 3ª série EM ★ | LP 3ª | Questões | planejado | — | **nenhuma** |
| 3ª série EM ★ | MT 3ª | Questões | planejado | — | **nenhuma** |
| Gestor | Educação como meta da rede (geral) | Gestor | planejado | `gestor-comum`, `gestor-financiamento`, `gestor-alagoas` | — |
| Gestor | Maceió: educação como meta da rede | Gestor | planejado (depois do geral) | `gestor-maceio`, `gestor-ficha-maceio`, `gestor-financiamento`, `gestor-comum` | — |

Total: 27 livros (18 de série, 6 de questões, 2 do gestor: um geral e um de Maceió).

Nos anos de prova, o livro de questões usa as melhores questões de qualquer origem: sementes do EduTrilha, questões do
Tutor aprovadas no portão e questões externas com fonte anotada (design D5b).

## O que falta, por grupo

- **1º e 2º:** bases (alfabetização) e, no 2º, questões.
- **3º–4º e 6º–8º:** as bases leves (5 arquivos) bastam para o livro da série? Avaliar depois do 9º.
- **5º:** questões para os descritores sem item (LP cobre 15, MT 24; conferir o total da matriz do 5º).
- **9º:** MT sem questão em 14 descritores (D3, D4, D5, D8, D11, D12, D17, D18, D19, D25, D26, D27, D34, D35), tratados
  numa conversa à parte. Também há sementes repetidas no banco; a seleção remove.
- **Ensino médio:** tudo (bases e questões).
- **Gestor:** o modelo já existe; as bases do geral e de Maceió também. Outras redes seguem o de Maceió.

## 9º ano em detalhe (primeira rodada)

| Livro | Esqueleto | Intenção | Bases | Questões | Modelo | Estimativa | Gasto real |
|---|---|---|---|---|---|---|---|
| MT 9º, série | `livros/9ano/mt-serie/esqueleto.md` | `livros/9ano/mt-serie/intencao.md` | `matematica-9ano`, `comum`; esqueleto na `livros-esqueletos` | — | `claude-sonnet-5-5`, padrão, todos os blocos | US$ 5–10 | US$ 12,42 (bk_ccbab3e27e, 28/12) |
| MT 9º, questões | `livros/9ano/mt-questoes/esqueleto.md` | (montado) | `livros-questoes-mt-9ano` | até 8 por descritor (`livros/selecao.json`) | sem IA nas questões | — | — |
| LP 9º, série | `livros/9ano/lp-serie/esqueleto.md` | `livros/9ano/lp-serie/intencao.md` | `lingua-portuguesa-9ano`, `comum`; esqueleto na `livros-esqueletos` | — | `claude-sonnet-5-5`, breve, section/text/callout/quiz/figure | US$ 4–6 | US$ 3,67 (bk_a44ca3d21c, 28/12, ~27 min, 0 erros) |
| LP 9º, questões | `livros/9ano/lp-questoes/esqueleto.md` | (montado) | `livros-questoes-lp-9ano` | até 8 por descritor | sem IA nas questões | — | — |

Ordem de geração: MT série → MT questões → LP série → LP questões.

## Registro

- 28/12: primeira tentativa do MT 9º série (5 capítulos genéricos), apagada. Deu origem a esta spec.
- 28/12: teste da montagem com o livro "[Teste] Questões de Matemática 9º ano · D1" (`bk_316218a2af`), conferido na tela
  pelo Thiago, e apagado no mesmo dia, junto com o script do teste.
- 28/12: livros de questões montados no admin local: MT (`bk_0f2cc0676a`, 128 questões) e LP (`bk_4fb293c557`, 168
  questões). Serão remontados quando chegarem as questões novas da outra conversa.

## Lições do MT 9º (28/12)

Gasto real medido em `data/user/usage.sqlite3`: cerca de US$ 12–13 com o Sonnet 5.5, na profundidade padrão, com todos
os tipos de bloco, ~15 min por capítulo. A saída é a maior parte da conta.

1. **Bloco interativo:** falhou em todos os capítulos. Em cada um, esgotou duas vezes o limite de 16 mil tokens sem
   entregar nada (~US$ 2,50 perdidos). Tirar dos livros.
2. **Cartões e código:** baixo valor para o professor, e os cartões falharam em 3 capítulos. Tirar.
3. **Profundidade `brief`** corta pela metade o texto de cada seção (`DEPTH_WORD_SCALE`).
4. **Tipos permitidos por livro:** `book.metadata.block_types` (lido em `book/compiler.py`). Usar `section`, `callout`,
   `quiz` e, onde a figura ajuda, `figure`.
5. **Capítulos comuns** (estações e oficina, neurodivergência, fechamento) quase não mudam de um ano para outro.
   Copiar os blocos prontos por script, como no livro montado, em vez de gerar de novo.
6. **Corrigir por bloco**, nunca o livro inteiro: edição à mão custa zero e refazer um bloco custa centavos.

## Capas por IA (28/12)

Spec `20261228-1625-capa-por-ia`. Modelo `gpt-image-2`, 1024×1536, qualidade medium, estilo fixo `plano-v1`, sem
texto, pessoas ou marcas na imagem. A capa é gerada pelo botão "Gerar capa" na ficha do livro (só admin) e fica em
`capa.webp` na pasta do livro.

| Livro | Id | Tempo | Gasto |
| --- | --- | --- | --- |
| MT 9º série | `bk_ccbab3e27e` | 26 s | ~US$ 0,04 |
| LP 9º série | `bk_a44ca3d21c` | 26 s | ~US$ 0,04 |
| MT 9º questões | `bk_2820b08601` | 25 s | ~US$ 0,04 |
| LP 9º questões | `bk_6bc9cfabc9` | 26 s | ~US$ 0,04 |

Total real: ~US$ 0,16, sem refação. As 4 saíram sem texto na primeira tentativa. O acervo completo (26 livros) dá
~US$ 1,10, ou ~US$ 2,15 com uma refação por livro.
