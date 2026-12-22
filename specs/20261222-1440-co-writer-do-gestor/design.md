# Design: co-writer do gestor (PME e relatórios)

Requisitos aprovados pelo Thiago em 22/12/2026 ("segue o co-writer"). Decisões tomadas aqui para as três perguntas em aberto estão na seção 7.

## 1. O que já existe e serve

| Peça | Onde | O que faz hoje |
|---|---|---|
| Editor | `web/features/co-writer/components/CoWriterWorkspace.tsx`, rota `/co-writer` | Markdown com prévia; seleciona trecho e pede reescrever, encurtar ou ampliar; exporta Word |
| API | `deeptutor/api/routers/co_writer.py` (módulo `deeptutor/modules/manifests/co-writer.json`, `auth: learning`) | Documentos (`/api/documents`), edição (`/documents/actions/edit`, `edit-react`, `edit-react/stream`) |
| Guarda por conta | `_learning_surface_for_path` em `deeptutor/api/routers/auth.py` | `/api/documents` vale como superfície `chat` para contas da home guiada (`superficie_dos_cadernos`). **O gestor já pode chamar a API**; só o menu esconde o co-writer |
| Armazenamento | `deeptutor/co_writer/storage.py` | Por conta (`get_path_service()` depois do login). Cada gestor vê só os seus |
| Parceiro da conta | `deeptutor/edutrilha/gestor/acesso.py` | `parceiro_do_turno(user_id)` devolve o parceiro concedido no login |
| Turno do parceiro | `PartnerRuntime.process_message(..., options=PartnerTurnOptions(persist=False, allow_commands=False))` | Turno avulso com alma, as três bases e as ferramentas do parceiro; é o que `rodar_perguntas.py` usa nos testes |

## 2. Visão geral

```
Gestor seleciona trecho ──► CoWriterWorkspace ──► POST /api/documents/actions/edit-react/stream
                                                        │
                                   conta tem parceiro? ─┤
                                   sim                  │ não
                                   ▼                    ▼
                       turno avulso do parceiro    caminho atual (rag/web)
                       (alma + 3 bases, sem web)
                                   │
                                   ▼
                       texto novo, marcado como proposta
```

Princípio: **o co-writer não ganha um segundo cérebro.** Quem edita é o próprio parceiro, pelo mesmo turno do chat. Tudo o que melhorarmos na alma e nas bases vale nos dois lugares.

## 3. Componentes

### 3.1 Menu (Requisito 1)

- `web/components/sidebar/nav-entries.ts`: o item `/co-writer` ganha `surfaces: ['escrita']`.
- `GESTOR_REDE` em `POLITICA_POR_PERFIL` (`politica_docente.py`) passa a ter `allowed_surfaces: ["chat", "escrita"]`. O professor e o gestor escolar continuam só com `chat`.
- `POLITICA_POR_PERFIL` hoje aponta os três perfis para o mesmo dicionário: o do gestor da rede passa a ser uma cópia com a superfície a mais.
- `escrita` não está em `LEARNING_SURFACES` (`multi_user/grants.py`), mas a política do fork não passa por essa validação: `learning_policy_for_user` devolve `politica_da_conta` antes. Teste garante que continua assim; se o upstream passar a validar, a alternativa é mostrar o item pelo perfil (`perfil` já vem em `web/lib/auth.ts`).
- `escrita` só abre o menu. A API continua sob a regra atual (`/api/documents` → `chat`), para não quebrar as notas do professor. Esse ponto entra como teste: o professor continua sem o item no menu.

### 3.2 Edição pelo parceiro (Requisito 2)

Novo módulo `deeptutor/edutrilha/gestor/escrita.py`:

- `parceiro_da_escrita(user_id) -> str | None`: `parceiro_do_turno` só para conta `GESTOR_REDE`.
- `async editar_com_parceiro(partner_id, trecho, pedido, modo, titulo_doc, secao) -> str`: monta a mensagem e roda um turno avulso (`persist=False`, `allow_commands=False`, `session_key` próprio `escrita:<doc_id>`). A mensagem diz:
  - você está editando um documento do gestor no co-writer (título e seção);
  - o trecho e o pedido;
  - devolva **só o texto novo em markdown**, sem saudação nem fonte no corpo; as fontes vão numa linha final `Fontes:`;
  - texto proposto é proposta para a comissão decidir.
- Em `co_writer.py`, nos três pontos de edição (`edit`, `edit-react`, `edit-react/stream`): se `parceiro_da_escrita` devolve um parceiro, chama `editar_com_parceiro` e **ignora `tools` e `kb_name`**. A busca na internet nunca é chamada para essa conta (Requisito 2.2). No stream, os eventos do turno do parceiro passam pelo mesmo `on_event` para a tela mostrar "consultando a base".
- Conta de gestor sem parceiro (rede fora das quatro): a resposta diz isso e não edita (Requisito 2.3). A tarefa T1e da spec dos parceiros decide a mensagem final.
- Na tela, para o gestor: some o seletor de base e de internet; aparece "Parceiro do Gestor · <rede>" como fonte fixa. A tela sabe disso por um campo novo em `GET /api/documents/escrita/contexto` → `{parceiro: {id, nome} | null, modelos: [...]}`.

### 3.3 Modelos (Requisitos 3 e 4)

Os números do modelo **não saem do modelo de linguagem**: saem do mesmo gerador da base, para bater com o Observatório.

- Gerador novo `specs/20261219-1100-base-de-achados/scripts/modelos_gestor.py` (mesmo padrão do `base_ampla.py`, mesmas funções do backend do Observatório). Para cada rede com parceiro grava:
  - `conhecimento/gestor/<rede>/modelos/novo-pme.md`
  - `conhecimento/gestor/<rede>/modelos/relatorio-da-rede.md`
- **Novo PME:** as nove etapas do roteiro como títulos; no balanço, o placar meta a meta lido do arquivo `…-metas-pme.md` (ou `AL-seduc-metas-pee.md`); uma ficha de meta por meta do PNE que cabe ao município, com valor-base, ano e fonte vindos da ficha da rede; resultado a conferir entra com o aviso e o campo valor-base fica "a conferir"; prazos do art. 34 e do plano de ações no topo. Campos que dependem da comissão (alvo local, responsável, estratégias) ficam com `[a preencher]`.
- **Relatório da rede:** as seções da ficha (quem é, resultado, dinheiro, oferta, oportunidades, com quem aprender), cada uma com a tela do Observatório.
- Publicação: `rodar_perguntas.py atualizar` copia `modelos/` para `data/partners/<id>/workspace/modelos/`, **fora** de `knowledge_bases/`, para não entrar na busca (o conteúdo já está nas fichas).
- `POST /api/documents/escrita/modelo` `{modelo: "novo-pme" | "relatorio-da-rede"}` lê o arquivo do parceiro da conta e cria o documento pelo `storage` atual (`CreateDocumentRequest`), com título "Novo PME de <município> (rascunho)" ou "Relatório da rede de <município>, <data>".

### 3.4 Pedidos prontos (Requisito 5)

Botões no menu da seleção, só para conta com parceiro. Cada botão manda um pedido fixo pelo caminho 3.2:

| Botão | Pedido enviado |
|---|---|
| Completar a ficha da meta | completar texto, indicador oficial, fonte, valor-base com ano, alvo do PNE, distância, prazo, responsável e periodicidade; marcar o que falta como `[a preencher]` |
| Revisar a redação | apontar as armadilhas do repertório de 2015 que o trecho repete e propor redação com entrega verificável, sem "garantir" ou "promover" soltos |
| Calcular custo e receita | para meta que expande a rede: vagas, custo e o que o Fundeb, o VAAR e o ICMS educacional trazem, como faixa e estimativa |

Os textos ficam em `deeptutor/co_writer/prompts/pt/edit_agent.yaml` (chaves novas), para não espalhar texto pelo front.

### 3.5 Exportar e privacidade (Requisito 6)

- Word: sem mudança.
- Ao parceiro vão só o trecho selecionado, o título do documento e o título da seção, nunca o documento inteiro. A tela mostra uma linha fixa: "Não escreva nome de aluno ou professor no trecho enviado ao parceiro."

## 4. Arquivos tocados

| Arquivo | Mudança |
|---|---|
| `deeptutor/edutrilha/politica_docente.py` | `GESTOR_REDE` com superfície `escrita` |
| `deeptutor/edutrilha/gestor/escrita.py` | novo: parceiro da escrita, turno avulso, modelos |
| `deeptutor/api/routers/co_writer.py` | desvio para o parceiro nos três pontos de edição; rotas `escrita/contexto` e `escrita/modelo` |
| `deeptutor/co_writer/prompts/pt/edit_agent.yaml` | pedidos prontos |
| `web/components/sidebar/nav-entries.ts` | `surfaces: ['escrita']` no co-writer |
| `web/features/co-writer/components/CoWriterWorkspace.tsx` | fonte fixa do parceiro, botões, criar a partir de modelo, aviso de privacidade |
| `web/lib/co-writer-api.ts` | chamadas novas |
| `specs/.../scripts/modelos_gestor.py` + teste | gerador dos modelos |
| `specs/20261220-1500-parceiros-gestor/rodar_perguntas.py` | copiar `modelos/` |

Os arquivos do upstream (`co_writer.py`, `CoWriterWorkspace.tsx`, `nav-entries.ts`) recebem mudanças pequenas, marcadas `fork (EduTrilha)`, com a lógica no módulo do fork, como em `auth.py` hoje.

## 5. Testes

- `tests/edutrilha/test_escrita.py`: gestor com parceiro → edição vai ao parceiro (runtime falso), `tools=["web"]` ignorado; professor → caminho atual; gestor sem parceiro → mensagem e nada editado; só o trecho vai na mensagem.
- Política: `GESTOR_REDE` tem `escrita`; `DOCENTE` e `GESTOR_ESCOLAR` não.
- `test_modelos_gestor.py`: Murici tem o placar 2/5/3/7, o Ideb 9,2 aparece com o aviso e o valor-base "a conferir"; Maceió tem creche 20,0% (2025); prazos presentes.
- Front: `tsc -b` e eslint; teste do item de menu por superfície.
- Ponta a ponta local: conta de gestor de Murici cria "Novo PME", seleciona a meta de pré-escola, pede "Completar a ficha da meta" e recebe texto com valor-base 85,1% (2025), sem internet.

## 6. Riscos

- **Turno do parceiro é mais lento e mais caro** que a edição atual (busca nas três bases). Aceito: é o que garante as mesmas regras do chat. Medir o tempo no teste ponta a ponta.
- **Mudanças em arquivo do upstream** dificultam o próximo sync. Mitigação: desvio de poucas linhas, lógica no fork.
- **Parceiro devolve texto com saudação ou fontes no corpo.** Mitigação: instrução na mensagem e corte da linha `Fontes:` para fora do texto inserido (fica na nota da edição).

## 7. Decisões sobre as perguntas em aberto

1. **Chat que escreve no documento:** fora desta entrega. Fica como fase 2; o caminho natural é uma ferramenta do parceiro que grava num documento do co-writer da conta.
2. **Metas no modelo:** todas as metas do PNE que cabem ao município; a comissão apaga as que não quiser. Apagar é mais fácil que lembrar.
3. **Quem vê:** só a conta dona, como hoje. Compartilhar com técnicos e conselho fica para depois.
