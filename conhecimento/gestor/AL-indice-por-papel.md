# Alagoas (Maceió, Murici, Palmeira dos Índios e rede estadual): índice dos arquivos e roteiro por pergunta

Uso: dizer ao agente (e a quem consulta) qual arquivo responde a qual pergunta, por papel. Contexto: base de conhecimento para gestores públicos de educação em Alagoas, com quatro recortes: rede municipal de Maceió, rede municipal de Murici, rede municipal de Palmeira dos Índios e rede estadual (Seduc). Dados de 2015 a 2025.

## Regras de conduta ao responder

1. **Citar número, ano, rede e arquivo.** Se o número está em mais de um arquivo e diverge, dizer qual indicador é cada um (por exemplo, atendimento de creche pelo indicador do Observatório e pelo cálculo próprio).
2. **Separar o que os dados mostram do que explicam.** Nenhum arquivo identifica causa de alta ou queda. Hipóteses devem ser ditas como hipótese.
3. **Murici:** resultados de 2025 (Ideb, alfabetização, distorção, educação profissional, despesa) estão em confirmação. Não usar como exemplo de sucesso.
4. **Escolas pequenas oscilam.** Ressalvar variações de uma escola isolada.
5. **Comparar com pares, não com ranking absoluto.** Usar quartis da rede, pares de mesmo INSE e referências do PNE com rótulo de referência.
6. **Limites e anomalias** estão em `estados/AL-metodologia-fontes-e-limites.md`.

## Mapa dos arquivos

Para cada rede (Maceió, Murici, Palmeira, Estado), os arquivos são os mesmos:

| Tipo de arquivo | Maceió | Murici | Palmeira dos Índios | Estado (Seduc) |
|---|---|---|---|---|
| **Síntese integrada** (comece por aqui) | `municipios/AL/2704302-maceio-sintese-integrada.md` | `municipios/AL/2705507-murici-sintese-integrada.md` | `municipios/AL/2706307-palmeira-dos-indios-sintese-integrada.md` | `estados/AL-seduc-sintese-integrada.md` |
| Escolas uma a uma | `…-maceio-escolas-municipais.md` | `…-murici-escolas-municipais.md` | `…-palmeira-dos-indios-escolas-municipais.md` | `estados/AL-seduc-escolas-maceio.md`, `estados/AL-seduc-escolas-interior.md` |
| Rankings da rede | `…-maceio-rede-rankings.md` | `…-murici-rede-rankings.md` | `…-palmeira-dos-indios-rede-rankings.md` | `estados/AL-seduc-rede-estadual-rankings.md` |
| Série histórica e síntese | `…-maceio-serie-historica-e-sintese.md` | `…-murici-serie-historica-e-sintese.md` | `…-palmeira-dos-indios-serie-historica-e-sintese.md` | `estados/AL-seduc-serie-historica-e-sintese.md` |
| Metas do plano (PME ou PEE) | `…-maceio-metas-pme.md` | `…-murici-metas-pme.md` | `…-palmeira-dos-indios-metas-pme.md` | `estados/AL-seduc-metas-pee.md` |
| Agregações, quartis, bairros | `…-maceio-agregados-quartis-bairros.md` | `…-murici-agregados-quartis-bairros.md` | `…-palmeira-dos-indios-agregados-quartis-bairros.md` | `estados/AL-seduc-agregados-quartis-municipios.md` |
| Desvios do INSE, pós-pandemia, projeção | `…-maceio-desvios-recuperacao-projecao.md` | `…-murici-desvios-recuperacao-projecao.md` | `…-palmeira-dos-indios-desvios-recuperacao-projecao.md` | `estados/AL-seduc-desvios-recuperacao-projecao.md` |
| Coortes, equidade, demanda × oferta | `…-maceio-coortes-equidade-demanda.md` | `…-murici-coortes-equidade-demanda.md` | `…-palmeira-dos-indios-coortes-equidade-demanda.md` | `estados/AL-seduc-coortes-equidade-demanda.md` |

Os arquivos municipais ficam em `municipios/AL/` (o prefixo do nome é o código IBGE: Maceió 2704302, Murici 2705507, Palmeira dos Índios 2706307). Arquivos gerais: `brasil/pme-repertorio-de-metas.md` (como outros PMEs fixam metas), `brasil/pme-roteiro-novo-plano.md` (roteiro para elaborar um novo plano) e `estados/AL-metodologia-fontes-e-limites.md`.

## Gestor analisando o passado

| Pergunta | Onde |
|---|---|
| Como a rede evoluiu (matrículas, Ideb, aprovação, docentes, despesa)? | síntese integrada; série histórica e síntese |
| Quais são as melhores e as piores escolas? Quem mais subiu e quem mais caiu? | rankings; agregações (quartis, subiram e caíram) |
| Uma escola específica: como ela está? | escolas uma a uma (bloco da escola) |
| Isso é bom ou ruim comparado aos pares? | blocos de escola (posição em 2025); desvios do INSE |
| A escola está acima ou abaixo do esperado para o seu contexto? | desvios, recuperação e projeção (seção 1) |
| A rede recuperou o nível de antes da pandemia? | desvios, recuperação e projeção (seção 2) |
| O Ideb sobe por aprendizagem ou por aprovação? | coortes, equidade e demanda (seção 3) |
| Os alunos aprendem mais ao longo do ensino fundamental? | coortes, equidade e demanda (seção 1) |
| As escolas mantêm a posição ao longo do tempo? | coortes, equidade e demanda (seção 2) |
| Há diferença entre bairros, zona urbana e rural, municípios? | agregações, quartis e bairros |
| Quem está sendo deixado para trás (cor/raça, educação especial, escolas mais baixas)? | coortes, equidade e demanda (seção 4) |

## Gestor planejando o futuro (novo PME ou PEE)

| Pergunta | Onde |
|---|---|
| Como escrever o novo plano, passo a passo? | `brasil/pme-roteiro-novo-plano.md` |
| Como outras redes fixaram metas, e que metas cabem aqui? | `brasil/pme-repertorio-de-metas.md` e metas do plano |
| O plano atual foi cumprido? | metas do plano (placar) |
| Para onde apontam as tendências até 2035/2036? | desvios, recuperação e projeção (seção 3) |
| Quantas vagas de creche e pré-escola faltam? | coortes, equidade e demanda (seção 5) |
| Que escolas estão cheias ou com folga? | coortes, equidade e demanda (seção 5) |
| O que fazer primeiro? | síntese integrada (o que se sabe e o que não se sabe), perguntas-chave para a Secretaria |
| Quais dados faltam para decidir? | síntese integrada; metodologia (pendências) |

## Pesquisador

| Pergunta | Onde |
|---|---|
| Como cada indicador foi calculado e de onde vem? | `estados/AL-metodologia-fontes-e-limites.md` |
| Há quebras de série ou anomalias? | metodologia (seção 2); síntese integrada de Murici |
| O INSE explica o Ideb em Alagoas? | desvios, recuperação e projeção (seção 1) |
| Como reproduzir? | metodologia (seção 5): scripts e CSVs |
| O que é hipótese e o que está demonstrado? | síntese integrada (o que se sabe e o que não se sabe) |

## Quando o agente não tem o dado

Dizer que não tem, indicar a lacuna (por exemplo: população por bairro, fila de creche, vínculo dos professores, acessibilidade verificada em campo, regionais da Seduc) e, se for o caso, sugerir que a Secretaria forneça o dado.
