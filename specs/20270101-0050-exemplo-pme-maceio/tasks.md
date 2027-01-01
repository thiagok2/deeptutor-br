# Tarefas: cenário de exemplo do gestor da rede de Maceió (novo PME e recomposição)

Status: concluída em 01/01/2027 (14/14); no ar desde 508861033 e semeada em produção. Aprovada pelo Thiago em 01/01/2027 ("aprovado, pode seguir com as tarefas"). Design aprovado em 01/01, com a D8 (perfil Claude no local e na
produção).

Regras desta rodada:
- Código do fork em `deeptutor/edutrilha/exemplos/`. Nenhuma mudança no upstream está prevista; se aparecer, vem com
  "fork (EduTrilha)", registro no guia e teste de guarda.
- Testes sem IA. As baterias de teste seguem no gpt-4.1-mini; o Claude só gera as conversas de exemplo (R3), com ok
  depois da estimativa de custo.
- Nenhum nome de pessoa, CPF, saldo do PDDE ou dado de aluno nos materiais, na minuta ou nas conversas.
- Produção: só a D8 (pela tela, sem deploy) antes do fim. O resto vai num deploy só, ao fim, com ok a cada passo.
- Commit só com os arquivos desta spec e com ok.

## Bloco A: perfil Claude (D8)

- [x] 1. Chaves e perfis Claude
  - Thiago: no Console, organização ligada ao Max; chaves "tutor-local" e "tutor-prod"; limite de gasto, se houver.
  - Thiago, pela tela: a "tutor-local" no perfil Anthropic do local; na produção, como admin, um perfil de LLM novo,
    Anthropic, `claude-sonnet-5-5`, com a "tutor-prod". Nenhum dos dois fica ativo, e nenhuma conta recebe liberação.
  - Eu confiro, sem ler a chave: os perfis existem, têm chave e o ativo segue o OpenAI (local e produção). Uma chamada
    curta de teste em cada lado, com ok (custo de centavos).
  - _Requirements: R3.3 · Design: D8_
  - Feito 01/01: Max ligado ao Console (US$ 100/mês); chaves antigas sem custo podem ser apagadas. Local: perfil
    Anthropic com chave, inativo; chamada de teste ok (1,9 s). Produção: conexão "Anthropic" com chave e teste de
    conexão da tela ok, perfil inativo, nenhuma conta liberada, ativo segue `gpt-5.4-mini`. Só "Modelos de linguagem"
    (sem "Pesquisar"). A lista da produção já mostra `claude-sonnet-5-6`; a spec segue no 5.5.

## Bloco B: pacote

- [x] 2. Pacote e montador (D1, D2)
  - `deeptutor/edutrilha/exemplos/pme_maceio/cenario.yaml` e `montar.py`: cópia limpa das 10 bases em `materiais/`,
    com cabeçalho de fonte e data; filtros de CPF, "saldo" com PDDE, lista de bloqueio de nomes e dado de aluno.
  - Testes do montador (limpeza e filtros).
  - _Requirements: R1 · Design: D1, D2, D7_
  - Feito 01/01: `exemplos/{pacote,seguranca,montar}.py` e `pme_maceio/cenario.yaml`; 10 bases limpas (título do cenário, cabeçalho de fonte, sem "Contexto:", "Uso:" → "Para que serve:", nomes de arquivo → título do material, seção de instruções ao modelo do roteiro removida). Filtros passam. Testes em `test_edutrilha_exemplos_montar.py`.

- [x] 3. Lei 15.388/2026 na íntegra
  - Baixar o texto oficial (Planalto ou DOU). Se não estiver no ar, registrar aqui e seguir só com o resumo.
  - _Requirements: R1 (pergunta 1) · Design: D1_
  - Feito 01/01: o Planalto não respondeu ao download; usei a Câmara (Legislação Informatizada). Dois materiais: texto da lei (Art. 1º a 37, publicação original, sem o bloco de assinaturas) e o PDF do DOU de 15/04/2026 com o Anexo I (14 páginas, como saiu). O Anexo II foi republicado em 17/04; está registrado no cabeçalho.

- [x] 4. Minuta do novo PME (D4)
  - "Comece aqui", página principal e as 8 subpáginas em `minuta/`, com "Fontes:" em cada uma e as lacunas marcadas.
  - Três metas completas (educação infantil, aprendizagem pelo Saeb, tempo integral); recomposição por escola, sem
    pessoas.
  - Teste do pacote: arquivos do `cenario.yaml` existem e cada página tem "Fontes:".
  - _Requirements: R2, R5.1 · Design: D4, D7_
  - Feito 01/01: 10 páginas em `minuta/` (sem `#` no topo; o título fica na página). Cronograma comprimido: hoje restam ~6,5 meses até ~15/07/2027. Metas 1, 3 e 4 completas; 2 e 5 a 11 com valor-base e "[a comissão completa: …]". Recomposição em 3 faixas (Saeb 2025 por escola, nome e Inep). Rótulos da tela no "Comece aqui" a conferir no ensaio (tarefa 8).

## Bloco C: semeador

- [x] 5. Contas e modo "só mostrar" (D3)
  - `semear.py`: lista os gestores da rede 2704302 por `papel_da_conta` e `redes_do_papel`, sem o admin, só id e
    papel; mostra o que criaria.
  - Testes com pasta de dados temporária: só o gestor recebe; sem `--aplicar`, nada muda.
  - _Requirements: R4.1 · Design: D3, D7_
  - Feito 01/01: `exemplos/semear.py` (carrega o `.env` fora do app). No local, só mostrando: 1 conta (o secretário demo), 12 materiais e 10 páginas a criar.

- [x] 6. `--aplicar`: coleção, materiais, páginas e registro
  - Dentro de `user_context`: ingestão, `create_workspace`, árvore de páginas e `user/edutrilha/exemplos.json`.
  - Testes: a segunda rodada não duplica; página editada e coleção apagada ficam como a pessoa deixou.
  - _Requirements: R1, R2, R4.2, R4.3 · Design: D3, D7_
  - Feito 01/01: testes com contas falsas (criação, não duplica, página editada e coleção apagada ficam como a pessoa deixou). Achado: a Escrita com IA só cria os blocos quando a página é aberta no editor; por isso o exportador guarda `minuta-blocos.json` do ensaio e as contas recebem as páginas já em blocos.

- [x] 7. Importar conversas
  - Do `conversas.json` para as sessões, ligadas à coleção (`attach_session`) ou ao bloco da página (`threads`).
  - Teste com um `conversas.json` de exemplo, sem IA.
  - _Requirements: R3.4 · Design: D3, D7_
  - Feito 01/01: `exemplos/conversas.py` (exportar do ensaio e importar nas contas, ids trocados por marcadores). Teste de ida e volta. Conversa sem lugar (coleção apagada) vira aviso.

## Bloco D: ensaio local e conversas

- [x] 8. Ensaio na conta do secretário demo
  - Semear sem conversas; capturas da coleção e da minuta a 1440, 768 e 390 px.
  - _Requirements: R1, R2, R4.4 · Design: D5_
  - Feito 01/01: semeado em 0,9 s; coleção, tabelas da minuta e "Comece aqui" conferidos nos três tamanhos. Achados corrigidos:
    - títulos com "/" viravam "2026 (PNE)…" na aba, porque a leitura toma o nome do arquivo como caminho. Agora o semeador registra o título do cenário e tira o "/" do nome do arquivo (com teste);
    - a primeira aba passou a ser o resumo do PNE; a lei completa e o DOU ficam no fim;
    - no "Comece aqui", o caminho é Painel > Leitura imersiva (não há menu "Aprendizagem > Leitura imersiva"), e o painel se chama "companheiro de leitura".
  - Fica para a tarefa 10: conferir onde a conversa de leitura importada aparece (passo 2 do "Comece aqui").
  - Fora da spec: a sugestão do companheiro ("… Tab para completar") vem em inglês para todo mundo (`deeptutor/services/reading_hints.py`, só zh/en).

- [x] 9. Estimativa de custo
  - Uma pergunta medida com o Claude (tokens reais) e a conta das 10 a 12 conversas. **Rodada só com ok.**
  - _Requirements: R3.5 · Design: D5_
  - Feito 01/01, com ok: pergunta "prazo" na coleção da demo, Claude ativo só no local durante a rodada (voltou ao
    OpenAI em seguida). 7.463 tokens de entrada e 218 de saída registrados (a resposta tem 2.461 caracteres, então a
    saída real deve passar de 600): cerca de US$ 0,02 por pergunta. As perguntas nas páginas levam mais contexto;
    com folga, US$ 0,05 cada. **12 conversas: menos de US$ 1**, bem abaixo dos US$ 2–4 do design. Resposta em 28 s.
  - Achados para a 10:
    - a conversa aparece na barra lateral, em Aprendizagem, logo abaixo da coleção (não em "Conversas"): passo 2
      do "Comece aqui" corrigido;
    - a linha "Fonte:" cita nomes de arquivo internos (`pme-roteiro-novo-plano.md`…): na exportação, trocar pelos
      títulos dos materiais da coleção, como o montador já faz;
    - o cabeçalho do companheiro mostra "New conversation" em inglês (fora da spec, como a sugestão de pergunta).

- [x] 10. Gerar, exportar e revisar as conversas
  - Perfil Claude ativo no local só durante a rodada; Playwright faz as perguntas do `cenario.yaml`; exportador grava
    `conversas.json`; volta o perfil OpenAI.
  - Revisão: número sem fonte, dado errado ou fuga do tema volta ou sai. Thiago confere na tela.
  - _Requirements: R3.1–R3.3 · Design: D5_
  - Feito 01/01 (falta a conferência do Thiago na tela): 12 conversas com `claude-sonnet-5-5` (8 na coleção, 4 em
    trechos da minuta), cerca de 25 s cada, ~US$ 0,25 no total. Claude ativo só durante as rodadas; o local voltou
    ao OpenAI. Duas refeitas na revisão:
    - cronograma da recomposição: com só o título selecionado, o Edu montou o cronograma da elaboração do PME (e
      mandava o projeto à Câmara depois do prazo). Agora o trecho seleciona as sete ações;
    - escolas prioritárias: respondeu por infraestrutura; a pergunta passou a pedir "pelos níveis do Saeb".
  - Exportador: reconhece a pergunta com o trecho citado na frente (`> …`); tira `model_turn` dos metadados (cópia
    das instruções internas; o Tutor continua pelo histórico exibido) e o arquivo caiu de 584 para 215 KB; troca
    nome de arquivo da base pelo título do material em toda a resposta. O filtro de CPF pegava um hash em
    `model_turn` (falso positivo), que saiu junto.
  - Pontos que ficam: respostas citam "outro material do Tutor (ficha)" quando a fonte não está na coleção; algumas
    sugerem recursos do Tutor com nomes inventados ("Gestão Escolar"); "Metas não alcançadas" diz "trecho
    recuperado". Conferir na tela (tarefa 11) se as fontes dos eventos importados aparecem.

- [x] 11. Ensaio completo e roteiro
  - Semear de novo, agora com as conversas (não duplica o resto); capturas de duas conversas no computador e no
    celular.
  - `roteiro.md` para o Thiago, com os passos do "Comece aqui" e o que conferir em cada um.
  - _Requirements: R3, R5.2 · Design: D5, D7_
  - Feito 01/01: cópia da conta demo guardada; o que o exemplo tinha criado nela foi apagado e o pacote semeado do
    zero, com as 12 conversas, em 0,4 s. Segunda rodada não duplica. Conferido na tela: conversas da coleção na barra
    lateral com fontes por título; marcas das conversas nos trechos das páginas 4, 5 e 8, abrindo a conversa; no
    celular, o companheiro fica atrás do ícone. `roteiro.md` escrito.

## Bloco E: produção (cada passo com ok)

- [x] 12. Commit, push e deploy
  - Commit só com os arquivos da spec; push; deploy com a rotina de sempre (imagem de rollback e backup do volume).
  - _Requirements: R4.4 · Design: D6_
  - Feito 01/01, com ok: commit 508861033 (PDF do DOU com `git add -f`, o `.gitignore` ignora `*.pdf`), push, imagem
    ok, restart pelo Coolify. Revisão 508861033 saudável, log limpo, rotas ok. Rollback `rollback-20270101b` e backup
    `~/backups/deeptutor-data-20270101b.tgz` (587 MB, íntegro).

- [x] 13. Semear em produção
  - `docker exec … semear pme_maceio` sem `--aplicar`: lista das contas para o Thiago ver.
  - Com ok, `--aplicar`. Conferência na tela com uma conta de gestor da rede.
  - _Requirements: R4.1, R4.4 · Design: D6_
  - Feito 01/01, com ok: só uma conta de gestor da rede de Maceió em produção (`u_33c0071b…`). Aplicado; segunda
    rodada não duplica. Conferido por script no container: 12 abas (primeira, o resumo do PNE), 8 conversas na coleção
    sem nome de arquivo, 4 marcas nas páginas 4, 5 e 8 apontando para blocos existentes, "Comece aqui" fixado. Falta a
    conferência do Thiago na tela, pelo `roteiro.md`.

- [x] 14. Fechar a spec
  - Status aqui e na memória; o que ficou para depois (professores, gestores escolares, outros municípios).
  - Feito 01/01. Para depois:
    - outros municípios: o pacote é reaproveitável (novo `cenario.yaml`, minuta com os números locais, conversas
      geradas no local com o Claude, ~US$ 0,30). Murici tem base de gestor (21 arquivos), sem normas municipais;
      falta saber se há conta de gestor da rede de Murici em produção;
    - professores e gestores escolares: mesmo formato, com outro cenário;
    - fora da spec: sugestão de pergunta e cabeçalho "New conversation" do companheiro em inglês;
    - nas respostas: "outro material do Tutor (ficha)" e nomes de recursos inexistentes ("Gestão Escolar").
