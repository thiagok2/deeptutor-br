# PME de Maceió 2015–2025 na base do gestor: tarefas

Status (02/01/2027): tarefas 1–8 feitas; base do gestor de Maceió no ar em produção. Pendentes: normas de Maceió em
produção e commit (com ok).

1. [x] Arquivo novo `conhecimento/gestor/maceio/2704302-maceio-pme-2015-2025-texto.md` (design 2). Os 19 textos de meta
       conferidos palavra por palavra com o PDF e os números conferidos contra o texto extraído.
2. [x] `.anotacao.yaml` do arquivo novo (`gerar_fontes.py --situacao`: ok).
3. [x] `bases.yaml`: arquivo novo na lista `so` de Maceió. (A spec 20270102-0013 pôs `2704302-maceio-regioes.md` na mesma
       lista, em paralelo.)
4. [x] Normas de Maceió: Lei 6.493/2015 confirmada e 12 normas novas na tabela (COMED, Estatuto e carreira do
       magistério, eleição de diretores, Uex, Alfabetiza Maceió, CEMPA...); dois itens de "não encontrado" ajustados.
5. [x] Atualizados metas-pme, gestao-desigualdade, infraestrutura-acessibilidade, censo-bairros-vagas,
       contexto-demografia-financas (na busca) e profissionais-educacao, sintese-integrada, respostas-diretas (Git).
       Hash das 8 anotações renovado (todas estavam em dia antes); alerta da lei tirado de metas-pme (resolvido).
6. [x] Spec 20270102-0013: nota no R4 e tarefa 18c (seção "As regiões no PME de 2015" no `md_regioes.py`).
7. [x] Reindexado o parceiro de Maceió no local e rodadas as 7 perguntas (`perguntas-teste-pme2015.md`,
       gpt-4.1-mini). Rodada 1 (`build/gestor-testes/pme2015-r1.json`): 6 certas; a armadilha (meta de Ideb) citou 5,6
       como "meta numérica" (é o Ideb alcançado em 2025). Correção: linha "o plano não fixa número de Ideb" na meta 7.
       Rodada 2 (`pme2015-r2.json`): 7 de 7. `rodar_perguntas.py` ganhou o conjunto `pme2015`.
       O parceiro de normas não foi reindexado no local (o script refaz todas as bases, inclusive a nacional).
7b. [x] Pedido do Thiago (02/01): pontos de partida do plano no placar (`metas-pme.md`, metas 2, 4, 9, 11 e 16) e o número
       de hoje dos conselhos junto do de 2015 (`gestao-desigualdade.md`). Perguntas 8 e 9 novas. Rodada 3 (9 perguntas):
       7 certas, 2 parciais; após o ajuste dos conselhos, a 9 certa (rodada 4). A 8 segue parcial por uma contradição antiga
       da base: `contexto-demografia-financas` diz 7,7% de analfabetos em 2022 (92,3% alfabetizados) e `metas-pme` diz
       91,6%. Conferir a fonte dos dois (fora desta spec).
8. [x] Produção, 02/01/2027, com ok do Thiago (`publicar_producao.py --executar`, token de admin gerado no contêiner):
       `gestor-maceio` (10 arquivos, com o texto do PME; **sem** `2704302-maceio-regioes.md`, tirado do `bases.yaml` só
       durante a publicação a pedido do Thiago e devolvido logo depois), `gestor-alagoas` (25) e alma e bases trocadas
       nos 23 parceiros do gestor e nos 2 do 9º ano. **Efeito não previsto:** a base `comum` do professor também foi
       refeita e levou `especialistas/base/comum/neurodivergencia-na-sala.md` (não versionado, rascunho para revisão do
       Igor, spec 20261228-0851, que dizia "só entra quando o Thiago decidir"). Thiago pediu "o que mantém qualidade e
       convergência da base": a `comum` do professor foi refeita em produção sem ele em 02/01 (4 arquivos, plano conferido
       antes: só a `comum`); o arquivo segue no local para a spec 20261228-0851. Base de normas de Maceió: não publicada (não há script de produção).
       Republicada em 02/01 com as regiões (11 arquivos), a pedido do Thiago, junto com a tarefa 23 da spec 0013.
9. [x] Commit af73fd541 (develop, sem push), com ok do Thiago. Antes: commit (só com ok), só com os arquivos desta spec (a spec 0013 mexe em `bases.yaml` e `censo-bairros-vagas` também).
