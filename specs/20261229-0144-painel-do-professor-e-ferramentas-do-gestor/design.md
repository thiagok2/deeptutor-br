# Design: painel do professor e ferramentas do gestor

Status: aprovado pelo Thiago em 29/12/2026, com "sim" às três perguntas. Requisitos aprovados em [requirements.md](requirements.md).

Premissas:

- **Regra do fork:** a lógica fica em `deeptutor/edutrilha/ferramentas/` (novo), `deeptutor/edutrilha/painel/` e
  `web/features/edutrilha/painel/`. Nos arquivos do upstream entra só a chamada, com "fork (EduTrilha)", registrada em
  `specs/docs/como-estender-o-fork.md` e com teste de guarda.
- **Sem IA nas tarefas**, sem mudança de banco nem de infraestrutura.

O que o código já faz (conferido em 29/12, só leitura):

- **Política por perfil.** `politica_docente.py` dá a mesma política aos três perfis (`POLITICA_POR_PERFIL`):
  capacidades `chat`, `deep_question`, `mastery_path`; superfícies `chat`, `books`; `guiada: True`. A política entra pela
  ligação em `multi_user/learning_access.py` (`learning_policy_for_user`).
- **Guarda das rotas.** Toda rota com `"auth": "learning"` (Co-Writer, Trilha, Leitura, livros) passa por
  `require_learning_surface` (`api/routers/auth.py`), que pergunta a superfície a `_learning_surface_for_path` e confere
  na política. A Trilha (`/api/mastery-paths`, `/api/dashboard/learning-library/mastery`) cai em "chat"; `/api/documents`
  cai no fork `superficie_dos_cadernos()` ("chat" para a conta guiada).
- **Cota.** Só no início do turno do chat (`apply_learning_policy` → `verificar_turno`), e só para conta `guiada`. O
  **registro** do gasto já é por conta: toda chamada ao modelo grava em `usage.sqlite3` da raiz do usuário atual
  (`services/llm/metrics.py` → `ledger_path()`). Então o que o gestor gastar nas duas ferramentas já conta; falta
  **conferir o limite antes** nas rotas que não são turno.
- **Co-Writer = "Caderno".** Em português o Co-Writer se chama "Caderno" (`locales/pt/app.json`: "Co-Writer" e
  "Learning notebook"), e é onde o professor guarda as notas. A IA da página é o **companheiro** (`NoteCompanion`, ligado
  em `app/(workspace)/co-writer/[docId]/page.tsx`): uma conversa no chat com `note_document_id`, que passa pela política
  e pela cota como qualquer turno. As rotas `/api/documents/actions/*` (edit, edit-react, automark) só são usadas pelo
  `CoWriterWorkspace` antigo, mas continuam abertas no servidor.
- **Leitura imersiva.** A conversa ao lado do material é um turno com a capacidade `immersive_reading` (passa pela
  cota). As extensões (vocabulário, quiz, guia, tradução, leitura em voz alta) seguem `reading.extensions` da política:
  lista vazia = nenhuma (`allowed_reading_extensions`). Com `material_ids: []`, a política recusa todo material já
  enviado (`assert_learning_material`); o gestor precisa de `["*"]` (cada conta só vê os próprios materiais).
- **Modo do gestor.** Fica só no navegador (`localStorage`, `definirModoDoGestor`) e vai ao servidor dentro do turno do
  chat (`modoParaEnvio`). As rotas REST não o recebem.
- **Página inicial.** `web/features/edutrilha/painel/inicio.ts`: admin → `/painel`; gestor → `/painel-do-gestor`;
  os demais → `/chat`.
- **Especialista.** O servidor escolhe pelo par (componente, ano) da turma escolhida (`contexto/parceiro.py`); a seleção
  com turma + componente basta, sem estação (`_componente` usa `selecao.componente`).

## D1. O modo do gestor passa a ser guardado no servidor

Para o servidor limitar o gestor no modo professor (R5.6, R7.2) nas rotas REST, o modo precisa chegar a elas.

- **Escolha:** guardar o modo no servidor, por conta, num arquivo pequeno na raiz do usuário
  (`edutrilha_modo.json`, `{"modo": "gestor" | "professor" | "normas"}`). Módulo `edutrilha/ferramentas/modo.py`:
  `modo_do_gestor(user_id) -> str` (sem arquivo ou erro: `"gestor"`) e `guardar_modo(user_id, modo)`.
- Rota nova `POST /api/edutrilha/modo` (só conta de gestor, e admin "como gestor da rede"; valida o valor).
- No navegador, `definirModoDoGestor` (fork) passa a chamar a rota além do `localStorage`; ao abrir o Tutor, o front
  envia uma vez o modo guardado no navegador, para alinhar contas que já tinham modo antes desta spec.
- **Alternativa descartada:** um cabeçalho `X-EduTrilha-Modo` em todo pedido. Exigiria mexer no `apiFetch` do upstream e
  o gestor pode trocar de modo quando quiser de qualquer jeito.
- Duas abas em modos diferentes: vale o último escolhido. O limite organiza o uso; a barreira de custo é a cota.
- O turno do chat continua levando o modo no payload, como hoje (nada muda no destino do parceiro).

## D2. Política por perfil **e** modo

`politica_docente.py` ganha `POLITICA_GESTOR` e a escolha passa a olhar o modo:

| Quem                              | Capacidades                                  | Superfícies                        | Leitura                                  |
|-----------------------------------|----------------------------------------------|------------------------------------|------------------------------------------|
| DOCENTE                           | `chat`, `deep_question`                      | `chat`, `books`                    | sem envio, sem materiais (como hoje: fechada) |
| Gestor no modo professor          | igual ao docente                             | igual ao docente                   | igual ao docente                          |
| Gestor no modo gestor (e normas)  | `chat`, `deep_question`, `immersive_reading` | `chat`, `books`, `reading`, `escrita_ia` | envio liberado, `material_ids: ["*"]`, extensões `[]` |
| Administrador                     | tudo (sem política), como hoje               |                                    |                                          |

- `mastery_path` sai das capacidades de todos (R7.4).
- `escrita_ia` é uma superfície nova, só do fork, usada pelas rotas de IA da escrita (D3).
- `guiada: True` continua nas duas políticas (a cota vale para as duas).
- `politica_da_conta(user_id)`: perfil gestor → `modo_do_gestor(user_id)`; "professor" → política do docente.
- **Extensões da leitura continuam fechadas** para o gestor (`extensions: []`): fica a conversa com a IA ao lado do
  material, que já passa pela cota. Vocabulário, quiz e leitura em voz alta ficam para depois (voz é reservada para
  acessibilidade). Ver pergunta 2.
- O menu lateral do upstream filtra por superfície; com `reading`, o gestor pode passar a ver "Leitura imersiva" no menu.
  É aceitável (R5.2 permite o menu); conferir na tarefa da tela.

## D3. Rotas fechadas: Trilha e IA da escrita

Uma função do fork, `ferramentas/rotas.py::superficie_do_fork(caminho, metodo) -> str | None`, chamada **no começo** de
`_learning_surface_for_path` (uma chamada, antes do laço do upstream). Só age para conta `guiada`; senão devolve `None` e
o upstream segue igual.

| Caminho                                                     | Superfície   | Quem tem                 |
|-------------------------------------------------------------|--------------|--------------------------|
| `/api/mastery-paths…`, `/api/dashboard/learning-library/mastery…` | `trilha`     | ninguém da conta guiada  |
| `/api/documents/actions/…` (edit, edit-react, stream, automark) | `escrita_ia` | gestor no modo gestor    |
| o resto                                                     | `None` (segue o upstream e o hook dos cadernos) |      |

O resto de `/api/documents` e `/api/notebooks` continua no hook dos cadernos (R7.3: o professor guarda, lê, edita e
apaga notas). O WebSocket `/ws/mastery-paths` só assina eventos de uma trilha que já exista; sem as rotas REST, não há
trilha nova. Fica como está.

**Companheiro do Caderno (a IA da página de notas).** É um turno do chat com `note_document_id`. Para fechar ao
professor (R7.1):
- **servidor:** `ferramentas/turno.py::conferir_turno(policy, payload)`, chamada em `apply_learning_policy` (uma linha,
  junto da cota): recusa o turno com `note_document_id` quando a política não tem `escrita_ia`, com a mensagem
  "A conversa com a IA no caderno é uma ferramenta do gestor. Suas notas continuam aqui.";
- **tela:** `co-writer/[docId]/page.tsx` passa o companheiro por um invólucro do fork
  (`companion={companheiroDoFork(Companion)}`) que não mostra nada quando a conta não tem `escrita_ia`.

## D4. Cota antes das ações de IA que não são turno

- Conversa da Leitura imersiva e companheiro do Caderno: já são turnos → `verificar_turno` (nada novo).
- Rotas `/api/documents/actions/*`: `ferramentas/cota.py::conferir_rota(metodo, caminho)` chamada em
  `require_learning_surface` logo depois da conferência de superfície (uma linha). Para conta guiada que não é admin,
  roda o mesmo `avaliar` da cota; `Bloqueio` vira 403 com a mesma mensagem do chat (R6.3); qualquer outro erro deixa
  seguir (R6.4).
- O gasto já é gravado na conta de quem chamou (premissa); o medidor do gestor passa a refletir as duas ferramentas sem
  mudança.
- **Guardar no caderno (decisão do Thiago, 29/12):** o "Salvar no Caderno" (menu da conversa) grava pergunta, resposta e
  um resumo que o servidor pede ao modelo (`/api/notebooks/actions/add-record*`, achado da tarefa 3, já visto na spec da
  cota em 10/12). Essas duas rotas também passam por `conferir_rota`, para professor e gestor; salvar continua aberto.
- **Correção (29/12):** "Salvar no Caderno" vai para os **Cadernos** (`/notebooks`), não para o Co-Writer. Na tela o
  Co-Writer aparece como "Co-Writer" no menu (overlay pt-BR), e só o título da página dele é "Caderno" (chave "Learning
  notebook" sem overlay). O D3 (companheiro fechado ao professor) não muda.
- **Na tarefa de teste:** conferir que o envio de material da leitura (PDF, EPUB, link) não chama o modelo. Se chamar,
  a mesma `conferir_rota` cobre a rota de envio.

## D5. Painel do professor

**Rota da tela:** `/painel-do-professor` (`web/app/(utility)/painel-do-professor/page.tsx`, fork), componente
`web/features/edutrilha/painel/PainelDoProfessor.tsx`.

**Rota de dados:** `GET /api/edutrilha/painel/professor` (em `painel/api.py`), lógica em `painel/professor.py`. Usa
`papel_da_tela()` e `alcance(papel)` (as turmas do docente; as da escola ou rede do gestor). Devolve só o que a tela usa:

```json
{
  "tem_turma": true,
  "anos": [
    {
      "ano": "9", "rotulo": "9º ano",
      "turmas": [{"turma_id": "…", "escola_id": "…", "nome": "9º A", "escola": "EM …"}],
      "especialistas": {"MT": true, "LP": true}
    }
  ],
  "pedagogico": true,
  "livros": 4
}
```

- `especialistas`: se o mapa tem parceiro para (componente, ano) **e** ele existe e está concedido à conta (a mesma
  conferência de `ligacao._parceiro_da_turma`). O id do parceiro não vai à tela; o servidor decide na conversa.
- `pedagogico`: `catalogo.normas_da_rede(papel) is not None`.
- `livros`: quantos livros publicados a conta pode ler (`livros/publicacao.py`); se falhar, `null` (o cartão aparece
  sem número).
- Nome de turma e de escola pode (R2.6); nenhum nome de pessoa, nenhum dado de aluno.
- Ordem: anos em ordem crescente; turmas pela ordem da Ficha.

**Tela** (cartões claros, azul suave, a mesma largura das outras páginas):

1. **Especialistas das suas turmas.** Um bloco por ano: título "9º ano", dois botões "Matemática" e "Língua Portuguesa".
   Com mais de uma turma no ano, um seletor de turma no bloco (padrão: a primeira) (R2.2). Clicar: o front grava a
   seleção (escola, turma, componente) com uma função nova do fork em `contexto/selecao.ts`,
   `escolherTurmaEComponente(...)` (as funções de hoje são de alternar, e desligariam uma seleção já feita), abre uma
   conversa nova e vai para `/chat`. O servidor escolhe o especialista como hoje (R2.3).
   - Ano sem especialista: botão desabilitado, "Ainda sem especialista para este ano" (R2.4).
   - Sem turma: o bloco inteiro desabilitado, "Para quem tem turma" (R2.5).
2. **Parceiro pedagógico.** Cartão com a linha "Faltas, conselho de classe, avaliação, inclusão, ECA e as regras da sua
   rede". Clicar chama `abrirNormas()` (o que o link de normas faz hoje) e vai para `/chat` (R3.2). Sem parceiro de
   normas na rede: desabilitado, "Ainda não disponível na sua rede" (R3.3).
3. **Livros.** "Os livros da equipe, para ler e estudar com a turma." → `/learning/books` (R4.1).
4. **Banco de questões.** "Questões por componente e descritor, com anos e níveis." → `/banco-de-questoes`;
   desabilitado sem turma (R4.2, R4.3). A regra usa `tem_turma` da rota (turmas de verdade), não a regra aproximada dos
   cartões de hoje (`docente || podeModoProfessor`).
5. **Nova conversa** (botão discreto no topo): o chat livre, como hoje.

Quem não é professor (admin sem "ver como", gestor no modo gestor) é levado ao seu início (`inicioDaConta`) (R1.4).

## D6. Painel = página inicial de todo perfil

`inicio.ts::inicioDaConta` passa a ser:

| Quem                                                      | Início                  |
|-----------------------------------------------------------|-------------------------|
| Admin na própria tela                                     | `/painel`               |
| Gestor (e admin "como gestor da rede") no modo gestor     | `/painel-do-gestor`     |
| Gestor no modo professor                                  | `/painel-do-professor`  |
| Docente, e admin "vendo como" um docente                  | `/painel-do-professor`  |
| Aluno                                                     | como hoje               |

- O modo vem do mesmo lugar que a tela já usa (`useModoDoGestor`); trocar de modo leva ao início do novo modo.
- "Nova conversa" e o menu lateral continuam abrindo o chat (o chat fica a um clique).
- O destino depois do login segue `destinoDoLogin` (linha do fork já registrada).

## D7. Painel do gestor: três entradas novas

`painel/itens.ts`: `AcaoDoGestor.chave` ganha `"livros" | "leitura" | "escrita"` e um campo `exemplos?: string[]`.
`PainelDoGestor.tsx` mostra os exemplos como uma lista curta embaixo da explicação.

| Entrada            | Explicação (uma linha)                                     | Leva a            |
|--------------------|------------------------------------------------------------|-------------------|
| Livros             | Os livros da equipe, prontos para ler.                     | `/learning/books` |
| Leitura imersiva   | Leia um PDF, EPUB ou link com a IA ao lado. Não envie documentos com dados de alunos. | `/learning/reading` |
| Escrita com IA     | Escreva e revise documentos com a IA, trecho por trecho.   | `/co-writer`      |

Exemplos: os cinco de cada uma, palavra por palavra como no R5.3 e R5.4. As duas ferramentas só aparecem se o servidor
disser que a conta as tem (`acoes.leitura`, `acoes.escrita` em `/api/edutrilha/painel/gestor`, calculados pela política
do modo gestor).

## D8. Nome "Escrita com IA" só para o gestor

O "Caderno" é a tela das notas do professor; trocar a tradução mudaria o nome para ele também. Então:
- a tradução `pt` não muda;
- a página do Caderno não muda (título "Caderno" para todos);
- painel do gestor e cartões usam "Escrita com IA".
- Reforço de sync aprovado em 29/12: sem chamada do fork em `co-writer/page.tsx` (tela que o upstream refaz com
  frequência).

## D9. Leitura imersiva: aviso e cartão

- Aviso "Não envie documentos com dados de alunos": no cartão do painel do gestor, por onde ele entra na leitura. Sem
  chamada do fork na página da leitura (reforço de sync aprovado em 29/12).
- `CaminhosDoProfessor.tsx` (fork): o cartão "Leitura imersiva" fica ativo (→ `/learning/reading`) quando a conta tem a
  superfície `reading`; senão continua "Disponível nos períodos de formação". Trilha continua desabilitada (R6.6).
- Para a tela saber o que a conta tem: `GET /api/edutrilha/ferramentas` → `{"leitura": bool, "escrita_ia": bool}`, lido
  da política atual (um lugar só; usado por D3, D7, D9).

## D10. Arquivos do upstream tocados

| Arquivo                                              | Chamada                                                       |
|------------------------------------------------------|---------------------------------------------------------------|
| `deeptutor/api/routers/auth.py` (`_learning_surface_for_path`) | `superficie_do_fork(caminho, metodo)` no começo        |
| `deeptutor/api/routers/auth.py` (`require_learning_surface`)   | `conferir_rota(metodo, caminho)` depois da superfície  |
| `deeptutor/multi_user/learning_access.py` (`apply_learning_policy`) | `conferir_turno(policy, payload)` junto da cota   |
| `web/app/(workspace)/co-writer/[docId]/page.tsx`     | `companheiroDoFork(Companion)`                                |

Cada linha entra na tabela de `como-estender-o-fork.md` e ganha teste de guarda (o teste falha se a chamada sumir num
sync). Os demais arquivos são do fork. Mais a entrada de rota em `modules/manifests/server.json` (padrão das outras rotas
do fork) e o `router_index.json` regerado por script.

**Inventário de rotas (reforço de sync aprovado em 29/12).** O guarda acima só percebe se a nossa chamada sumir; não
percebe uma rota **nova** do upstream. Como o resto de `/api/documents` fica aberto ao professor (notas) e a leitura fica
aberta ao gestor, uma rota nova de IA nasceria aberta (ao professor) ou fora da cota (ao gestor). Então
`ferramentas/inventario.py` guarda a lista de todas as rotas do Caderno (`co_writer`) e da leitura (`reading`,
`reading_extensions`), cada uma marcada `ia` ou `sem_ia`, e um teste compara com as rotas registradas no app: rota nova
ou sumida faz o teste falhar no sync, e a gente classifica antes de publicar. As rotas `ia` do Caderno são as que
`superficie_do_fork` fecha e `conferir_rota` mede; as `ia` da leitura que não são turno entram em `conferir_rota`.

## D11. Testes (sem IA)

- Política: docente e gestor no modo professor sem `reading`/`escrita_ia`/`mastery_path`; gestor no modo gestor com
  elas; sem arquivo de modo = gestor; admin sem política.
- Rotas (cliente de teste com conta falsa): Trilha 403 para docente e gestor; `documents/actions/edit` 403 para docente,
  passa para gestor; notas e cadernos continuam abertos ao docente; leitura 403 para docente, passa para gestor no modo
  gestor e 403 no modo professor.
- Turno com `note_document_id`: recusado ao docente, aceito ao gestor.
- Cota: `conferir_rota` barra com `Bloqueio` e deixa passar em erro de medição.
- Painel do professor: anos agrupados, turma repetida, ano sem especialista, sem turma, sem normas; nenhum campo de
  nome de pessoa na resposta.
- Front (vitest): `inicioDaConta` por perfil e modo; ações do gestor com exemplos; `escolherTurmaEComponente`.
- Guardas de sync das 4 chamadas e teste de inventário das rotas do Caderno e da leitura.

## Respostas (Thiago, 29/12/2026)

1. Companheiro do Caderno fechado ao professor (D3): sim.
2. Gestor só com a conversa ao lado do material, sem extensões nesta rodada (D2): sim.
3. Modo do gestor guardado no servidor, por conta (D1): sim.
