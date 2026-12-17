# Desenho: descoberta de fatores

## Peças
`sis2tea-backend/scripts/observatorio/descoberta/`
| Arquivo | Faz |
|---|---|
| `fatores.py` | a lista fechada: nome, grupo, etapa, como se calcula, texto em linguagem simples |
| `calcular.py --uf AL` | lê o banco, faz as contas em Python (`contas.py`) e grava as tabelas numa transação |
| `escrever.py --uf AL --saida <pasta>` | lê as tabelas e gera os `.md`; só leitura |
| `LEIAME.md` | como repetir e como ler os selos |

Só cria e apaga tabelas `observatorio.descoberta_*`. Depende dos scripts 17 e 18.

## Método
**Grupo de iguais:** etapa × rede × terço do nível socioeconômico (cortes feitos dentro de cada etapa e rede, na
própria edição). Grupo com menos de 30 escolas não entra. Sem nível socioeconômico, a escola fica fora da conta de
fatores (cerca de 3%), mas tem posição e itens ausentes.

**Lados comparados:** fator de sim/não, "tem" contra "não tem". Fator numérico, o terço mais alto contra o mais baixo
dentro do grupo de iguais.

**Diferença:** média do Ideb de um lado menos a do outro em cada grupo, combinada pelo número de escolas. Margem de 95%
pela variância dos dois lados. Conta direta, sem sorteio: repete igual.

**Duas leituras de cada fator:**
1. entre todas as escolas do estado;
2. **dentro do mesmo município** (cada Ideb menos a média do município na etapa e rede). Separa o que é da escola do
   que é da política do município.

**Selo**
| Selo | Regra |
|---|---|
| firme | mesma direção em 2023 e 2025, margem sem cruzar zero nas duas, diferença de ao menos 0,15 ponto, 30 escolas de cada lado |
| indício | passa em uma edição, ou nas duas mas abaixo de 0,15 |
| não apareceu | o restante |
| poucas escolas | não houve 30 de cada lado |

A repetição em duas edições é a proteção contra coincidência, já que são dezenas de fatores.

**Quem mais melhorou:** variação do Ideb de 2019 a 2025, comparando escolas que partiram de Ideb parecido (terço do
Ideb de 2019), além dos cortes acima. Sem isso, quem partiu de baixo parece sempre melhorar mais. Só há uma janela,
então o selo máximo é indício.

**Peso do município:** parte da variação do Ideb explicada pela média do município, por etapa e rede.

## Tabelas
| Tabela | Uma linha por | Guarda |
|---|---|---|
| `descoberta_rodada` | rodada | estado, data, versão do método, contagens, escolas fora |
| `descoberta_achado` | fator × etapa × resultado × leitura × edição | diferença, margem, quantas de cada lado |
| `descoberta_selo` | fator × etapa × resultado × leitura | selo e direção |
| `descoberta_posicao` | escola × etapa × edição (2005 a 2025) | Ideb, posição e total no município e no estado, na rede e entre públicas |
| `descoberta_item_ausente` | escola × item | declarado ao Censo do ano mais recente |
| `descoberta_municipio` | município × etapa × rede | Ideb, posição no estado, itens ausentes em número de escolas |

Refazer a rodada de um estado apaga e recria só as linhas dele.

## Markdown
`conhecimento/AL/`
- `LEIA-ME.md`: o que é, como ler os selos, os cuidados.
- `estado.md`: retrato, peso do município, achados firmes e indícios por etapa.
- `fatores/<grupo>.md`: cada fator do grupo, inclusive os que não apareceram.
- `itens-basicos.md`: o que falta e em quantas escolas.
- `municipios/<nome>.md`: posição do município, escolas com posição e itens ausentes, e quais achados firmes do estado
  se aplicam a cada escola.

Frases montadas por modelo fixo, sem IA, sempre com "acompanha", o número de escolas e o ano.

## Verificação
- Testes das contas num conjunto pequeno inventado (grupos, diferença, selo, empate de posição).
- Rodar duas vezes e comparar o conteúdo das tabelas e dos `.md`.
- Três achados refeitos por consulta independente.
