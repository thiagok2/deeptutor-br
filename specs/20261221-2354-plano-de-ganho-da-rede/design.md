# Design: plano de ganho da rede

Status: **aprovado pelo Thiago em 22/12/2026**, com a Gestão Escolar confirmada para frequência e acompanhamento. Os números abaixo vêm do banco local; as faixas em reais são do cálculo já validado em `vaar_oficial.py` e `receita_por_desempenho.py`.

## 1. De onde vem cada número

Um script novo, `specs/20261219-1100-base-de-achados/scripts/plano_de_ganho.py`, reaproveita as funções que já existem e não refaz conta nenhuma:

| Parte | Função existente | O que entrega |
|---|---|---|
| VAAR, alavancas | `vaar_oficial.alavancas(D, c)` | R$ por ano de cada mudança: participação, aprovação informada, +5 pontos no adequado (média, mais vulneráveis, todos), abandono zero, situação final informada |
| VAAR, estimativa de 2027 | `vaar_oficial.estimativa27(D)` | faixa (mín., máx.) |
| ICMS educacional | `receita_por_desempenho.ganho` e `degraus` | R$ de +0,01 no IQEAL; vagas que faltam para o próximo degrau de creche, pré-escola e integral |
| Escola | `observatorio.ideb_da_instituicao`, edição 2025 | média de LP e MT por etapa |
| Corte e níveis | `adequado_vaar.CORTE`; níveis de 25 pontos a partir de 125 (5º ano), 200 (9º) e 225 (médio) | pontos que faltam |
| Participação da escola | `staging.inep_saeb_participacao_escola` | % de presentes |

## 2. Achados da rede, com os números de hoje

R$ milhões por ano. Cada linha é a variação da estimativa do VAAR com as outras redes paradas.

| Alavanca | Maceió | Palmeira | Rede estadual |
|---|---|---|---|
| Abandono zero | **0,55** (503 alunos) | 0,01 (7) | **1,87** (1.817) |
| Situação final informada para todos | 0,49 (913 alunos) | 0,06 (102) | 1,16 (2.273) |
| +5 pontos no adequado para todos | 0,26 | 0,05 | 0,55 |
| +5 só entre os mais vulneráveis | 0,17 | 0,03 | 0,44 |
| +5 só na média | 0,07 | 0,01 | 0,08 |
| Participação até 100% | 0,09 | 0,00 | 0,03 |
| ICMS: +0,01 no IQEAL | 0,07 | 0,07 | — |

**O que isso diz ao gestor:** em Maceió e na rede estadual, segurar o aluno na escola e registrar a situação final valem mais que subir a nota, e subir a nota dos mais vulneráveis vale mais que subir a média. Isso é a regra de equidade do VAAR.

Murici não aparece com alavancas: está fora da conta de 2027 (ver o limite sobre o salto de 2025). O achado de Murici diz "manter e conferir", sem valor.

## 3. Achados da escola

Grupo por escola, etapa e disciplina, na edição 2025 (contagem de escola × disciplina):

| Rede | Etapa | Por pouco, corte (≤ 5 pt) | Por pouco, nível (≤ 5 pt) | Muito atrás (> 25 pt) | No adequado |
|---|---|---|---|---|---|
| Maceió | 5º ano | 13 | 8 | 9 | 91 |
| Maceió | 9º ano | 0 | 4 | 27 | 0 |
| Palmeira | 5º ano | 4 | 6 | 5 | 20 |
| Palmeira | 9º ano | 0 | 4 | 20 | 1 |
| Estadual | 5º ano | 6 | 9 | 18 | 37 |
| Estadual | 9º ano | 2 | 37 | 148 | 7 |

O ensino médio entra para a rede estadual com a mesma regra (corte 300 e 350). A participação e a aprovação baixas entram como marcas extras no mesmo achado.

Escolas no adequado também ganham fala (manter e aprofundar).

Ordem dos grupos na tela e no .md: **por pouco do corte** → **por pouco do nível** → **muito atrás** → **no adequado**. Dentro do grupo, as escolas seguem em ordem de nome.

## 4. As falas do parceiro

São modelos de texto preenchidos pelo script. Thiago, em 22/12/2026: a avaliação é comum a todos os alunos, e todos vão para o Tutor (DeepTutor), inclusive o grupo que já domina tudo. Por isso as falas descrevem **um fluxo só**, não produtos separados:

1. **Avaliação de todos os alunos** (simulado no formato Saeb e Recal): mostra quem está em cada nível e em qual habilidade.
2. **Grupos na turma**, do que mais precisa ao que já domina tudo.
3. **Tutor para todos os grupos**: orienta o professor com atividades para cada grupo, inclusive para aprofundar quem já está no adequado.

| Achado | Ênfase da fala |
|---|---|
| Por pouco (corte ou nível) | a avaliação mostra quais alunos estão a poucos pontos; o Tutor foca o grupo deles |
| Muito atrás, mais vulneráveis | o primeiro passo é saber quem está em cada nível; o Tutor orienta cada grupo |
| No adequado | manter e aprofundar: o grupo que já domina também tem atividade, e o adequado conta no VAAR |
| Abandono, situação final, participação | fato e valor; o recurso do EduTrilha só entra se o Thiago confirmar que existe (frequência por turma, lista sem situação final) |
| ICMS (creche, pré, integral) | só o fato e o valor |

Exemplos com os números de hoje:

> **Rede, Maceió:** "Em 2025, 503 alunos abandonaram a rede. Pela regra do VAAR, levar esse número a zero vale cerca de R$ 0,55 milhão por ano, mais que o dobro de subir 5 pontos no adequado (R$ 0,26 milhão). É estimativa, não promessa."

> **Escola:** "A Escola X ficou a 3 pontos do adequado em Matemática no 5º ano. É a escola mais perto de virar 'adequado' nessa disciplina. Com a avaliação do EduTrilha, o professor vê quais alunos estão abaixo do corte e em qual habilidade, e o Tutor sugere atividades para esse grupo, sem deixar de lado quem já domina."

> **Escola muito atrás:** "A Escola Y está 32 pontos abaixo do adequado em Língua Portuguesa no 9º ano: há muito espaço para subir. O primeiro passo é saber quem está em cada nível. A avaliação do EduTrilha separa a turma em grupos, e o Tutor orienta o professor para cada um, do que mais precisa ao que já domina tudo."

Regras do texto:
- O valor só aparece na fala da rede, nunca na da escola.
- Sempre "cerca de" e "estimativa, não promessa".
- Nunca: tirar aluno da prova, aprovar sem aprendizagem, ranking de escola.

## 5. Saídas

### .md

`<ibge>-<nome>-plano-de-ganho.md`, um arquivo por rede, nas bases `gestor-maceio`, `gestor-murici`, `gestor-palmeira` e `gestor-alagoas`. Cada título começa pela rede e pelo ano, como os demais. Conteúdo:

1. Resumo em 3 frases;
2. tabela das alavancas, com a faixa e a fala;
3. escolas por grupo, com os pontos que faltam e a fala;
4. limites.

### Banco (`observatorio`)

```sql
plano_da_rede(rede int, ordem int, fonte text, alavanca text, situacao text,
              valor_min numeric, valor_max numeric, ano_ref int, fala text, recurso text)
plano_da_escola(codigo_inep bigint, rede int, etapa text, disciplina text, grupo text,
                media numeric, falta numeric, alvo text,        -- alvo: 'corte' ou 'nivel N'
                participacao numeric, rendimento numeric, fala text, recurso text)
```

`rede` é o código IBGE, ou 27 para a rede estadual. O script grava no banco local. A produção recebe as tabelas com `TABELAS=plano_da_rede,plano_da_escola exportar_importar.sh`, só com seu ok.

### API e tela

- **Rotas:** `GET /municipios/{ibge}/plano` e `GET /ufs/{sigla}/plano`.
  - São públicas por ora e marcadas no código com `# TODO: exigir gestor logado`.
  - Entram em `PUBLICAS` e `SEM_DECISAO` nos testes de autorização.
- **Aba "Plano de ganho (teste)"** no município e no estado:
  - aviso no topo: "Prévia. No futuro, só o gestor da rede verá esta aba.";
  - cartões das alavancas, cada um com uma barra horizontal do valor (mín.–máx.) e a fala;
  - escolas em blocos por grupo, cada uma com a fala;
  - tudo visível, sem botão de alternar.
- **Só quatro redes por ora:** se a rede não tiver plano, a aba não aparece.

## 6. Limites que vão no .md e na tela

- A média da escola não é o indicador do VAAR: mostra onde agir; o dinheiro é da rede.
- O valor de cada alavanca supõe as outras redes paradas; o total do VAAR é fixo.
- O próximo Saeb que muda o repasse é o de 2027.
- Murici: o salto de 2025 nos anos finais ainda não foi conferido.

## 7. Ampliação (Thiago, 22/12/2026)

- **Todas as redes do VAAR** (5.596, municipais e estaduais) entram no banco e na aba: a estimativa do VAAR chama a atenção para qualquer ganho. Escolas e ICMS educacional só em Alagoas (102 municípios e a rede estadual). O .md segue só nas quatro redes do exemplo.
- **Quanto deixou de entrar em 2025 e 2026**, por resultado: a regra oficial aplicada como se a rede tivesse cumprido a condição que faltou (ou melhorado), com as outras paradas. 2025 usa os indicadores de 2026 (mesma janela do Saeb, 2019 e 2023); testada contra o FNDE, acerta as 2.842 redes pagas, com erro típico de 7%. Faixa de ±15% em 2025 e ±10% em 2026.
- **Conta rápida:** `plano_de_ganho.acelerar` troca a simulação de um ente sem refazer as 5.600 redes; `conferir` compara com a original em 63 redes (diferença zero).
- Em 2027 o valor por aluno cai (cerca de 4.700 redes recebem, contra 3.000): a tela diz que a perda passada não é a medida do ganho futuro.

## 8. Revisão e esforço-retorno (Thiago, 22/12/2026)

- **Revisão dos números:** alavancas abaixo de R$ 10 mil por ano saem (eram 5.467 falas com "menos de R$ 1 mil"). As 901 redes fora do VAAR de 2027 têm fala pelo motivo (condição III, outra condição, ou não melhorou) e o valor em jogo com a condição cumprida.
- **Esforço:** coluna `alunos` em `plano_da_rede`, alunos que a rede precisa alcançar (abandono e situação final de 2025; faltosos do Saeb; 5% dos avaliados para o adequado; não aprovados; matrículas que faltam nos degraus do ICMS). Retorno por aluno = meio da faixa ÷ alunos.
- **Tela:** três indicadores no topo (deixou de entrar, 2027, maior retorno por aluno); "O VAAR ano a ano" (entrou, deixou de entrar, 2027); "Onde o esforço rende mais" (ranking das alavancas por R$ por aluno). No estado, "Redes municipais": somas com a ressalva de que cada rede foi calculada sozinha, o ano a ano somado e o ranking das redes por perda por aluno em 2025 e 2026 (ranking pedido pelo Thiago).

## 9. Clareza (Thiago, 22/12/2026)

- O texto do EduTrilha aparece uma vez, em "Como o EduTrilha ajuda"; falas de alavanca e de escola não o repetem.
- Rótulos simples ("Reduzir o abandono", "Informar a situação final de cada aluno"); o widget diz "R$ X por ano para cada aluno que deixa de abandonar a escola".
- Perda com uma parcela só não repete o valor.
- Infos estruturadas (títulos, itens, conta, tabela): o que é o VAAR, como se calcula a perda, por que 2027 é diferente, permanência (melhora parcial rende em parte, conta proporcional), aluno adequado e ações, esforço e retorno, Fundeb por matrícula.
- "O que aumenta a receita" por fonte, cada uma com a própria escala: VAAR, ICMS educacional e Fundeb por matrícula (creche até 50% de 0 a 3 anos, pré-escola até 100%, integral até 25%).
- Escolas: legenda por ícone, dispersão LP × MT por etapa e tabela por grupo (ícone, escola com município e link, etapa, alunos, Ideb 2025, LP e MT com barra até a meta). Sem fala por escola na tela.
- Aba do estado só com a rede estadual; aba "Redes municipais (teste)" com as somas, aviso de que são contas isoladas, e o ranking por perda por aluno com alunos, total e % do Fundeb de um ano.


## 10. O que a rede já ganhou e a medida dos valores (Thiago, 22/12/2026)

- Cartão "O que a rede já ganhou com o resultado": VAAR que entrou de 2023 a 2026 (FNDE; 2026 é o previsto), o de 2025 e 2026, por aluno, e o Ideb da própria rede de 2019 a 2025, com a variação.
- "Para dar a medida": gasto com educação liquidado do ano mais recente (Tesouro, Siconfi, todos os municípios e estados) e, nos municípios de Alagoas, o Fundeb do ano (cota mais complementação). Perda e ganho também em % do gasto de um ano. A arrecadação da rede não está na base.
- Aba das redes municipais: quadro do que entrou em 2025 e 2026, e o cartão "Redes que já ganham: referência para as outras", com o VAAR por aluno, o total, % do gasto, as metades recebidas em 2026 e o Ideb dos anos iniciais de 2019 a 2025, como o Inep publica.
- Cuidado: alguns Ideb municipais de Alagoas em 2025 são muito altos (Santana do Mundaú 10,0; Ibateguara 9,8; Branquinha 9,7; Murici 9,2). A tela mostra o número do Inep com o de 2019 ao lado; a prova do ganho é o dinheiro que entrou.
