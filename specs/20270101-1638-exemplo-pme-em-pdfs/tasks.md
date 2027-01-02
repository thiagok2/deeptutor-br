# Tarefas: coleção do exemplo do PME de Maceió em PDFs oficiais

Status: concluída em 02/01/2027 (14/14). No ar desde o deploy 8b9b2877c e semeada em produção na conta de gestor da rede
de Maceió. Falta só o Thiago conferir na tela pelo `roteiro.md`. Tarefas aprovadas pelo Thiago em 01/01/2027 ("aprovado, pode seguir com as tarefas até o final"). Design aprovado em 01/01 com as duas propostas
("aprovado com as propostas"): ficam os 11 materiais, e a apresentação de 2015 fica com a origem "SEMED Maceió,
2015, arquivo recebido da secretaria".

Regras desta rodada:
- Código do fork em `deeptutor/edutrilha/exemplos/`. Nenhuma mudança no upstream está prevista; se aparecer, vem com
  "fork (EduTrilha)", registro no guia e teste de guarda.
- Testes sem IA e sem os PDFs reais. O Claude (Sonnet, local) só gera as conversas, depois da medição (tarefa 6).
- Nenhum CPF, saldo do PDDE ou dado de aluno. Nomes de autoridades ficam só onde já estão nos documentos oficiais.
- Nada de deploy no meio: um deploy só, no fim, e produção com ok a cada passo.
- Commit só com os arquivos desta spec e com ok.

## Bloco A: pacote

- [x] 1. Campos novos e preparação dos PDFs (D2)
  - `pacote.Material` com `fonte`, `baixado_em` e `nota`; `carregar` lê os três.
  - `montar.preparar_pdf(origem, destino)`:
    - comprime as imagens acima de 3 MB;
    - recusa com menos de 80% das páginas com texto ou mais de 5 MB;
    - passa os filtros de segurança (CPF, saldo do PDDE, dado de aluno) no texto, sem a lista de nomes.
  - O montador recebe a pasta de origem dos PDFs por argumento.
  - Testes com PDFs pequenos gerados no teste.
  - _Requirements: R1.3, R1.4, R1.5 · Design: D2, D6_
  - Feito 01/01: `Material` com `fonte`, `baixado_em`, `nota`, `original` (nome na pasta de origem) e `paginas`
    (recorte, ex. "1-48"). `preparar_pdf`:
    - comprime acima de 1 MB, com segunda passada a 100 dpi se ainda passar de 3 MB, e fica com o original se a
      compressão não reduzir;
    - aceita uma página sem texto (capa ou contracapa) além da fração de 80%.
    Testes em `test_edutrilha_exemplos_montar.py` (8 novos).

- [x] 2. Os 11 materiais no pacote (D1)
  - Preparar os 10 PDFs de `pme-fontes/` e do scratchpad com os nomes do D1. Comprimir também os PMEs de Maceió e de
    Fortaleza se isso os reduzir; meta de no máximo 15 MB no total.
  - Gerar `resumo-sintese-integrada.md` pelo montador, com "Resumo do Tutor" no título.
  - Apagar de `materiais/` os 11 `.md` antigos.
  - `cenario.yaml`: `versao: 2`, materiais na ordem do D1, com fonte, data e nota.
  - Adicionar os PDFs com `git add -f` só no commit (tarefa 11).
  - _Requirements: R1.1, R1.2, R1.4 · Design: D1_
  - Feito 01/01: 10 PDFs e o resumo em `materiais/`, 17 MB no total (meta de 15 não alcançada: o PME de Maceió cresce
    se comprimido e a cartilha fica em 4,3 MB). Achados:
    - a edição do DOM de Fortaleza traz, depois do PME, atos com CPF de pessoas; o filtro barrou, e o material ficou
      com as páginas 1 a 48 (lei e anexo);
    - `alagoas.pdf` tem 3 páginas e a última só com um link, daí a regra da contracapa.
    `cenario.yaml` na versão 2, com as 8 perguntas novas da coleção. Originais em `pme-fontes/` e no scratchpad.

## Bloco B: semeador

- [x] 3. Troca da versão 1 para a 2 (D5)
  - Coleção: `begin_workspace_deletion`. As conversas do exemplo são apagadas; as do gestor só saem da pendência e
    ficam na barra lateral.
  - Materiais: `delete_material` só nos do registro.
  - Páginas: troca as 10 se nenhuma foi editada depois da semeadura (1 min de folga); se houver edição, mantém a
    minuta e avisa. Páginas do gestor dentro da minuta sobem para a raiz. As threads e sessões das 4 conversas da
    minuta saem junto.
  - Registro limpo e criação normal em seguida.
  - Plano sem `--aplicar`: "trocar versão 1 → 2", com as contagens do que sai e do que fica.
  - _Requirements: R4 · Design: D5_
  - Feito 01/01: `semear._trocar_versao` roda antes da criação quando o registro está numa versão menor.
    - Material do exemplo que a pessoa pôs noutra coleção fica, com aviso.
    - Coleção apagada pela pessoa fica apagada.
    - Sem `--aplicar`, devolve uma cópia do registro como ficaria, e o plano mostra o que seria criado.
    - `Resultado.troca` traz as linhas do que sai e do que fica.

- [x] 4. Testes da troca (D6)
  - Troca completa; conversa do gestor na coleção fica; material do gestor fica; página editada mantém a minuta;
    página do gestor dentro da minuta sobe para a raiz; segunda rodada não duplica; plano não apaga nada.
  - Rodar também os testes anteriores (`test_edutrilha_exemplos_semear.py` e `_montar.py`).
  - _Requirements: R4 · Design: D6_
  - Feito 01/01: 3 testes novos (troca completa com conversa, material e página da pessoa, plano e segunda rodada;
    minuta editada; coleção apagada). 42 testes passam nos dois arquivos. O teste das fontes legíveis passou a usar
    materiais próprios, porque a versão 2 não tem mais as bases em `.md`.

## Bloco C: minuta

- [x] 5. Fontes em duas linhas e "Comece aqui" (D4)
  - Nas 10 páginas, "Fontes:" vira "Bases do Tutor: …" e "Na coleção: …" (títulos do D1). A página 5 aponta a lista
    de escolas para as bases do Tutor.
  - "Comece aqui": a primeira aba é a lei do PNE, a coleção é de documentos oficiais e planos de outros municípios, e
    há um passo novo para subir os PDFs da própria secretaria.
  - Mesmas mudanças no `minuta-blocos.json`, sem mudar os ids dos blocos onde estão as 4 conversas da minuta.
  - _Requirements: R3 · Design: D4_
  - Feito 01/01: nas 9 páginas, "Bases do Tutor: …" e "Na coleção: …" (títulos do D1), nos `.md` e nos blocos; a
    linha nova ganhou um bloco próprio.
    - O passo 7 do "Comece aqui" virou "Subir os PDFs da secretaria", em vez de um passo novo, e continuam "oito
      coisas".
    - Os passos 3 e 4 passaram a usar perguntas que os PDFs respondem.
    - Achado: o passo 2 nos blocos ainda tinha o texto antigo ("em Conversas, abra…"), que foi para a produção na
      versão 1; agora está igual ao `.md`.
    - Teste das fontes reescrito (duas linhas, títulos da coleção existem, iguais nos blocos).

## Bloco D: conversas

- [x] 6. Medição com uma conversa
  - Semear a versão 2 na conta de demonstração local, sem conversas da coleção.
  - Claude Sonnet ativo no local só durante a rodada. Rodar a `prazo` e anotar os tokens.
  - Se passar de 15 mil tokens de entrada, parar e mostrar ao Thiago o custo estimado das outras 7.
  - _Requirements: R2.3 · Design: D3_
  - Em andamento 01/01. A versão 2 foi semeada na conta de demonstração (troca 1 → 2 ok; cópia da versão 1 em
    `demo-v1-antes-pdfs-20270101.tgz` no scratchpad). `conversas.json` ficou só com as 4 da minuta.
  - Achado: todo turno do gestor vai para o parceiro dele (`edutrilha/contexto/ligacao.py`, `aplicar`), e o modelo do
    chat repassa a resposta como veio. O parceiro não vê o PDF: a resposta sai das bases (`pme-roteiro-novo-plano.md`),
    sem `[p.N]`; gastou 9,9 mil tokens. Perguntar "neste documento…" não mudou nada.
  - Teste local, sem commit: turno com `reading_material_id` não vai para o parceiro. A resposta passou a citar a lei
    com página ([p.13], [p.13-14]) e trechos literais, mas gastou 128 mil tokens de entrada (103 mil em cache) e
    1,7 mil de saída, uns US$ 0,08 no Sonnet. Passou do teto de 15 mil: parado para decisão do Thiago. O Tutor local
    voltou ao OpenAI.
  - Decisão do Thiago (01/01): prioridade é o custo, mas a conversa do gestor no momento de venda vale impressionar;
    se pesar em produção, volta ao simples. Aprovados: chave, teto de rodadas e 4 conversas em vez de 8.
  - Feito 01/01:
    - Chave no `cota.json` do sistema: `leitura_pelo_documento` (padrão ligada; `false` volta ao parceiro, sem deploy) e
      `leitura_max_rodadas` (padrão 2). `ligacao.aplicar` põe `edutrilha_teto_rodadas` no turno de leitura; o valor do
      navegador é descartado.
    - Upstream, três linhas (registradas em `como-estender-o-fork.md`): `TurnRuntimeContext.max_loop_rounds`, o
      executor passa o teto, `effective_max_rounds` usa `min(rodadas, max(teto, piso))`.
    - 6 testes novos em `test_edutrilha_contexto_ligacao.py` (chave, teto, valor do navegador, JSON inválido, piso,
      guarda de sync).
    - O que pesa é a base de ~15 mil tokens reenviada a cada rodada, não as páginas lidas. Com o teto, a pergunta
      medida caiu de 6 para 3 chamadas (128 mil → 54 mil tokens de entrada; ~42 mil → ~31 mil UU). O teto não é duro:
      depois dele o laço ainda tem até 3 rodadas de fechamento, e a de Fortaleza fez 105 mil.
    - O PDF da lei é só o Anexo I (metas), sem os artigos: a pergunta do prazo não tem resposta nele. Virou
      `metas-aprendizagem` (Objetivo 5).

- [x] 7. As conversas da coleção (4)
  - Rodar as perguntas do D3, cada uma com o material aberto.
  - Revisar:
    - citam o documento (e a página, quando vier);
    - sem nome de arquivo interno nem nome de pessoa fora do que está no documento.
  - Refazer as fracas. O Tutor local volta para o OpenAI ao fim.
  - _Requirements: R2.1, R2.2, R2.3 · Design: D3_
  - Feito 01/01: ficaram `metas-aprendizagem` (lei), `metas-alfabetizacao-2015` (PME de Maceió), `ica-maceio` (dados)
    e `meta-fortaleza` (outro município). Todas citam página. A do PME de 2015 foi refeita com a pergunta focada na
    alfabetização (a primeira parou na metade). A do ICA diz que o PDF não traz o número exato de Maceió: confere, o
    texto só tem "até 50%" e os 25% de não alfabetizados. O Tutor local voltou ao OpenAI.

- [x] 8. Exportar as conversas
  - `conversas.json` com as 8 novas da coleção e as 4 da minuta (mesmo texto, presas às páginas novas). Filtros de
    segurança no arquivo.
  - Registrar o custo total aqui.
  - _Requirements: R2 · Design: D3_
  - Feito 01/01: `conversas.json` com 4 da coleção e 4 da minuta; sessões de medição ficaram de fora sozinhas. Tirada
    a frase de passagem colada no começo da de Fortaleza. Montador e 42 testes ok.
  - "Comece aqui": o passo 2 aponta a conversa das metas de aprendizagem (cita a página); "companheiro" virou
    "Tutor de leitura" (pedido do Thiago).
  - Custo no Sonnet: ~US$ 0,06 da medição com teto + ~US$ 0,23 das 5 rodadas (4 + 1 refeita), ~US$ 0,30 no total
    (mais ~US$ 0,10 das medições anteriores). Na cota, as 4 ficaram entre 15 e 36 mil UU (média ~25 mil; via parceiro
    seriam ~10 mil).

## Bloco E: ensaio e fechamento

- [x] 9. Ensaio da troca na conta de demonstração
  - Voltar a conta de demonstração à versão 1 (cópia de segurança da spec anterior) e criar nela uma conversa à mão
    na coleção antiga.
  - Rodar o plano e depois `--aplicar`. Conferir na tela e por script:
    - 11 abas, a primeira é a lei;
    - 8 conversas da coleção e 4 da minuta;
    - "Fontes:" em duas linhas;
    - a conversa feita à mão continua na barra lateral.
  - Rodar de novo: não duplica.
  - _Requirements: R4 · Design: D7_
  - Feito 02/01: conta restaurada na versão 1 (o estado do ensaio ficou em `demo-v2-ensaio-20270102.tgz` no
    scratchpad) e uma conversa "do gestor" criada na coleção antiga. O plano mostrou "trocar versão 1 → 2: sai a
    coleção com 12 materiais e 8 conversas do exemplo; ficam 1 conversas da pessoa; sai a minuta com 10 páginas".
    Aplicado: coleção antiga apagada, conversa do gestor mantida, coleção nova com 11 materiais e 4 conversas, minuta
    com 10 páginas e 4 conversas. A segunda rodada não cria nada. Na tela: tudo em pt e "Tutor de leitura". Achado: a
    sugestão da caixa de pergunta vinha em inglês, corrigido na spec 20270101-2353 (D5).

- [x] 10. Roteiro do Thiago
  - Atualizar o `roteiro.md` da spec anterior, ou criar um nesta spec, com os passos da coleção nova.
  - _Design: D7_
  - Feito 02/01: `roteiro.md` nesta spec, valendo também para a 20270101-2353.

- [x] 11. Commit (com ok)
  - Feito 02/01: `760660e7b` (esta spec) e `a52e87e3f` (títulos e termos, spec 20270101-2353).
  - Depois, a pedido do Thiago: o expediente do PME de Maceió (p. 4 a 6, nomes de pessoas) coberto por um aviso, sem
    mudar a numeração (campo `ocultar` no `cenario.yaml`; o montador cobre depois de comprimir e grava com deflate de
    imagens e fontes, senão o arquivo ia de 3 para 5,4 MB).
  - Só os arquivos desta spec: código, pacote (PDFs com `git add -f`), testes e a pasta da spec. Mensagem curta, sem
    linha de atribuição.

- [x] 12. Push e deploy (com ok)
  - Feito 02/01, com ok: push (junto foi 7935117b8, style(livro), de outra sessão), imagem :latest conferida no
    servidor, restart pelo Coolify. Revisão 8b9b2877c saudável, log limpo, api e web 200, 11 materiais na imagem.
    Rollback `rollback-20270102` (revisão 508861033) e backup `~/backups/deeptutor-data-20270102.tgz` (589 MB, íntegro).
  - Push, workflow, etiqueta de rollback, cópia do volume, restart pelo Coolify e conferências de sempre.

- [x] 13. Produção (com ok)
  - Feito 02/01, com ok: plano mostrado (sai a versão 1 com 12 materiais e 8 conversas e a minuta com 10 páginas;
    nenhuma conversa da pessoa na coleção), `--aplicar` na conta u_33c0071b… e segunda rodada diz "coleção existe".
  - Semeador sem `--aplicar` na conta de gestor da rede de Maceió; mostrar o plano; depois `--aplicar`; conferir por
    script; segunda rodada não duplica.

- [x] 14. Fechar a spec
  - Status, memória e o que ficou para o Thiago conferir na tela.
  - Feito 02/01: status acima; falta a conferência do Thiago pelo `roteiro.md` (entrar como gestor da rede de Maceió).
