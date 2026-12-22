# Requisitos: plano de ganho da rede

Pedido do Thiago em 21/12/2026: o conteúdo que convence um gestor a adotar o EduTrilha. Para cada rede, mostrar:

- o que é preciso para aumentar a arrecadação;
- em quais escolas agir;
- quais escolas, por muito pouco, não subiram de nível;
- quais estão muito atrás e por isso têm muito espaço para melhorar;
- que outras ações tomar;
- quanto essas melhorias podem render.

O conteúdo vai para três lugares: o .md do gestor, o banco (achado da rede e achado da escola) e, por ora, um teste no Observatório. No futuro, só um gestor logado o verá.

Status: **aprovado pelo Thiago em 22/12/2026**, com as respostas abaixo e o pedido das falas do parceiro.

## Redes

Maceió (2704302), Murici (2705507), Palmeira dos Índios (2706307) e a rede estadual de Alagoas (27). As regras valem para qualquer rede, para que os dados possam ser gerados para outras depois.

## Achado da rede

Um achado por fonte de receita que depende do resultado. Cada achado diz o que falta, o que fazer e uma faixa em reais por ano.

| Fonte | O que mede | De onde vem a conta |
|---|---|---|
| VAAR (Fundeb) | 5 condições, aprendizagem e permanência | `vaar_oficial.alavancas`: valor de cada mudança no indicador oficial, com as outras redes paradas |
| ICMS educacional (só AL) | IQEAL, com peso de 0,18 na cota-parte | `receita_por_desempenho.py` |
| Fundeb por matrícula | alunos atendidos (creche, integral, EJA) | `VAL` da portaria |

Regras do achado da rede:

1. O valor é sempre uma faixa (mínimo e máximo), nunca um número só. A faixa vem com a frase "estimativa, não promessa".
2. Se a rede já ganha tudo o que uma fonte permite, o achado diz isso: "manter".
3. Se a rede foi zerada por uma condição, essa condição vem primeiro, porque sem ela nenhuma melhora de nota vira dinheiro.
4. Não prometer que o EduTrilha gera o ganho. A fala do parceiro mostra **como** o EduTrilha ajuda a mexer em cada alavanca (ver "Falas do parceiro").

## Achado da escola

O Ideb não tem meta desde 2021 (`meta_ideb` está vazio em 2025), então "nível" é o **nível do Saeb** da média da escola em Português e em Matemática: degraus de 25 pontos, pela escala do Inep (`saeb_niveis.py`).

Cada escola com Saeb recente cai em um grupo, por disciplina:

| Grupo | Regra proposta | Maceió, rede municipal, 2025 |
|---|---|---|
| Por pouco | até **5 pontos** abaixo do próximo nível, ou do corte de adequado do VAAR (200/225 no 5º ano, 275/300 no 9º) | 13 escolas no 5º ano estão a ≤ 5 pontos do corte; 0 no 9º |
| Muito atrás | mais de **25 pontos** (um nível inteiro) abaixo do corte nas duas disciplinas | 10 das 17 escolas do 9º ano; 0 no 5º |
| Já no adequado | média no corte ou acima, nas duas disciplinas | 22 escolas no 5º ano |
| Aprovação baixa | rendimento < 0,90, o que puxa o Ideb para baixo mesmo com nota boa | 13 escolas |
| Participação baixa | menos de 80% dos alunos fizeram o Saeb, o que pode deixar a escola sem Ideb | a conferir com `inep_saeb_participacao_escola` |

Regras do achado da escola:

1. Só dados recentes: vale a mesma regra do Observatório (um Ideb mais de 2 edições atrás do Brasil não entra).
2. Cada achado diz o tamanho do salto (por exemplo "faltam 3 pontos em Matemática") e uma ação curta (por exemplo "reforço em Matemática para a turma do 5º ano").
3. Cada achado diz quanto a escola pesa no indicador da rede: alunos avaliados sobre o total. Não se calcula reais por escola, porque o Inep faz a conta para a rede toda.
4. A lista de escolas sai em ordem de nome, sem ranking. Os grupos aparecem em blocos.

## Falas do parceiro

Pedido do Thiago em 22/12/2026: falas do parceiro do gestor que mostrem que o ganho é tangível e reforcem o papel do EduTrilha. Elas ficam no .md e no banco, para ir à web.

1. Cada achado, da rede ou da escola, tem uma fala curta em primeira pessoa, no tom da alma do parceiro (`alma-tutor-gestor.md`): "você", respeitoso e direto.
2. A fala tem três partes: o fato com número (o que falta), o valor (faixa em reais, para a rede) e o que o EduTrilha faz nisso (Avaliação Individual, Gestão Escolar ou Tutor).
3. A fala sai de um modelo de texto preenchido pelo script, sem IA, para que todo número seja o da base.
4. Nunca promete valor nem diz que o EduTrilha garante o ganho. Nunca sugere deixar aluno fora da prova nem aprovar sem aprendizagem.

## Onde aparece

1. **.md do gestor:** uma seção nova, "Plano de ganho", em `maceio.md`, `murici.md`, `palmeira-dos-indios.md` e `alagoas-seduc.md`. Contém um resumo da rede, a tabela das fontes com a faixa em reais e as escolas por grupo.
2. **Banco:** duas tabelas novas em `observatorio`: `plano_da_rede` (rede, fonte, situação, ação, valor mínimo, valor máximo, ano) e `plano_da_escola` (escola, etapa, disciplina, grupo, pontos que faltam, peso na rede, ação). São geradas por um script, como as outras de `scripts/observatorio/contexto/`.
3. **Observatório:** uma aba "Plano de ganho (teste)" no município e no estado, com um aviso de que é uma prévia. A rota da API fica marcada para passar a exigir gestor logado quando o login existir.

## Decisões do Thiago (22/12/2026)

1. "Subir de nível" vale pelos dois: o próximo nível do Saeb e o corte de adequado do VAAR, porque os dois trazem recurso.
2. "Por pouco" é até 5 pontos; "muito atrás" é mais de 25 pontos.
3. A aba de teste fica aberta no site, por ora, para testes.

## Limites

- A média da escola não é o indicador do VAAR (o Inep usa a distribuição dos alunos e a desigualdade). O achado da escola mostra onde agir; o dinheiro é sempre da rede.
- 2025 é a última edição do Saeb. O próximo resultado que muda o repasse é o de 2027.
