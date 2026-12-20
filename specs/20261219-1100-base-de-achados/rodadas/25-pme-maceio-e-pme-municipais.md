# Rodada 25 — PME de Maceió (texto completo) e PMEs municipais

Substitui a versão anterior (baseada só no deck de 42 slides).

## O que o documento é (e o que não é)
- Arquivo recebido: "PME-MACEIO-2015-2025-FINAL.pdf" (137 páginas de texto). 19 metas, 278 estratégias.
- A data interna é **agosto de 2015** e o texto se declara **preliminar** (SEMED/COMED), "a ser encaminhado à Câmara".
- **A lei que aprovou a revisão de 2015 não aparece no documento.** Só citam: Lei 6.109/2012 (PME 2012–2022), Lei 13.005/2014 (PNE) e Lei 6.757/2006 (PEE).
- Regra para o agente: não afirmar número de lei do PME 2015–2025; dizer "texto de agosto de 2015, versão preliminar". Pendente: confirmar a lei de aprovação e eventual prorrogação.
- A vigência 2015–2025 acabou. O PNE 2026–2036 (Lei 15.388/2026) dá 15 meses para os municípios publicarem planos alinhados (art. 34; rodada 24).

## Linha de base do próprio plano (2010–2014)
- População 2010: 0–3 anos 56.682; 4–5 anos 30.574; 6–14 anos 161.664; 15–19 anos 83.881.
- Matrículas infantil 2012/2013/2014: creche 5.491/5.398/5.881; pré 16.381/15.702/15.756. Municipal em 2014: creche 1.698, pré 5.012.
- Fundamental 2014 por dependência: iniciais estadual 8.641, municipal 31.011, privada 25.935; finais estadual 32.414, municipal 5.444, privada 18.807.
- Fluxo: 6º ano aprovação 66,2% e abandono 14,0% (2012–2013).
- Analfabetismo 2010: 82.998 pessoas (11,86%; Alagoas 24,32%).
- EJA 2014: estadual 7.122, municipal 8.580, privada 1.110 (total 16.812).
- Rede 2015: 134 escolas, 78 com laboratório de informática, 80 com internet; 55 CMEIs (só 32 adequados); conselhos escolares em 94 de 95 escolas de EF; magistério ~72% com superior.
- Fora da escola, 6–14 anos: 39.412 crianças (24%) em 2014.
- IDHM 0,702.

## Estratégias com número (mais úteis que a meta em si)
| Estratégia | Alvo literal |
|---|---|
| 1.1 | 25.405 vagas de creche (=50%); 14.818 vagas de pré-escola |
| 1.4 | 421 unidades de creche e 124 de pré-escola (≥6 salas cada) |
| 1.6 | 2.541 professores e 2.541 auxiliares de sala (creche); 741 professores (pré) |
| 1.9 | diferença <10% entre quintis de renda na creche |
| 1.14/1.15 | avaliação bienal da infantil a partir do 2º ano; cadastro eletrônico até fim de 2016 |
| 2.1 | buscar as 39.412 crianças de 6–14 fora da escola |
| 2.4 | município atende 1º–5º ano; Estado, 6º–9º |
| 7.1 | 70% suficiente/50% desejável (4º ano); todos/80% (9º ano) |
| 7.8 | reduzir em 50% a diferença de Ideb entre escolas |
| 7.9 | laboratórios em 2 anos |
| 12.6 | formação técnica dos funcionários em 2 anos |
| 13.1 / 13.3 / 13.7 / 13.9 | paridade salarial até o 6º ano; fim de contratos temporários; nenhum não licenciado em regência; bibliotecários |
| 15.2 | 90% de funcionários efetivos no início do 3º ano |
| 16.15 / 16.16 / 16.19 | mandato de diretor de 4 anos; triplicar computador/aluno e informatizar todas as escolas; credenciar escolas em 3 anos |
| 18.x | 7% do PIB (5º ano) e 10% (fim) |

## Para os markdowns
- Cada meta entra com texto literal, indicador, base do plano, valor atual, situação e ressalva (ver `requirements.md`).
- Estratégias com número viram linhas próprias em `2704302-maceio-metas-pme.md`.
- Alguns alvos eram muito ambiciosos (ex.: 421 creches). O agente deve dizer que era o alvo do plano, sem julgar o plano.

## PMEs de outros municípios (decisão de 19/12: amostra pequena, não leitura exaustiva)
Objetivo: ganhar repertório de PME, não cobrir todos. Serve para (a) avaliar um plano com critério e (b) ajudar a traçar metas em planos novos.
- Amostra de 4 a 6 planos, variando porte e região: Maceió (já lido), 1 grande de AL (ex.: Arapiraca), 1 pequeno de AL (Ibateguara ou Campo Alegre, PDF achado), 1 capital de outra região e 1 município do Nordeste com Ideb alto.
- Para cada um, extrair só: as metas e prazos, o indicador, a base e o ano-base, o alvo numérico, e se existe monitoramento.
- Produto: matriz "meta × plano" que mostra (1) metas que quase todos copiam do PNE, (2) metas próprias, (3) alvos numéricos típicos (faixas), (4) o que quase ninguém mede.
- Saída para o agente: arquivo `brasil/pme-repertorio-de-metas.md` (padrões comuns, alvos típicos, armadilhas de redação como meta sem indicador ou sem prazo).
- Parar quando uma leitura nova deixar de acrescentar padrão.

## Pendências
1. Lei de aprovação e prorrogação do PME Maceió; existe PME novo em elaboração?
2. Ler a amostra de PMEs (4 a 6) e montar a matriz de metas.
3. Objetivos 8–13 do PNE 2026 (educação especial) ainda não lidos literalmente.

## Tentativa de leitura de Campo Alegre e Arapiraca (19/12) — resultado
Nenhum dos dois planos de 2015 foi lido. O que se obteve:

| Fonte | Resultado |
|---|---|
| Campo Alegre `PME.pdf` e `RELATORIO-DE-RESULTADOS-EDUCACAO.pdf` | **HTTP 404** (confirmado por duas leituras: leitor web e `curl`). Os links da busca estão mortos. A Lei 773/2015 citada vem só de trecho de busca, não do plano. |
| Arapiraca, arquivo do portal da transparência | **Não é o PME**: é o "Relatório Detalhado do 1º Quadrimestre de 2025" (51 páginas, Superintendência de Planejamento). |
| Arapiraca, dissertação (UNEAL, colóquio) | Trata do processo participativo do **PME 2009/2019** (fórum, audiências em 2008–2009, conferência em agosto de 2009). Não traz metas nem do plano de 2015. Útil só para mostrar que Arapiraca já teve plano anterior. |
| Arapiraca, TCE-AL "Radiografia da Educação Básica 2019" | Avalia o município contra as **metas do PNE 2014**, não contra o PME local. Método útil (ver abaixo). |

Conclusão: a imprensa fala em 20 metas no PME de Arapiraca de 2015, mas não temos o texto. **Não registrar metas de Arapiraca nem de Campo Alegre.**

### Método do TCE-AL aproveitável
- Estima "vagas a criar" = população estimada (DATASUS 2012) menos matrículas do ano; para creche, metade dessa diferença (meta de 50%).
- Calcula quanto o Fundeb aumentaria se a meta fosse cumprida (vagas a criar × valor por aluno do Fundeb 2018). Para Arapiraca, estimou R$ 20,4 milhões na creche (meta "a vencer") e R$ 10,7 milhões na pré-escola (meta "vencida").
- Limite do próprio TCE: a população é projeção de 2012, sem referência demográfica mais recente.
- Serve de modelo para o placar do novo PME: transformar a lacuna da meta em vagas e em custo.

### O que falta para a amostra
Fontes alternativas: site da Câmara Municipal de Arapiraca (lei do PME), Diário Oficial dos Municípios de Alagoas (AMA), SAPL da Assembleia/Câmaras, ou o PDF enviado por você. Palmeira dos Índios tem PME publicado (`palmeiradosindios.al.gov.br/.../PME-2015-2025.pdf`), ainda não aberto.
