# Tarefas: cobertura de questões por descritor

Status: aprovado pelo Thiago em 28/12/2026.

Regras desta rodada:
- Só o banco local (os scripts recusam outro host).
- Nada em produção e nenhum commit sem ok.
- Sem chamada de API: escrita, resolução cega e juiz na sessão. Se algo precisar da API, aviso antes e uso só o `gpt-4.1-mini`.
- Nenhuma figura existente é alterada. Nenhum arquivo do upstream alterado.
- Pontos de parada para você: tarefas 4, 6, 8 e 13.

## Bloco A: ferramentas

- [x] 1. Comparar a questão nova com todo o descritor (D4, ajuste do código)
  - `banco_questoes/sessao.avaliar` ganha o parâmetro `questoes_do_descritor`; `carregar()` liga à consulta das questões
    ativas do mesmo componente, ano e descritor.
  - Recusa de banco não local no `carregar_questoes.py`, se ainda não houver.
  - Testes: P3 (reprova questão nova parecida com uma do banco), P4 (recusa host não local), P5 (figura de linha existente
    intacta), P6 (sem import do cliente de LLM). Os testes atuais de `sessao` continuam passando.
  - _Requirements: R3.4, R4.3, R7.1, R7.2 · Design: D4, D5_
  - Feito (28/12): `repositorio.do_descritor` e `repositorio.exigir_banco_local` (hosts locais + `EDUTRILHA_HOSTS_LOCAIS`);
    `sessao.avaliar(..., questoes_do_descritor=...)` com uma consulta por descritor e recusa de id que já existe no banco;
    `carregar()` exige banco local. 4 testes novos (P3, P4, P5 e id repetido), 9/9 na sessão, 45/45 em anos e prática.
    Conferido no banco local com `8ano/lote-01-mt --so-conferir`: 100 recusadas como cópia, nada gravado. Os scripts
    precisam do `.env` no shell (`set -a; source .env`).

- [x] 2. Relatório de cobertura (D1)
  - `scripts/cobertura_questoes.py` com `--ano`, `--componente` e `--todos`. Lê os descritores da base (parte 02 nos anos de
    prova; parte 01 e quinzenas da parte 05 nos anos leves), as questões ativas e `livros/questoes-externas/` (se existir).
  - Agrupa as quase iguais (similaridade > 0,8 e regra variante e semente no mesmo nível), lista os grupos, calcula níveis
    cobertos, níveis que faltam e quanto falta para a meta (D3).
  - Saída em `especialistas/questoes/cobertura/<comp>-<ano>.md` e `.json`.
  - Testes: P1 (MT9-2F1FD3 e MT9-1B90C8 no mesmo grupo; distintas ≤ total), P2 (todo descritor da base aparece), P4, P6.
  - _Requirements: R1 · Design: D1, D3, D7_
  - Feito (28/12): `banco_questoes/cobertura.py` (base, quinzenas, externas, `niveis_alvo`, `agrupar`, relatório) e
    `scripts/cobertura_questoes.py` (`--todos`, `--leves`); `repositorio.ativas`. 8 testes (P1, P2, P4, P6, regra do D2,
    metas dos leves). Cerca de 20 s para os anos de prova.
  - Achados: as sementes do EduTrilha estão em triplicata no 9º (231 → 77 distintas; 240 → 80) e em duplicata no 5º
    (52 → 26 em cada componente). Pela regra aprovada (variante junta com a semente no mesmo nível), as 1.385 variantes
    não contam: faltam MT9 223, LP9 88, MT5 198, LP5 94 (603). Contando as variantes que passaram no portão (similaridade
    ≤ 0,8): MT9 167, LP9 0, MT5 163, LP5 47 (377). Anos leves: cerca de 1.045. **Decisão pendente do Thiago.**

## Bloco B: o que falta nos anos de prova

- [x] 3. Mapa de níveis por descritor (D2)
  - `especialistas/questoes/cobertura/niveis.json` para MT 9º, MT 5º, LP 5º e LP 9º: faixa de níveis, nível `comum` e
    `figura`, a partir da parte 01 de cada base e dos níveis das sementes.
  - Cada descritor com uma linha de justificativa (qual trecho da escala) em `niveis.md`, para conferência.
  - _Requirements: R2.2, R2.3 · Design: D2_
  - Feito (28/12): `niveis.json` e `niveis.md` com 101 descritores (MT9 37, MT5 28, LP5 15, LP9 21). Faixa = do menor ao
    maior nível citado na escala; um só nível citado → um abaixo e um acima. Teste confere o mapa contra a base.
    Regra do D2 ajustada: as que sobram vão para o comum e os vizinhos imediatos.

- [x] 4. Relatório dos anos de prova. **Parada:** você confere o relatório e o `niveis.json`.
  - Rodar a tarefa 2 com o mapa da 3 para MT 9º, MT 5º, LP 5º e LP 9º.
  - Comparar com os números do pedido (MT 9º 23 de 37 etc.) e explicar as diferenças.
  - Conta exata de questões a escrever por ano e componente.
  - _Requirements: R1, R2 · Design: D1, D2, D8_
  - Relatório com níveis (28/12): faltam MT9 234, MT5 175, LP5 76, LP9 113 (598). Pela quantidade: 167, 163, 47 e 0; o
    resto é para cobrir níveis, porque todas as questões de um descritor (semente e variantes) têm o nível da semente.
    Os descritores sem questão e com poucas batem com o pedido. Conferido pelo Thiago (28/12): `niveis.md` ok e LP 9º
    entra por último nos anos de prova (tarefa 11a), só para cobrir níveis.

## Bloco C: itens públicos

- [x] 5. Levantamento de itens públicos (D6)
  - Pesquisa na web: INEP/Saeb (itens liberados, matrizes e escalas, guias, cadernos antigos da Prova Brasil) e Saveal
    (revistas pedagógicas, boletins).
  - `livros/questoes-externas/levantamento.md`: por fonte, título, URL, ano, página, descritores, texto da licença ou do
    termo de uso, data da consulta e proposta (usar, só referência, descartar). Foco nos descritores que mais faltam.
  - _Requirements: R6.1, R6.3 · Design: D6_
  - Feito (28/12): `livros/questoes-externas/levantamento.md`. Achado principal: compilação de 36 itens do INEP (MT 9º,
    códigos IT_, sem gabarito nem descritor), licença do portal CC BY-ND 3.0. 9 itens sem figura caem em descritores
    vazios (D3 D11 D18 D19 D25 D26×2 D27 D34); 6 com figura ficam como referência (redesenhar seria derivação). Saveal sem
    itens públicos. Nada copiado.

- [x] 6. **Parada:** você decide cada fonte do levantamento.
  - _Requirements: R6.4_
  - Decidido (28/12): 9 itens do INEP sem figura entram sem mudança e com crédito; os 6 com figura só como referência;
    fontes 3 e 4 só se faltar; Saveal descartado por ora.

- [x] 7. Itens externos aprovados (se houver fonte com "usar")
  - JSON em `livros/questoes-externas/<comp>-<ano>/EXT-<fonte>-<nnn>.json` com `fonte` e `licenca`; resolução cega e juiz
    em lote próprio; reprovados saem. Relatório (tarefa 2) de novo.
  - _Requirements: R6.2 · Design: D6_
  - Em andamento (28/12): lote `livros/questoes-externas/lotes/ext-01-mt9` com os 9 itens (gabarito do negrito do PDF);
    `carregar()` passou a comparar a questão nova também com os itens externos aprovados. IT_037263 tem defeito no próprio
    item (pede o dobro e o gabarito é a medida simples). Licença literal e publicação original no INEP ainda não achadas.
  - Feito (28/12): 8 aprovados (resolução cega + juiz; 3 notas nossas corrigidas) em `livros/questoes-externas/mt-9ano/`
    (D3, D11, D18, D19, D25, D26 ×2, D34). IT_037263 reprovado (sem alternativa correta). Antes de publicar: confirmar a
    licença literal e achar a publicação original no INEP.

## Bloco D: escrever e carregar

- [x] 8. MT 9º, primeiro lote (`9ano/cob-01-mt`, 15 a 20 questões). **Parada:** você confere uma amostra.
  - Começar pelos descritores com zero questões e com figura (geometria), para testar as figuras cedo.
  - Fluxo D4: escrever, embaralhar, `lote_cego.py`, resolvedor cego, juiz (com a descrição do nível), `--so-conferir`,
    carga, relatório.
  - _Requirements: R2, R3, R4 · Design: D4, D5_
  - Em andamento (28/12): `9ano/cob-01-mt`, 20 questões (D3, D4, D8, D11, D12, D17 ×3; D35 ×2), 13 com figura conferida
    como imagem; portão local ok.
  - Carregado no banco local (28/12): 20/20. Correções no caminho: q006 (rótulos da figura ambíguos → cotas por fora;
    reclassificada de D4 para D10, nível 7, a pedido do juiz), q019 (bloom), q018 (nota). MT 9º: faltam 206 (eram 234);
    sem questão só D5 e D27. Amostra em `cob-01-mt/amostra.md`. Amostra liberada pelo Thiago (28/12): seguir com os lotes.

- [x] 9. MT 9º, demais lotes até zerar o que falta (P7), com relatório depois de cada carga.
  - _Requirements: R2.1, R2.2, R2.3 · Design: D4, D8_
  - `cob-02-mt` (N9-MT-021–046, 26): juiz reclassificou q027 (D27→D10 n7) e q039 (D18→D20 n4), nota da q044;
    carregado 26/26.
  - `cob-03-mt` (047–071, 25): cega 25/25; juiz subiu o nível de 8 (D22 1→2/2→3, D25 5→7, D34 4→5) e corrigiu
    a nota da q068; carregado 25/25. MT 9º: faltam 162.
  - `cob-04-mt` (072–099, 28; D6, D9, D14, D2, D18, D27): juiz 25/28 — q077, q085, q093 refeitas e rejulgadas;
    carregado 28/28.
  - `cob-05-mt` (100–128, 29; D4, D35, D26, D36, D17): 6 ajustes (níveis, bloom, 2 distratores equivalentes);
    carregado 29/29.
  - `cob-06-mt` (129–153, 25; D7, D8, D10, D12, D15): q135 refeita (figura já mostrava as diagonais), q134/q150
    distratores, 2 níveis; carregado 25/25.
  - `cob-07-mt` (154–186, 33; D21, D24, D29, D23, D30, D31): q168 distrator, q171 nível; carregado 33/33.
  - `cob-08-mt` (187–210, 24; D16, D20, D32, D33, D1): juiz subiu D20 de 2 para 3; q189/q209 alternativas refeitas;
    carregado 24/24.
  - `cob-09-mt` (211–241, 31; D3, D11, D13, D37, D22 n1, D34 n4 e faltas pontuais): 11 ajustes do juiz; 30/31
    carregadas; q234 recusada pelo portão como quase igual à N9-MT-058 (0,81) e reescrita, em novo julgamento.
  - Relatório (28/12, após o lote 9): MT 9º com os 37 descritores com ≥ 8 distintas; faltam 11, só de distribuição
    por nível (D20 n2 ×3, D34 n4 ×2, D25 n5, D26 n6, D29 n7, D11 n5, D14 n6, D37 n3). q234 reescrita e carregada:
    faltam 10. Thiago mandou seguir para MT 5º (28/12); ficam pendentes as 10 por nível e a proposta de tirar D20 n2 e
    D34 n4 do `niveis.json` (não aprovada).
  - Ponto para o Thiago: níveis "um abaixo" do mapa (D20 n2, D22 n1, D34 n4) foram recusados pelo juiz; a escala
    não cita a habilidade ali. Propor tirar esses níveis da faixa em `niveis.json`.
  - Figuras: o renderizador (MuPDF) ignora `stroke-dasharray`; tracejado desenhado em segmentos.

- [x] 10. MT 5º, lotes até zerar o que falta. Primeiro os 4 descritores sem questão (D15, D16, D19, D25).
  - _Requirements: R2 · Design: D4, D8_
  - [x] cob-01-mt (N5-MT-001..032): D15, D16, D19, D25; 9 ajustes do juiz; carregado 32/32.
  - [x] cob-02-mt (N5-MT-033..060): D13, D17, D18, D20, D21; 6 ajustes do juiz; carregado 28/28. Relatório: 0 sem
    questão, faltam 119.
  - [x] cob-03-mt (N5-MT-061..087): D7, D8, D9, D10, D23, D26, D27; juiz trocou 4 de D8 para D9 (D8 = conversão de
    unidades de tempo; D9 = início, fim e duração); carregado 27/27.
  - [x] cob-04-mt (N5-MT-088..115): D8, D9, D10, D14, D22, D23 (relógios, moedas, retas); carregado 28/28.
  - [x] cob-05-mt (N5-MT-116..146): D11, D12, D24, D28 e sobras; juiz corrigiu descritores (D19 = problema de
    adição/subtração; D20 = de multiplicação/divisão); carregado 31/31.
  - [x] cob-06-mt (N5-MT-147..170): D1, D3, D4, D6; carregado 24/24.
  - [x] cob-07-mt (N5-MT-171..190): D2, D5 e sobras; carregado 20/20.
  - Relatório final: 28/28 descritores com 8 ou mais distintas; faltam 7, todas de distribuição por nível (D14 n4,
    D17 n8, D19 n4, D1 n4, D2 n4, D5 n5, D8 n7): o juiz moveu o nível das questões escritas para elas.

- [x] 11. LP 5º, lotes até zerar o que falta (D3, D6, D10, D13, D15 e o que o relatório mostrar). Cada questão com texto
  próprio (texto longo repetido cai como cópia no portão).
  - _Requirements: R2 · Design: D4, D8_
  - [x] cob-01-lp (N5-LP-001..028), cob-02-lp (029..055), cob-03-lp (056..080): 80 questões, carregadas 80/80.
  - Relatório: 15/15 descritores com 8 ou mais distintas; faltam 9, só por nível (D1 n5, D4 n4 e n8, D12 n6 ×2, D5 n4,
    D9 n3 ×2, D14 n6). Lição: o juiz reprova alternativa certa mais longa que as outras.

- [x] 11a. LP 9º, lotes só para cobrir os níveis que faltam (113 no relatório de 28/12). Cada questão com texto próprio.
  - _Requirements: R2.2 · Design: D2, D4 · decisão de 28/12_
  - Feito 28/12: `9ano/cob-01..05-lp` (N9-LP-001..113), 113/113 carregadas; 15 ajustes do juiz (corretas longas, níveis, um provérbio
    trocado de descritor, referente ambíguo). Relatório: 21/21, faltam 0.
- [x] 11b. As 26 por nível dos anos de prova (ok do Thiago, 28/12).
  - `niveis.json`: D20 (MT 9º) 3–4 e D34 5–6. Lotes `9ano/cob-10-mt` (16), `5ano/cob-08-mt` (14), `5ano/cob-04-lp` (16), com duas
    candidatas por vaga; 6 ajustes do juiz. Relatório: MT 9º, MT 5º e LP 5º com faltam 0.

## Bloco E: anos leves

- [x] 12. Relatório dos anos leves (3º, 4º, 6º, 7º, 8º, MT e LP) com as metas do D3; conta exata do que falta.
  - _Requirements: R5.1, R5.2 · Design: D1, D3_
  - 28/12: faltam 1 045 (915 nas habilidades das quinzenas, 130 nas demais); 32 descritores sem questão. Por ano: MT3 119,
    LP3 87, MT4 106, LP4 107, MT6 161, LP6 84, MT7 151, LP7 60, MT8 110, LP8 60. Relatórios em
    especialistas/questoes/cobertura/<comp>-<n>ano.md.

- [x] 13. **Parada:** você vê a conta dos anos leves antes de eu começar.
  - _Requirements: R5.2_
  - 28/12: ok do Thiago ("pode começar pelo 3º ano").

- [x] 14. Lotes por ano e componente (`<n>ano/cob-NN-<mt|lp>`), primeiro as habilidades das quinzenas, depois as demais;
  relatório depois de cada carga. Os ids novos entram nas quinzenas (`deeptutor/edutrilha/quinzena/dados/<comp>-<ano>.json` e parte 05 da base), para chegarem à Prática e ao quiz
  dos anos leves, que leem a lista da quinzena.
  - _Requirements: R5 · Design: D3, D4_
  - [x] 3º ano MT: cob-01-mt (N3-MT-301..330), cob-02-mt (331..378), cob-03-mt (379..419): 119 questões, carregadas
    119/119. Relatório: 28/28, faltam 0. 109 ids ligados às quinzenas (EF03MA18 e EF03MA21 não têm quinzena).
  - [x] 3º ano LP: cob-01-lp (N3-LP-301..343), cob-02-lp (344..387): 87 questões, carregadas 87/87. Relatório: 24/24,
    faltam 0. 83 ids ligados às quinzenas (EF03LP06 está em duas; EF03LP02 e EF03LP10 não têm quinzena).
    Lição: `embaralhar_lote.py` remapeia `resolucao.json` se ele estiver na pasta; ao regenerar, mover (não copiar).
  - [x] 4º ano MT: cob-01..03-mt (N4-MT-301..406), 106/106 carregadas, relatório 28/28, faltam 0; 76 ids ligados às quinzenas (EF04MA12, 13, 14, 23, 24 e 26 sem quinzena).
  - [x] 4º ano LP: cob-01..04-lp (N4-LP-301..411), 111/111, 27/27, faltam 0; 103 ids ligados (EF04LP08, 11 e 16 sem quinzena). 4 itens extras de nível 3 cobriram o que o juiz rebaixou. Lição: o `embaralhar_lote.py` troca B/C/D soltos também na nota ("°C" virava "°A", "4º B"); nas notas, não usar letras como nome.
  - [x] 6º ano MT: cob-01..06-mt (N6-MT-301..461), 161/161, 34/34, faltam 0; 141 ids ligados (EF06MA23, 28, 33 e 34 sem quinzena).
  - [x] 6º ano LP: cob-01..02-lp (N6-LP-301..384), 84/84, 23/23, faltam 0; 84 ids ligados. Lição: letra de regra de grafia na nota ("antes de P e B") também é trocada pelo embaralhador; escrever em minúscula.
  - [x] 7º ano MT: cob-01..06-mt (N7-MT-301..452), 152 novas, 34/34, faltam 0; 117 ids ligados (EF07MA21, 25, 26, 28, 29, 30, 36 sem quinzena). q452 com resolução não estritamente cega (conta conferida à parte).
  - [x] 7º ano LP: cob-01..02-lp (N7-LP-301..360), 60 novas, 20/20, faltam 0; 60 ids ligados. Quando o juiz pediu para baixar o nível e isso deixaria faltar n3 (q411 MT, q306 e q312 LP), a questão foi reescrita mais difícil.
  - [x] 8º ano MT: cob-01..04-mt (N8-MT-301..411), 111 novas, 27/27, faltam 0; 101 ids ligados (EF08MA16 e 27 sem quinzena).
  - [x] 8º ano LP: cob-01..02-lp (N8-LP-301..360), 60 novas, 20/20, faltam 0; 60 ids ligados. O juiz cobrou muito a correta mais longa que as outras: escrever as corretas curtas desde o início.

## Fechamento

- [x] 15. Relatório final de todos os anos (P7) e rodada de pytest dos módulos tocados.
  - Feito 28/12: `especialistas/questoes/cobertura/relatorio-final.md`. Anos leves com faltam 0; MT 9º, MT 5º e LP 5º com
    8 ou mais distintas em todos os descritores, mas faltam 26 por nível (10 + 7 + 9), então o P7 fica pendente; LP 9º na 11a
    (113). pytest: 117 passaram; `montar_quinzenas.py --conferir` sem diferença.
  - Rodada final (28/12): P7 atendido em todos os anos; pytest 117 passaram; quinzenas sem diferença.
  - _Requirements: R1, R2, R5_
- [x] 16. Avisar a spec do acervo (`20261228-0851`) para recarregar os livros de questões com o banco novo.
  - Feito 28/12: aviso no topo de `specs/20261228-0851-acervo-dos-livros/tasks.md` (rodar `base` e `livro` de novo antes de 12b, 14 e 16).
- [x] 17. Commit (com ok). Produção (questões, externas) só com ok, depois, em outra rodada.
  - Commit local em 28/12 (ok do Thiago), sem push; fora do commit: outras specs, `livros/` (exceto `questoes-externas/`) e o
    aviso na spec do acervo (pasta ainda não versionada). Pendentes: push, carga em produção (com ok), 26 por nível e 11a.
  - 28/12 (ok do Thiago): commit e07444991 (níveis e LP 9º). Carga em produção com `scripts/copiar_questoes_prod.py` desta spec
    (só insert): 1 721 TUTOR_NOVO novas do 3º ao 9º; em produção 2 721 de 2 721. Itens externos não entraram (licença a
    confirmar). Falta o push, que em `develop` já faz o deploy; as quinzenas novas dos anos leves só aparecem depois dele.
  - _Requirements: R7.1_

## Status

- 28/12: requisitos, design e tarefas aprovados. Tarefas 1–3 feitas; variantes contam (decisão de 28/12); tarefa 4 conferida; LP 9º por último (11a); tarefa 5 feita; tarefa 6 decidida; tarefa 7 feita; tarefa 8 feita (amostra liberada); tarefa 9 feita (241 N9-MT; 10 pendentes por nível); tarefa 10 feita (190 N5-MT; 7 pendentes por nível); tarefa 11 feita (80 N5-LP; 9 pendentes por nível); tarefa 12 feita (anos leves: faltam 1 045); tarefa 13 ok; tarefa 14: 3º ano feito (MT 119, LP 87) 4º ano feito (MT 106, LP 111) e 6º ano feito (MT 161, LP 84) e 7º ano feito (MT 152, LP 60) e 8º ano feito (MT 111, LP 60), faltam 0, quinzenas ligadas; tarefa 14 concluída, próxima 15 (relatório final).
