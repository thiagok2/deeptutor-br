# Desenho: base de achados e destaques

Rascunho da Fase 2, para aprovação. Parte do que as rodadas 01 a 20 mostraram. Só Alagoas (`AL`), banco local.

## Peças
`sis2tea-backend/scripts/observatorio/achados/` (mesma pasta de scripts do observatório; confirmar o caminho antes de criar)
| Arquivo | Faz |
|---|---|
| `regras.py` | a lista fechada de regras: nome, grupo, etapa, limiar, texto em linguagem simples, ressalvas |
| `calcular.py --uf AL` | lê o banco, aplica as regras e grava `observatorio.achado_destaque` numa transação |
| `escrever.py --uf AL --saida conhecimento/gestor` | lê as tabelas e gera os `.md`; só leitura |
| `LEIAME.md` | como repetir, como ler os selos |

## Princípios que vêm das rodadas (todos viram teste)
1. **Todo achado cita pelo menos dois grupos de pares** (Brasil e Alagoas, ou capitais) e diz quando discordam. Motivo: o veredito de Maceió muda entre os grupos (rodadas 03, 09, 20).
2. **Grupo de comparação precisa ser do mesmo tipo**: rede urbana grande compara com capitais, não com o Brasil inteiro (rodada 20, pessoal e apoio).
3. **Edição frágil é marcada**: participação do Saeb abaixo de 80% (Maceió 2021) ou série instável.
4. **Fluxo versus aprendizado**: todo achado de Ideb diz quanto vem de aprovação e quanto vem do Saeb.
5. **Dado improvável do Censo não entra** (variação acima de 3 vezes entre censos consecutivos).
6. **Nada causal**: o texto diz o que mudou e pergunta o que a rede mudou; nunca afirma política.
7. **Fonte e grupo de cada número vão no texto**, inclusive quando duas fontes divergem (gasto por aluno do Tesouro e do SIOPE).
8. **Infantil não tem resultado de aprendizagem**: só oferta, tamanho, pessoal e infraestrutura.

## Tabela `observatorio.achado_destaque`
| Coluna | Guarda |
|---|---|
| `uf`, `codigo_ibge`, `codigo_inep` (nulo no nível município) | onde o achado vale |
| `nivel` | MUNICIPIO, ESCOLA, REDE_ESTADUAL, FEDERAL |
| `regra`, `grupo`, `etapa`, `rede` | qual regra disparou |
| `sinal` | POSITIVO, NEGATIVO, ALERTA, NEUTRO |
| `edicao_de`, `edicao_ate` | janela do achado |
| `valor`, `valor_referencia`, `grupo_comparacao`, `tamanho_grupo` | número, comparação e quantos pares |
| `grupo_comparacao_2`, `valor_referencia_2`, `veredito_diverge` | segundo grupo e se discorda |
| `confianca` | firme, indicio, frágil (regra e conferências) |
| `ressalvas` | lista de códigos de ressalva |
| `texto` | frase pronta em linguagem simples |
| `relevancia` | pontuação para ordenar |
| `versao_regra`, `gerado_em` | rastreio |

Refazer a rodada de um estado apaga e recria só as linhas dele.

## Selo de confiança
| Selo | Regra |
|---|---|
| firme | aparece em duas edições ou duas leituras, grupo de pelo menos 10 pares, não é artefato conhecido e passou numa conferência manual |
| indício | aparece numa edição, ou em duas com diferença pequena |
| frágil | edição de participação baixa, série instável ou dado improvável |
| descartado | não grava |

## Regras e limiar
As regras estão em `regras-candidatas.md`. Antes de fechar o limiar, rodar nos 102 municípios: regra que dispara em mais de 40% deles sobe de limiar.

## Markdown (saída em `conhecimento/gestor/`)
- `LEIA-ME.md`: como ler, selos, cuidados.
- `municipios/AL/2704302-maceio.md`: visão geral e os achados ordenados por relevância, cada um com cabeçalho repetido (município, UF, etapa, ano).
- `municipios/AL/2704302-maceio-escolas-fundamental.md` e `...-escolas-infantil.md`: um bloco por escola (esboço validado na rodada 18).
- `municipios/AL/<ibge>-<nome>.md` para os 11 municípios com mais de 40 mil habitantes e `demais-municipios.md` para os outros.
- `estados/AL.md` e `federal/AL.md`.
- Nomes achatados e únicos para o envio manual.
- **Chunk:** cada achado e cada bloco de escola abre com uma linha-âncora (nome, município, UF) e cabe em 1 a 3 trechos de 512 tokens.

## Pendências de desenho
- Emprego público (RAIS/CAGED): depende da descrição da tabela do NEES (ver `rodadas/20`).
- SIOPE de capitais não está carregado; sem ele, a comparação de gasto só vale em AL.
- Posição da escola na própria rede de Maceió (pergunta da rodada 18): decidir na revisão.

## Metas do PME (acréscimo de 19/12)
- Nova peça: tabela `observatorio.meta_plano` (uf, codigo_ibge, plano, meta_num, texto, indicador, valor_meta, prazo, valor_base, ano_base, fonte_plano) e regra `situacao_meta` que liga cada meta a um indicador da base e devolve a situação com ressalva.
- Planos entram por leitura humana do PDF (não automática); cada plano tem `fonte_plano` e `lido_integral` (sim/não).
- Arquivo de saída: `gestor/municipios/<UF>/<ibge>-<nome>-metas-pme.md`, com bloco por meta e cabeçalho repetido (município, plano, vigência).
- Plano federal (PNE 2026–2036) em `gestor/brasil/pne-2026-2036.md`, uma meta por bloco, com os indicadores do Inep quando saírem.
- Pendência: confirmar a lei do PME de cada município e se foi prorrogado.
