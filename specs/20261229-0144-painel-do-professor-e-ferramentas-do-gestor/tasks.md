# Tarefas: painel do professor e ferramentas do gestor

Status: aprovado pelo Thiago em 29/12/2026. Design aprovado em [design.md](design.md). Concluída em 29/12/2026: 15/15,
em produção (a258a680d).

Regras desta rodada:
- Só local; nada em produção, nem commit, push ou deploy sem ok.
- Sem chamada de IA; testes sem rede. Se for preciso testar a API, só o gpt-4.1-mini.
- Lógica no fork; no upstream só a chamada com "fork (EduTrilha)", registrada em `como-estender-o-fork.md` com guarda.
- Nunca exibir nome de pessoa nem saldo do PDDE.
- Pontos de parada para você: tarefas 6 e 13.

## Bloco A: o servidor (fechar e abrir)

- [x] 1. Modo do gestor no servidor (D1)
  - `deeptutor/edutrilha/ferramentas/__init__.py` e `modo.py`: `modo_do_gestor(user_id)` (sem arquivo, valor inválido ou
    erro → `"gestor"`) e `guardar_modo(user_id, modo)` em `edutrilha_modo.json` na raiz da conta.
  - Rota `POST /api/edutrilha/modo` (só gestor e admin "como gestor da rede"; 400 para valor fora de
    `gestor|professor|normas`; 403 para docente), registrada no manifesto do servidor como as outras rotas do fork.
  - Testes: ler sem arquivo, gravar e ler, valor inválido, docente recusado.
  - _Requirements: R5.6, R7.2 · Design: D1_
  - Feito 29/12: `ferramentas/modo.py` (`modo_do_gestor`, `guardar_modo`, escrita atômica) e `ferramentas/api.py`
    (`GET` e `POST /api/edutrilha/modo`; o `GET` serve à tela para alinhar o modo). Admin grava o próprio modo (raiz do
    admin). Desvio pequeno do D1: o arquivo fica em `<raiz da conta>/edutrilha/modo.json`, na mesma pasta do estado da
    cota. Entrada nova em `server.json` (prefixo `/api/edutrilha`, auth `authenticated`) e `router_index.json` regerado
    (entraram também as rotas dos livros, que estavam fora do índice; o índice é só otimização). A linha de `server.json`
    vai para `como-estender-o-fork.md` na tarefa 14. `tests/multi_user/test_edutrilha_ferramentas_modo.py`: 15 testes
    verdes; testes vizinhos (painel, painel do gestor, home do docente, política) 46 verdes.

- [x] 2. Política por perfil e modo (D2)
  - `politica_docente.py`: `mastery_path` sai de `POLITICA_DOCENTE`; nova `POLITICA_GESTOR` (capacidades `chat`,
    `deep_question`, `immersive_reading`; superfícies `chat`, `books`, `reading`, `escrita_ia`; leitura com envio,
    `material_ids: ["*"]`, `extensions: []`; `guiada: True`).
  - `politica_da_conta`: perfil gestor → `modo_do_gestor`; "professor" → `POLITICA_DOCENTE`. Conferir
    `ver_como.politica_vista` (admin "como gestor da rede" segue o modo guardado do admin).
  - Testes: docente; gestor sem arquivo de modo; gestor no modo professor; gestor no modo normas (= gestor); admin sem
    política; aluno igual a hoje.
  - _Requirements: R6.1, R7.1, R7.4, R7.5, R7.6 · Design: D2_
  - Feito 29/12: `politica_docente.py` com `POLITICA_GESTOR`, `SUPERFICIE_ESCRITA_IA`, `PERFIS_DE_GESTOR` e
    `politica_do_perfil(perfil, modo)`; `politica_da_conta(user_id, modo=None)` lê o modo guardado do gestor; o docente
    perdeu `mastery_path` e o envio na leitura (`allow_upload: False`). `ver_como.politica_vista`: vendo um gestor ou como
    gestor da rede, vale o modo do **admin**. Front: `home-guiada.ts` sem `mastery_path` nos modos (mesmo conjunto do
    servidor). Testes: `test_edutrilha_politica_por_modo.py` (17), ajuste em `test_edutrilha_politica_docente.py` e em
    `web/tests/edutrilha-home-guiada.spec.tsx`. Bateria `tests/multi_user/`: 1173 verdes; vitest da home guiada: 27 verdes.

- [x] 3. Trilha e IA da escrita fechadas nas rotas (D3)
  - `ferramentas/rotas.py::superficie_do_fork(caminho, metodo)` (só conta guiada; senão `None`): Trilha → `trilha`;
    `/api/documents/actions/…` → `escrita_ia`.
  - Chamada no começo de `_learning_surface_for_path` (`api/routers/auth.py`), com import protegido.
  - Testes de rota com conta falsa: Trilha 403 para docente e gestor; `documents/actions/edit` 403 para docente e gestor no
    modo professor, passa para gestor no modo gestor; `/api/documents` (criar, ler, editar, apagar) e `/api/notebooks`
    continuam abertos ao docente (o teste `test_professor_guarda_notas_e_cadernos` segue verde); admin passa em tudo;
    leitura 403 para docente e gestor no modo professor, passa no modo gestor.
  - Inventário (D10): `ferramentas/inventario.py` com as rotas do Caderno (`co_writer`), cada uma `ia` ou `sem_ia`, e o
    teste que compara com as rotas registradas; `superficie_do_fork` usa as `ia` dessa lista.
  - _Requirements: R6.1, R7.1, R7.3, R7.4, R7.5, R7.7 · Design: D3, D10_
  - Feito 29/12: `ferramentas/inventario.py` (Caderno e cadernos de registros, 43 rotas classificadas), `ferramentas/rotas.py`
    (`superficie_do_fork`: Trilha → `trilha`; `/api/documents/actions/…` → `escrita_ia`, inclusive ação nova ainda fora do
    inventário; política ilegível → fecha; conta não guiada → upstream) e a chamada no começo de
    `_learning_surface_for_path` (`api/routers/auth.py`, 6 linhas). Desvio: import **sem** proteção, como as outras
    chamadas do fork nessa função; com proteção, uma falha de import abriria a Trilha.
  - **Achado (decisão do Thiago pendente):** guardar no caderno (`/api/notebooks/actions/add-record` e
    `add-record-with-summary`) gera um resumo pelo modelo quando a tela não manda resumo, para professor e gestor, fora
    da cota. A tela de hoje (`SaveToNotebookModal`) usa `add-record-with-summary` sem resumo, então todo "guardar" do
    professor chama o modelo. Marcado `ia` no inventário; nada fechado.
  - Outro achado, sem ação: o índice de aprendizagem (`/api/dashboard/learning-index`, upstream) lista trilhas já
    existentes da conta pela superfície "chat" (só leitura, sem IA); abrir uma dá 403.
  - Testes: `test_edutrilha_ferramentas_rotas.py` (25) e `test_edutrilha_ferramentas_inventario.py` (5); `tests/multi_user/`
    1203 verdes. `tests/api/test_knowledge_router.py` tem 25 falhas (401) que já existiam sem esta mudança (conferido
    com a mudança guardada à parte).

- [x] 4. Companheiro do Caderno fechado ao professor, no servidor (D3)
  - `ferramentas/turno.py::conferir_turno(policy, payload)`: recusa turno com `note_document_id` quando a política não tem
    `escrita_ia` (mensagem do D3). Conferir antes onde o `note_document_id` está no payload que chega a
    `apply_learning_policy`.
  - Chamada em `apply_learning_policy` (`multi_user/learning_access.py`), junto da cota.
  - Testes: docente recusado; gestor no modo gestor aceito; turno sem nota igual a hoje; conta sem política igual a hoje.
  - Feito 29/12: `ferramentas/turno.py` (`conferir_turno`: recusa `note_document_id` **e** `note_generation`, que é o
    preencher bloco da página). O `note_document_id` chega como chave do payload em `apply_learning_policy`
    (`services/session/turns/request_preparer.py`, que transforma o `PermissionError` em erro do turno, como a cota).
    Chamada em `apply_learning_policy` **antes** da cota (turno recusado não abre janela de cota), 5 linhas, import sem
    proteção (com proteção, uma falha abriria o companheiro). `test_edutrilha_ferramentas_turno.py`: 13 verdes;
    `tests/multi_user/` 1216 verdes. `tests/services/session/test_regenerate.py` tem 2 falhas que já existiam sem as
    mudanças desta spec (conferido com elas guardadas à parte).
  - _Requirements: R7.1 · Design: D3_

- [x] 5. Cota antes das ações de IA que não são turno (D4)
  - `ferramentas/cota.py::conferir_rota(metodo, caminho)`: para `/api/documents/actions/…` de conta guiada não admin, roda
    `cota.verificacao.avaliar`; `Bloqueio` → `PermissionError` com a mensagem do chat; outro erro deixa seguir.
  - Chamada em `require_learning_surface` depois da conferência de superfície.
  - Inventário da leitura (D10): rotas de `reading` e `reading_extensions` em `inventario.py`, cada uma `ia` ou `sem_ia`
    (leitura de código, sem IA; inclui o envio de PDF, EPUB e link); as `ia` que não são turno entram em `conferir_rota`.
    Anotar o achado aqui.
  - Decisão do Thiago (29/12): o resumo por IA ao **guardar no caderno** (`/api/notebooks/actions/add-record` e
    `add-record-with-summary`) também passa por `conferir_rota`, para professor e gestor. Salvar continua igual; só quem
    está no limite recebe a mensagem da cota. (Opcional, por economia: só conferir quando o pedido não traz resumo.)
  - Testes: bloqueado → 403 com a mensagem; erro de medição → passa; admin → não confere; rota fora da lista → não confere.
  - Feito 29/12: inventário da leitura (`LEITURA`, 52 rotas; `LEITURA_EXTENSOES`, 5). Rotas `ia` fora do turno: dica de
    pergunta (`GET …/ask-hint`, modelo de tarefa, guardada 30 min), envio de material (`POST /materials`,
    `library/import-urls`, `library/import-zim-article`, `materials/{id}/retry`: podem transcrever áudio/vídeo pela voz ou
    descrever imagens, `image_caption` hoje desligado), leitura em voz alta e ações das extensões (fechadas pela política).
    Organizar notas e mandar ao caderno só copiam texto. PDF e EPUB sem legenda de imagem não chamam o modelo.
  - `ferramentas/cota.py::conferir_rota(metodo, caminho, modelo)`: casa pelo modelo de caminho resolvido; reaproveita
    `verificar_turno(policy, {})` (mesmas regras do chat). Chamada em `require_learning_surface` dentro do `try` (4
    linhas). Vale para professor (resumo do caderno) e gestor; admin não confere.
  - Regra reforçada pelo Thiago (29/12): **só o aluno é zero IA**; professor usa IA dentro da cota, sem alguns serviços.
    Teste novo `test_edutrilha_ferramentas_aluno.py`: aluno recebe 403 em toda rota `ia` do inventário, na Trilha, e não
    tem turno de chat nem da nota.
  - Testes: `test_edutrilha_ferramentas_cota.py` (20), `..._aluno.py` (17), inventário (9). `tests/multi_user/` 1257
    verdes; `tests/notes`, `co_writer`, `reading` e dois de `tests/api` 610 verdes.
  - _Requirements: R6.2, R6.3, R6.4 · Design: D4_

- [ ] 6. **Parada:** você confere o servidor
  - Subo o Tutor local (8035/8036) e mostro, com contas de teste: professor recebe 403 na Trilha e nas ações da escrita e
    guarda notas; gestor no modo gestor abre a leitura; no modo professor, não.
  - Paro só o que eu subi.
  - Feito 29/12 (conferência pelo servidor): 8035/8036 estavam ocupadas por um Tutor de outra sessão (de 28/12 23:20,
    sem recarga, código antigo), que não foi tocado. Subi só o backend na 8045, com acessos de teste locais (2 contas
    vinculadas: um docente e um gestor da rede; admin), sem chamar IA (ações com corpo inválido). Resultado:
    professor 403 na Trilha, nas ações da escrita, na leitura e no modo; 200 em cadernos e notas. Gestor no modo gestor:
    leitura 200, ações da escrita 422 (passou da guarda), Trilha 403; no modo professor: leitura 403, ações 403, Trilha
    403, cadernos 200; de volta ao modo gestor, leitura 200. Admin: Trilha 200, leitura 200. Depois: apagados os
    arquivos que o teste criou no gestor (`edutrilha/modo.json` e `cota.json`, que não existiam), cota do professor
    conferida intacta, backend da 8045 parado. Falta o ok do Thiago para o bloco B.

## Bloco B: as telas

- [x] 7. Rota `/api/edutrilha/ferramentas` e modo no front (D1, D9)
  - Rota: `{"leitura": bool, "escrita_ia": bool}` lida da política atual.
  - Front: `ferramentas.ts` (`useFerramentas`); `definirModoDoGestor` chama `POST /api/edutrilha/modo`; ao abrir o Tutor, envia
    uma vez o modo guardado no navegador.
  - Testes: rota por perfil e modo; vitest do envio do modo (sem rede: `apiFetch` falso).
  - _Requirements: R5.6, R6.6 · Design: D1, D9_
  - Feito 29/12: `GET /api/edutrilha/ferramentas` em `ferramentas/api.py` (`ferramentas_da_politica`: leitura = superfície
    `reading` + capacidade `immersive_reading`; escrita = `escrita_ia`; admin sem política tem tudo; erro → nada).
    Front: `meuParceiro.ts` envia o modo (`POST /api/edutrilha/modo`) a cada troca e uma vez ao abrir, só quando a conta é
    de gestor (ou admin como gestor), em fila; `modoNoServidor()` espera o último envio.
    `features/edutrilha/ferramentas/ferramentas.ts` (`buscarFerramentas`, `useFerramentas`, que pergunta de novo a cada
    troca de modo, depois do envio). Testes: 2 novos em `test_edutrilha_ferramentas_modo.py` (17 no arquivo);
    `web/tests/edutrilha-ferramentas.spec.tsx` (6); vitest do fork 332 verdes; `tsc` sem erro.

- [x] 8. Dados do painel do professor (D5)
  - `painel/professor.py` e `GET /api/edutrilha/painel/professor`: `tem_turma`, `anos` (ano, rótulo, turmas com escola,
    `especialistas` MT/LP), `pedagogico`, `livros`.
  - Testes com Ficha falsa: anos agrupados e em ordem; duas turmas no mesmo ano; ano sem especialista (1ª série do médio,
    educação infantil); sem turma; rede sem normas; livros indisponível → `null`; nenhuma chave de nome de pessoa.
  - _Requirements: R2.1, R2.2, R2.4, R2.5, R2.6, R3.1, R3.3, R4.1–R4.3 · Design: D5_
  - Feito 29/12: `painel/professor.py` (`anos_das_turmas`, `resumo`) e `GET /api/edutrilha/painel/professor` em
    `painel/api.py` (docente e gestor; admin na própria tela e aluno: 403). Especialista "existe" = está no mapa **e** a
    conta o enxerga (`visible_partner_cards`, a mesma conferência do chat). Anos: 1º–9º, depois séries do médio, depois
    "Outras turmas" (sem ano: educação infantil). Acréscimo ao D5: até 40 turmas por ano na resposta, com
    `turmas_total` (o gestor da rede no modo professor alcança muitas turmas; o resto se escolhe no chat). Livros =
    publicados e prontos que o perfil lê (`permissao_para`). Cada parte falha sozinha. `test_edutrilha_painel_professor.py`
    (10, inclui nenhuma chave de nome de pessoa); `tests/multi_user/` 1269 verdes.

- [x] 9. Tela do painel do professor (D5)
  - `web/app/(utility)/painel-do-professor/page.tsx` e `features/edutrilha/painel/PainelDoProfessor.tsx`.
  - `contexto/selecao.ts::escolherTurmaEComponente(escolaId, turmaId, componente)` (grava direto, sem alternar).
  - Blocos: especialistas por ano (seletor de turma quando há mais de uma), parceiro pedagógico (`abrirNormas`), livros,
    banco de questões, "Nova conversa". Desabilitados com o motivo (R2.4, R2.5, R3.3, R4.3).
  - Quem não é professor vai ao seu início (R1.4).
  - Vitest: escolha da seleção; cartões desabilitados por caso.
  - _Requirements: R1.1, R1.3, R1.4, R2, R3, R4 · Design: D5_
  - Feito 29/12: página `/painel-do-professor` e `PainelDoProfessor.tsx`; `escolherTurmaEComponente(turmaId,
    componente, escolaId?)` (a escola só vai para o gestor). Cartão do especialista desabilitado com "Ainda sem
    especialista para este ano"; sem turma, especialistas e banco com "Para quem tem turma"; rede sem normas, parceiro
    pedagógico com "Ainda não disponível na sua rede"; livros sempre abertos; servidor fora → aviso e "Nova conversa".
    Mais de 40 turmas no ano: "Mostrando X de Y turmas. As outras você escolhe no chat." Quem não é professor vai ao seu
    início (só depois que o início real chega). `tests/edutrilha-painel-do-professor.spec.tsx` (9); vitest
    `tests/edutrilha-` 341 verdes; tsc sem erro. Os 12 avisos de `act` em 3 arquivos antigos (contexto,
    gestor-professor, home-do-gestor) já existiam no HEAD.

- [x] 10. Painel como página inicial (D6)
  - `inicio.ts::inicioDaConta` com o modo do gestor; docente e admin "vendo como" docente → `/painel-do-professor`;
    trocar de modo leva ao início do novo modo.
  - Vitest: tabela do D6 inteira.
  - _Requirements: R1.2, R1.2a · Design: D6_
  - Feito 29/12: `inicioDaConta(status, modo)` + `eDocenteNoStatus`; `useInicio` lê o modo (com `useMeuParceiro`, um
    pedido por sessão) e `useInicioDecidido` (`null` até o status chegar). Painel do gestor: "Conversar como professor"
    grava o modo e abre `/painel-do-professor`; no modo professor, `/painel-do-gestor` manda ao do professor. Painel do
    professor: "Voltar ao modo gestor" (só gestor) → modo gestor + `/painel-do-gestor`. Explicação da ação "professor"
    trocada para o painel do professor. A troca "Como gestor / Como professor" dentro do chat continua no chat (é da
    conversa). Testes: tabela do D6 (12 casos) e 3 da volta/permanência em `edutrilha-painel-do-professor.spec.tsx`;
    3 do modo em `edutrilha-painel-do-gestor.spec.tsx`; expectativas antigas (docente → `/chat`) ajustadas em
    painel-do-gestor e painel-do-admin. Vitest fork 360 verdes; tsc ok. Bateria web inteira: 3 falhas em
    `sidebar-lazy-history` e `integration/chat-messages`, iguais no HEAD (pré-existentes).

- [x] 11. Painel do gestor: livros, Leitura imersiva e Escrita com IA (D7)
  - `itens.ts`: chaves `livros`, `leitura`, `escrita` e `exemplos` (textos do R5.3 e R5.4, palavra por palavra).
  - `painel/api.py`: `acoes.leitura` e `acoes.escrita` pela política do modo gestor.
  - `PainelDoGestor.tsx`: entradas e lista de exemplos.
  - Testes: rota com as ações; vitest das entradas visíveis e dos exemplos.
  - _Requirements: R5.1–R5.5 · Design: D7_
  - Feito 29/12: `painel/api.py::_ferramentas_do_gestor` (política do perfil no modo gestor, via
    `ferramentas_da_politica`; admin "como gestor da rede" vale GESTOR_REDE; falha → as duas fechadas) → `acoes.leitura`
    e `acoes.escrita`. `itens.ts`: entradas `livros` (sempre), `leitura` e `escrita` (só com a ação), `exemplos`
    (R5.3/R5.4 palavra por palavra; tela põe a primeira letra maiúscula), `aviso` (AVISO_DA_LEITURA, em destaque no
    cartão, D9) e `TELA_DA_ACAO` (livros, leitura, escrita, equipe abrem a tela sem trocar de modo). Testes: 3 novos +
    rota atualizada em `test_edutrilha_painel_gestor.py` (15); 6 novos no vitest do painel do gestor (19). Vitest fork
    366 verdes; tsc ok; `tests/multi_user/` 1272 verdes.

- [x] 12. Companheiro e cartões (D3, D9)
  - `co-writer/[docId]/page.tsx`: `companheiroDoFork(Companion)` (nada para quem não tem `escrita_ia`).
  - `CaminhosDoProfessor.tsx`: "Leitura imersiva" ativo para quem tem `leitura`; Trilha continua desabilitada.
  - (Título do Caderno e aviso na página da leitura saíram: reforço de sync de 29/12; o aviso fica no cartão do gestor.)
  - Vitest das funções do fork.
  - _Requirements: R5.2, R6.5, R6.6, R7.1 · Design: D3, D8, D9_
  - Feito 29/12: `ferramentas/companheiro.tsx::companheiroDoFork` (com `escrita_ia` o companheiro de sempre; sem, um
    aviso curto com o mesmo texto da recusa do servidor e botão de fechar, em vez de painel vazio; carregando, nada).
    `co-writer/[docId]/page.tsx`: import + `const CompanheiroDoFork = companheiroDoFork(Companion)` no módulo (não no
    render, para não remontar) + `companion={CompanheiroDoFork}`. `CaminhosDoProfessor.tsx`: Leitura imersiva →
    `/learning/reading` quando `useFerramentas().leitura`; Trilha fechada para todos. Vitest: 5 em
    `edutrilha-ferramentas.spec.tsx` (inclui guarda da página e texto igual ao do `turno.py`), 2 em
    `edutrilha-livros-publicacao.spec.tsx`. Vitest fork 373 verdes; notas/Co-Writer/aprendizagem do upstream 105 verdes;
    tsc ok.

- [x] 13. **Parada:** você confere na tela
  - Professor: começa no painel do professor; especialista certo por ano/componente; parceiro pedagógico; livros; banco;
    Caderno sem o companheiro, notas funcionando.
  - Gestor: começa no painel do gestor; três entradas com exemplos e o aviso da leitura; Leitura imersiva e Escrita com
    IA abrem; no modo professor, começa no painel do professor e as ferramentas somem.
  - Menu lateral do gestor (se aparecer "Leitura imersiva", conferir se está ok).
  - 29/12, primeira olhada do Thiago (admin "como gestor da rede", modo professor) na 8036: tudo desabilitado e "O painel
    não carregou". Causa: o servidor da 8035 é o Tutor de outra sessão, no ar desde 28/12 sem recarregar (as rotas novas
    dão 404); o EduTrilha (8001) estava no ar. Ajustes pedidos e feitos:
    - "⌂ Início › página" no alto de toda tela (`identidade/CaminhoDeVolta.tsx`, dentro do `CabecalhoIdentidade` do
      fork; sem chamada nova no upstream): leva ao início do perfil da tela, inclusive admin vendo como gestor/professor;
      não aparece na própria página inicial. `tests/edutrilha-caminho-de-volta.spec.tsx` (5).
    - Painel do gestor: Livros, Leitura imersiva e Escrita com IA logo no começo, antes dos números
      (`FERRAMENTAS_DO_GESTOR`); conversas e equipe continuam embaixo.
    - Painel do professor: servidor fora → "Indisponível agora" nos cartões, em vez de "Para quem tem turma"/"Ainda não
      disponível na sua rede" (motivos que não eram verdade).
    - Página do Caderno: de volta a `companion={companheiroDoFork(Companion)}` numa linha (o teste do upstream
      `co-writer-workspace.spec.tsx` exige a página com menos de 20 linhas); o fork guarda um invólucro por companheiro.
  - Conferido na tela pelo Thiago em 29/12, com o Tutor novo na 8035/8036 (o antigo, de outra sessão, parado com o ok
    dele).

## Bloco C: fechamento

- [x] 14. Guardas de sync e documentação do fork (D10, R8.1)
  - 4 linhas novas (mais a entrada de `server.json`) na tabela de `specs/docs/como-estender-o-fork.md`, citando o
    inventário de rotas.
  - Testes de guarda: cada chamada do fork nos 3 arquivos do upstream (falha se sumir num sync).
  - _Requirements: R8.1 · Design: D10_
  - Feito 29/12: 5 linhas na tabela de `como-estender-o-fork.md` (auth.py ×2, learning_access.py, página do Caderno,
    server.json) e um parágrafo do inventário de rotas. `tests/multi_user/test_edutrilha_ferramentas_guardas.py` (4):
    cada chamada na função certa, na ordem certa (superfície do fork antes do "chat"; cota depois da superfície;
    companheiro antes da cota) e marcada "fork (EduTrilha)". A guarda da página do Caderno fica no vitest
    (`edutrilha-ferramentas.spec.tsx`); a de `server.json`, em `test_edutrilha_ferramentas_modo.py`.

- [x] 15. Bateria completa local e status da spec
  - Testes do fork (Python e vitest) e `tsc` do front; registrar resultado aqui.
  - Commit, push e deploy: **só com o seu ok**, um passo de cada vez (mensagem de uma linha, sem Co-Authored-By). Em
    produção não há DDL: só a imagem nova e o restart.
  - Bateria de 29/12 (depois dos ajustes da 13): `tests/multi_user/` 1276 verdes (3 pulados); vitest do web 2178, com 3
    falhas antigas (`sidebar-lazy-history` 1, `integration/chat-messages` 2, iguais no HEAD) e os 12 avisos de `act`
    antigos; `tsc` sem erro. Upstream ligado (notes, co_writer, reading, fork, api, modules, architecture,
    services/session): mesmas falhas do HEAD rodado com o login ligado (401 em tests/api; modules/architecture do
    ambiente; `test_regenerate` instável, 2 subtestes nos dois lados); `test_router_loader` passou a passar (índice
    regerado).
  - Commit a258a680d (29/12, com ok), push e deploy no mesmo dia: imagem `a258a680d` no ar, healthy; rotas novas
    respondem 401 em produção; sem DDL. Rollback: `rollback-20261229` (revision 69fbb5a15) e
    `~/backups/deeptutor-data-20261229.tgz` no ampere-oracle. Falta só a conferência do Thiago em produção.
