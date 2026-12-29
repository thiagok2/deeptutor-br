# Como estender o fork

O EduTrilha Tutor vai ganhar funções que o upstream não tem. Falta no upstream
não é motivo para deixar de fazer: a regra é fazer de um jeito que continue
permitindo atualizar.

## Onde colocar uma função nova

Use o primeiro nível que resolver:

| Nível | Quando | Custo no próximo sync |
|---|---|---|
| 1. Configuração | especialistas, bases, *skills*, permissões | nenhum |
| 2. Ponto de extensão do upstream | ferramentas, capacidades, plugins | baixo |
| 3. Módulo do fork | regra de negócio nossa: `deeptutor/edutrilha/` e `web/features/edutrilha/` | baixo |
| 4. Mudança em arquivo do upstream | só para chamar o módulo do fork | a cada sync |

## Regras

1. **A lógica mora no módulo do fork.** No arquivo do upstream entra só a chamada.
2. **Todo arquivo do upstream alterado entra na lista abaixo**, com o motivo.
3. **Cada alteração tem um teste** que falha se um sync a apagar.
4. **Função nova nasce com spec** (`requirements.md`, `design.md`, `tasks.md`).
5. **Arquivos gerados** (`router_index.json`, `web/contracts/`) são refeitos com os scripts, não mesclados à mão.
6. **Texto de tela** vai para `web/overlays/pt-BR.json`.
7. Antes de construir, conferir se o upstream já não fez.
8. **Página fora do AppShell tem a própria área de rolagem** (`h-dvh overflow-y-auto` na página, ou `h-full
   overflow-y-auto` dentro de um layout). O `globals.css` do upstream põe `overflow: hidden` no `html` e no `body`:
   sem essa área, o que passa da altura da tela fica inacessível. Foi o defeito da prática do aluno em 27/12
   ([quiz em primeiro lugar](../20261227-1638-quiz-em-primeiro-lugar/design.md), D1).

## Arquivos do upstream alterados

| Arquivo | Motivo | Spec |
|---|---|---|
| `deeptutor/api/routers/auth.py` | `/login` chama `sign_in`; rota de desativar conta; nome no status; sem troca de senha para conta vinculada | [login](../20261208-2340-login/design.md) |
| `deeptutor/services/auth.py` | confere a conta a cada sessão (`current_role`); conta vinculada ou desativada não entra por senha local | [login](../20261208-2340-login/design.md) |
| `deeptutor/multi_user/identity.py` | preservar `edutrilha_id` e informar `linked` | [login](../20261208-2340-login/design.md) |
| `deeptutor/services/config/runtime_settings.py` | opção `edutrilha_url` (`EDUTRILHA_URL`) | [login](../20261208-2340-login/design.md) |
| `tests/api/test_session_handoff.py, tests/api/test_partners_router.py` | tokens de teste para usuários fora do cadastro | [login](../20261208-2340-login/design.md) |
| `web/app/(auth)/login/page.tsx` | "CPF ou e-mail", erro traduzido, sem link de cadastro | [login](../20261208-2340-login/design.md) |
| `web/app/(admin)/admin/users/page.tsx` | nome, desativar e reativar, papel travado para conta vinculada | [login](../20261208-2340-login/design.md) |
| `web/app/(utility)/profile/page.tsx, web/components/auth/ProfileLink.tsx` | mostrar o nome | [login](../20261208-2340-login/design.md) |
| `web/lib/auth.ts, admin-api.ts, profile-api.ts` | campos novos nos tipos | [login](../20261208-2340-login/design.md) |
| `web/lib/admin-users.ts` | buscar conta vinculada pelo nome | [login](../20261208-2340-login/design.md) |
| `web/app/layout.tsx` | título, descrição, ícones, `lang="pt-BR"` e import do `theme.css` | [identidade visual](../20261208-2250-identidade-visual-edutrilha-tutor/design.md) |
| `web/i18n/I18nProvider.tsx`, `web/components/settings/SettingsOverview.tsx` | idioma fixo em português; seletor desabilitado | [identidade visual](../20261208-2250-identidade-visual-edutrilha-tutor/design.md) |
| `web/app/(auth)/login/page.tsx`, `register/page.tsx`, `layout.tsx` | marca, fundo do EduTrilha e livro depois do login | [identidade visual](../20261208-2250-identidade-visual-edutrilha-tutor/design.md) |
| `web/components/layout/AppShell.tsx` | fundo da marca, rodapé do EduTrilha, nome nos `alt`, e esconde o cartão de patrocínio do upstream | [identidade visual](../20261208-2250-identidade-visual-edutrilha-tutor/design.md) |
| `web/lib/theme.ts`, `web/components/ThemeScript.tsx`, `AppearanceSettingsSection.tsx` (e `tests/theme-follow-system.spec.tsx`) | tema claro fixo (`FORCED_THEME`); o seletor mostra só ele | [identidade visual](../20261208-2250-identidade-visual-edutrilha-tutor/design.md) |
| `web/components/chat/home/SessionLoadingView.tsx` | o livro no lugar do círculo girando | [identidade visual](../20261208-2250-identidade-visual-edutrilha-tutor/design.md) |
| `AppShell.tsx`, `ClassicSidebarShell.tsx`, `ChatWorkspace.tsx`, `SidebarShell.tsx`, `TracePresentation.tsx` (e `tests/chat-streaming-status.spec.tsx`, que confere o nome padrão) | só o nome ("EduTrilha Tutor") | [identidade visual](../20261208-2250-identidade-visual-edutrilha-tutor/design.md) |
| `web/features/settings/sections/AboutSettingsSection.tsx` | esconde GitHub, documentação e parceiro do upstream (`SHOW_UPSTREAM_LINKS`) | [identidade visual](../20261208-2250-identidade-visual-edutrilha-tutor/design.md) |
| `web/components/settings/ThemePreviewCard.tsx` | cores da prévia dos temas | [identidade visual](../20261208-2250-identidade-visual-edutrilha-tutor/design.md) |
| `web/features/chat/ChatStateAdapter.tsx` (e `tests/edutrilha-conexao.spec.ts`) | quando a conexão cai, explica a causa (`connectionLossHint`) | identidade visual (09/12/2026) |
| `deeptutor/multi_user/learning_access.py` (`apply_learning_policy`, cota) | chama `edutrilha/cota/verificacao.verificar_turno(policy, payload)` com import protegido; só barra por limite (`Bloqueio`), qualquer outro erro deixa passar; cota nasce desligada (`cota.json` com `ativa: true` liga) | cota de uso (10/12/2026) · teste `test_apply_learning_policy_chama_a_cota_e_sobrevive_a_import_quebrado` |
| `deeptutor/modules/manifests/server.json` | uma entrada de rota: `/api/edutrilha/cota` → `deeptutor.edutrilha.cota.api:router` (auth `authenticated`); regerar `router_index.json` | cota de uso · `test_edutrilha_cota_api` |
| `web/components/chat/home/ChatComposer.tsx` (cota) | uma linha: `<MedidorDeCota terminou={isStreaming} />` ao lado do medidor de contexto; some para admin, cota desligada ou erro de rede | cota de uso · `web/tests/edutrilha-cota.spec.tsx` |
| `web/components/sidebar/SidebarShell.tsx` (equipe) | ícone "Uso da equipe" (`/equipe`) dentro do `<SoAdmin>`, junto de Configurações; a página é `web/app/(utility)/equipe/page.tsx` (fork) | cota de uso · `web/tests/edutrilha-equipe.spec.tsx` |
| `deeptutor/modules/manifests/server.json` (`requirements`) | dependência nova `psycopg[binary]` para a Ficha ler o Postgres do EduTrilha; `requirements/modules/server.txt` regerado por `scripts/sync_module_requirements.py` | ficha do professor · `tests/multi_user/test_edutrilha_ficha.py` |
| `deeptutor/api/routers/auth.py` (`_learning_surface_for_path`, cadernos) | `/api/notebooks` vai para `superficie_dos_cadernos()`: o professor guarda notas e cadernos (teste `test_professor_guarda_notas_e_cadernos`) | pedido do usuário (10/12/2026) |
| `deeptutor/api/routers/auth.py` (`ws_require_auth`) | registra no log o WebSocket recusado | identidade visual (09/12/2026) |
| `deeptutor/multi_user/learning_access.py` (`learning_policy_for_user`) | para conta vinculada que não é administradora, devolve a política do fork (`edutrilha/politica_docente.py`) | [home guiada](../20261209-1500-home-guiada/design.md) |
| `deeptutor/api/routers/auth.py` (`_learning_surface_for_path`, status) | `/api/auth/status` devolve o `perfil` (a voz do professor é escondida só no front) | [home guiada](../20261209-1500-home-guiada/design.md) |
| `deeptutor/multi_user/identity.py` | preserva `edutrilha_role` ao regravar a conta | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/context/PageCustomizationContext.tsx` | entrega a personalização pela lista do professor (`telaDoProfessor`) | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/components/customization/PageCustomizeButton.tsx` | professor não personaliza a página | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/components/chat/home/ChatComposer.tsx` | esconde o seletor de modelo; o "+" vira "Anexar arquivo" (`RecursosOuAnexar`) | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/components/chat/home/StarterSuggestions.tsx` | ideias fixas, sem chamar o modelo, e só depois de saber quem é a pessoa | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/components/chat/home/ModelSelector.tsx` | professor não vê seletor de modelo (envoltório sobre o componente original) | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/components/chat/home/ContextBudgetChip.tsx` | professor vê só a % e uma frase simples (sem tokens, segmentos nem modelo) | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/features/chat/messages/ChatMessageList.tsx` | importa `UsageFooter` de `features/edutrilha/UsageFooterGuiado` (some para professor: tokens/cache) | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/components/voice/SpeechButton.tsx` | `PlayAudioButton` é envoltório que some para o professor (voz gasta; volta depois para quem precisar de acessibilidade) | [home guiada](../20261209-1500-home-guiada/design.md) |
| `deeptutor/api/routers/auth.py` (`_learning_surface_for_path`) | leitura da lista de bases do chat vai para `superficie_das_bases()`: sem ela o professor não envia a primeira mensagem ("Falha ao carregar bases de conhecimento") | [home guiada](../20261209-1500-home-guiada/design.md) |
| `deeptutor/multi_user/learning_access.py` (`apply_learning_policy`, contexto) | chamada protegida a `edutrilha/contexto/ligacao.aplicar`: guarda só a seleção (ids) de turma/estação e descarta qualquer bloco vindo do cliente; só para o perfil Docente; falha aberta | [contexto da conversa](../20261211-1000-contexto-da-conversa/design.md) · `test_apply_learning_policy_chama_o_contexto_e_sobrevive_a_import_quebrado` |
| `deeptutor/services/session/turns/request_preparer.py` | uma linha: `raw_config.pop("edutrilha_contexto")` antes da validação do esquema da capacidade | [contexto da conversa](../20261211-1000-contexto-da-conversa/design.md) · `test_guardas_de_sync_no_upstream` |
| `deeptutor/services/session/turns/request_preparer.py` | uma linha: `raw_config.pop("edutrilha_modo")` (pedido do modo professor/normas, lido por `edutrilha/papel.py`) antes da validação; sem ela o turno falha com "Extra inputs are not permitted" | [gestor como professor](../20261226-1810-gestor-como-professor/design.md) · `test_guardas_de_sync_no_upstream` |
| `deeptutor/multi_user/learning_access.py` (`learning_policy_for_user`, administrador) | o administrador segue a política da tela: `ver_como.politica_vista` (pessoa vista, ou gestor da rede escolhida; senão `None`, tudo como antes) | [gestor como professor](../20261226-1810-gestor-como-professor/design.md) · `test_politica_da_tela_do_administrador` |
| `deeptutor/services/session/turns/executor.py` | `juntar_contexto` (em `asyncio.to_thread`) junta o bloco do contexto a `learner_profile_prompt` (bloco de runtime do upstream) | [contexto da conversa](../20261211-1000-contexto-da-conversa/design.md) · `test_guardas_de_sync_no_upstream` |
| `deeptutor/modules/manifests/server.json` (contexto) | uma entrada de rota: `/api/edutrilha/contexto` → `deeptutor.edutrilha.contexto.api:router`; regerar `router_index.json` | [contexto da conversa](../20261211-1000-contexto-da-conversa/design.md) · `test_rotas_estacao_e_alunos` |
| `web/features/chat/components/ChatWorkspace.tsx` (contexto) | `ContextoDaConversa` na Home, `SeloDeContexto` antes do compositor, `AtalhosDoContexto` no lugar dos atalhos genéricos quando há turma, e `config.edutrilha_contexto` (só ids) no envio | [contexto da conversa](../20261211-1000-contexto-da-conversa/design.md) · `web/tests/edutrilha-contexto.spec.tsx` |
| `web/app/(utility)/turma/[id]/page.tsx` | arquivo novo (rota da página da turma, só chama `TurmaPage` do fork); `GET /api/edutrilha/contexto/turma/{id}` no módulo do fork | [contexto da conversa](../20261211-1000-contexto-da-conversa/design.md) §10 · `web/tests/edutrilha-turma.spec.tsx`, `tests/multi_user/test_edutrilha_contexto_turma.py` |
| `web/components/common/MarkdownRenderer.tsx` | uma linha: `content = useNomesDosAlunos(content)` troca `ALUNO_…` pelo nome só na exibição; o hook e a rota `/api/edutrilha/contexto/nomes` são do fork | [contexto da conversa](../20261211-1000-contexto-da-conversa/design.md) §10 · `web/tests/edutrilha-nomes.spec.tsx` |
| `web/app/globals.css` | um bloco no fim, "ritmo do texto das respostas no chat": entrelinha, espaço vertical e títulos na família do corpo, só dentro de `[data-chat-scroll-root]` | `web/tests/edutrilha-nomes.spec.tsx` |
| `web/app/globals.css` | um bloco "fórmula em destaque": `.katex-display` em quadro azul claro e `.katex` em linha com fundo leve (pedido de 28/12) | — (só CSS) |
| `web/components/sidebar/SidebarShell.tsx`, `CommandPalette.tsx` | link de Configurações só para quem vê tudo (`SoAdmin`, `useVeTudo`) | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/app/(settings)/layout.tsx` | `ProtegeRotaDeAdmin`: quem não vê tudo vai para a Home ao abrir /settings pelo endereço | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/features/chat/messages/ChatMessageList.tsx` | seletor de velocidade da voz dentro de `<SoCompleto>` | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/components/chat/home/ViewerLauncher.tsx` | só as ferramentas da lista (`ferramentas`) | [home guiada](../20261209-1500-home-guiada/design.md) |
| `SideChatResponderMenu`, `ResponderList`, `SessionViewerPanel`, `QuizFollowupTabBody` | nome "Dito" literal vira `t("Dito")`; overlay pt-BR traduz para "Edu" | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/components/auth/ProfileLink.tsx`, `web/components/layout/AppShell.tsx` | item "Ver como professor" e a faixa da prévia (só Administrador) | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/lib/auth.ts` | campo `perfil` no status | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/tests/starter-suggestions.spec.tsx`, `web/tests/chat/ChatWorkspace.smoke.spec.tsx` | simulam a tela completa (a home guiada tem `edutrilha-home-guiada.spec.tsx`) | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/components/chat/home/ComposerTray.tsx`, `web/lib/page-customization.ts` | esconde o menu Modo para o professor (campo `mode` em `controls`) | [home guiada](../20261209-1500-home-guiada/design.md) |
| `web/components/layout/AppShell.tsx` | `<CabecalhoIdentidade />` (nome · perfil · escola) logo após a faixa da prévia | identidade e boas-vindas · `web/tests/edutrilha-ficha-telas.spec.tsx` |
| `web/features/chat/components/ChatWorkspace.tsx` | `<SaudacaoDoProfessor />` sob o título da Home (envolve o título num `div`) | identidade e boas-vindas · `web/tests/edutrilha-ficha-telas.spec.tsx` |
| `web/components/branding/Footer.tsx` | link "EduTrilha ↗" (`NEXT_PUBLIC_EDUTRILHA_URL`, padrão https://edutrilha.com.br/) | identidade e boas-vindas |
| `web/components/sidebar/SidebarShell.tsx` | ícone "Professores" (`/professores`) dentro do `<SoAdmin>` | identidade e boas-vindas |
| `web/app/(admin)/admin/users/page.tsx` | link "Professores (EduTrilha)" ao lado de "Add user" | identidade e boas-vindas |
| `deeptutor/modules/manifests/server.json` | rotas `/api/edutrilha/{ficha,usuarios}` (gestor de rede só vê a própria rede) | ficha do professor · `tests/multi_user/test_edutrilha_ficha_api.py` |
| `web/components/partners/PartnerAvatar.tsx` | iniciais do nome curto (`iniciais(nomeCurto(name))`), fonte menor com duas letras; cor pelo nome (`indiceDeCor`) quando o parceiro não tem cor | [parceiros legíveis](../20261226-1738-parceiros-mais-legiveis/design.md) · `web/tests/edutrilha-parceiros-nome.spec.tsx` |
| `web/components/sidebar/PartnerRoster.tsx` | nome curto na faixa e `title` com o nome completo | [parceiros legíveis](../20261226-1738-parceiros-mais-legiveis/design.md) · `web/tests/edutrilha-parceiros-nome.spec.tsx` |
| `web/components/chat/home/AnswerModeMenu.tsx` | `AnswerList` e `PartnerLinkList`: parceiros em blocos Professor/Gestor da rede (`ParceirosAgrupados`), nome curto (também no botão), busca por nome e descrição | [parceiros legíveis](../20261226-1738-parceiros-mais-legiveis/design.md) |
| `web/components/chat/home/ResponderList.tsx` | rótulo com o nome curto | [parceiros legíveis](../20261226-1738-parceiros-mais-legiveis/design.md) |
| `web/app/(workspace)/partners/page.tsx` | `ListaDeParceiros` (dois blocos), `StatusDoParceiro` e `BotaoLigar` no card | [parceiros legíveis](../20261226-1738-parceiros-mais-legiveis/design.md) · `web/tests/edutrilha-parceiros-lista.spec.tsx` |
| `web/app/(workspace)/partners/[partnerId]/page.tsx` | status "Ativo"/"Disponível" (`StatusDoParceiro`) | [parceiros legíveis](../20261226-1738-parceiros-mais-legiveis/design.md) |
| `deeptutor/api/routers/partners.py` (`_ensure_running_partner`) | `marcar_uso(partner_id)` com import protegido | [parceiros legíveis](../20261226-1738-parceiros-mais-legiveis/design.md) · `tests/multi_user/test_edutrilha_parceiro_ocioso.py` |
| `deeptutor/api/main.py` (lifespan) | tarefa `vigiar` (descarrega parceiro parado, `EDUTRILHA_PARCEIRO_OCIOSO_MIN`), cancelada no `cleanup` | [parceiros legíveis](../20261226-1738-parceiros-mais-legiveis/design.md) · `tests/multi_user/test_edutrilha_parceiro_ocioso.py` |
| `web/components/sidebar/SidebarShell.tsx` (parceiros) | atalho "Parceiros" (`/partners`) dentro do `<SoAdmin>`, no rodapé e na barra recolhida | [parceiros legíveis](../20261226-1738-parceiros-mais-legiveis/tasks.md) |
| `deeptutor/capabilities/subagent/capability.py` (`suppressed_tools_for`) | com parceiro ligado, `ask_user` também sai das ferramentas do chat: a pergunta vai direto ao parceiro, sem o chat perguntar antes | [gestor como professor](../20261226-1810-gestor-como-professor/tasks.md) · `tests/capabilities/test_subagent_capability.py` |
| `deeptutor/modules/manifests/server.json` (painel) | uma entrada de rota: `/api/edutrilha/painel` → `deeptutor.edutrilha.painel.api:router`; regerar `router_index.json` | [painel do administrador](../20261226-2200-painel-do-administrador/design.md) · `test_rota_registrada_no_manifesto` |
| `web/app/(auth)/login/page.tsx` | o destino padrão depois do login vem de `destinoDoLogin(resolvedNext(), status)` (admin → `/painel`), nos dois pontos (já logado e após login) | [painel do administrador](../20261226-2200-painel-do-administrador/design.md) · `web/tests/edutrilha-painel-do-admin.spec.tsx` |
| `web/components/sidebar/CategoryNavigation.tsx` (`CategoryTabs`) | `useInicio()`: a aba "Início" leva o administrador ao Painel; para os outros nada muda | [painel do administrador](../20261226-2200-painel-do-administrador/design.md) · `web/tests/edutrilha-painel-do-admin.spec.tsx` |
| `deeptutor/services/subagent/types.py` e `partner.py` | `ConsultResult.fontes`: os nomes dos arquivos dos eventos SOURCES do parceiro (`_nomes_das_fontes`) | [fonte em todas as respostas](../20261226-2359-fonte-em-todas-as-respostas/design.md) · `test_partner_fonte_line_is_checked_and_shown_once` |
| `deeptutor/capabilities/subagent/tools.py` | texto ao vivo do parceiro para antes da linha "Fonte:" (`ate_a_fonte`); no fim, `_fechar_com_a_fonte` confere a linha e mostra o resto | [fonte em todas as respostas](../20261226-2359-fonte-em-todas-as-respostas/design.md) · `test_partner_fonte_line_is_checked_and_shown_once` |
| `deeptutor/modules/manifests/server.json` (fontes) | uma entrada de rota: `/api/edutrilha/fontes` → `deeptutor.edutrilha.fontes.api:router`; regerar `router_index.json` | [fonte em todas as respostas](../20261226-2359-fonte-em-todas-as-respostas/design.md) · `test_rota_das_fontes_no_manifesto` |
| `deeptutor/modules/manifests/server.json` (prática) | duas entradas de rota: `/api/edutrilha/pratica` → `deeptutor.edutrilha.pratica.api_professor:router` (auth `authenticated`) e `/api/edutrilha/aluno` → `deeptutor.edutrilha.pratica.api_aluno:router` (auth `public`, sessão própria `et_aluno`); regerar `router_index.json` | [prática do aluno](../20261227-0037-pratica-do-aluno/design.md) · `tests/multi_user/test_edutrilha_pratica.py` |
| `web/lib/proxy-policy.ts` (`isAuthExempt`) | `/aluno` e `/aluno/*` sem login do DeepTutor (o aluno entra por código da turma) | [prática do aluno](../20261227-0037-pratica-do-aluno/design.md) · `web/tests/edutrilha-pratica.spec.tsx` |
| `deeptutor/agents/_shared/tool_composition.py` | `banco_questoes` em `_ALWAYS_ON_TOOLS`: só estar em `CONFIGURABLE_BUILTIN_TOOL_NAMES` não monta a ferramenta, e o modelo dos parceiros nunca a via; o `builtin_whitelist` do parceiro tira de quem não a tem | [especialistas por ano](../20261227-1700-especialistas-por-ano/tasks.md), tarefa 27 · `test_ferramenta_monta_no_turno_do_parceiro_que_a_tem` |
| `web/app/(workspace)/learning/books/components/BookLibrary.tsx` | a grade de cartões vira `<Estante livros={filtered} … />` (estante em prateleira); imports e estado antigos ficam, para o diff ser só a chamada | [capa por IA](../20261228-1625-capa-por-ia/design.md), D6 · `web/tests/edutrilha-livros-capa.spec.tsx` (guarda de sync) |
| `web/app/(workspace)/learning/books/components/PageReader.tsx` | o `<article>` ganha a classe `et-folha-livro` (folha branca, `theme.css`) e largura `calc(78ch+8rem)`; prop `livroDaAbertura` e `<CapaNaAbertura book={livroDaAbertura} />` no alto da página de abertura (`overview`) | [capa por IA](../20261228-1625-capa-por-ia/design.md), D6 · `web/tests/edutrilha-livros-capa.spec.tsx` (guarda de sync) |
| `web/app/(workspace)/learning/books/BooksRoute.tsx` | passa `livroDaAbertura={detail?.book}` ao `PageReader` | [capa por IA](../20261228-1625-capa-por-ia/design.md), D6 · `web/tests/edutrilha-livros-capa.spec.tsx` (guarda de sync) |
| `deeptutor/multi_user/book_permission.py` | `permission_for_user` chama `permissao_do_perfil` (fork) antes do cadastro: perfil do EduTrilha lê só os publicados e não cria | [livros publicados](../20261228-0008-livros-publicados/design.md), D2 · `tests/multi_user/test_edutrilha_livros_publicacao.py` (guarda de sync) |
| `deeptutor/multi_user/book_access.py` | `_previa_do_admin` (chama `permissao_da_previa` do fork) em `can_create_book`, `resolve_book` e `accessible_books`: o admin no "ver como" lê os livros como o perfil visto (só os publicados, sem criar nem editar) | [livros publicados](../20261228-0008-livros-publicados/design.md), D2 · `tests/multi_user/test_edutrilha_livros_publicacao.py` (guarda de sync) |
| `deeptutor/book/context.py` | `build_book_context`: livro que não está no acervo da conta é buscado por `acervo_compartilhado` (fork, mesma regra do leitor), para o tutor ver a página do livro publicado | [livros publicados](../20261228-0008-livros-publicados/design.md), D5 · `tests/multi_user/test_edutrilha_livros_publicacao.py` (guarda de sync) |
| `web/components/sidebar/CategoryNavigation.tsx` | a linha do fork que escondia "Aprendizagem" da home guiada passa a chamar `aprendizagemEscondida` (aparece com a superfície `books`) | [livros publicados](../20261228-0008-livros-publicados/design.md), D4 · `web/tests/edutrilha-livros-publicacao.spec.tsx` (guarda de sync) |
| `web/components/learning/LearningDashboard.tsx` | `<CaminhosDoProfessor />` no topo; `LearningCreateMenu` e `LearningWays` dentro de `<SoAdmin>` | [livros publicados](../20261228-0008-livros-publicados/design.md), D4 · `web/tests/edutrilha-livros-publicacao.spec.tsx` (guarda de sync) |
| `web/components/sidebar/LearningNavigation.tsx` | "Nova atividade de aprendizagem" dentro de `<SoAdmin>` | [livros publicados](../20261228-0008-livros-publicados/design.md), D4 · `web/tests/edutrilha-livros-publicacao.spec.tsx` (guarda de sync) |
| `web/app/(workspace)/learning/new/page.tsx` | a página de nova atividade dentro de `<ProtegeRotaDeAdmin>` | [livros publicados](../20261228-0008-livros-publicados/design.md), D4 · `web/tests/edutrilha-livros-publicacao.spec.tsx` (guarda de sync) |
| `web/app/(workspace)/learning/books/components/BookLibrary.tsx` (estante vazia) | sem poder criar, o texto vira `SEM_LIVROS_PUBLICADOS` ("Os livros da equipe aparecem aqui quando forem publicados.") | [livros publicados](../20261228-0008-livros-publicados/design.md), D4 · `web/tests/edutrilha-livros-publicacao.spec.tsx` (guarda de sync) |
| `web/app/(workspace)/learning/books/components/BookSidebar.tsx` (exportar) | o link "Exportar Markdown" fica dentro de `<SoAdmin>`: quem só lê não exporta pela tela | [livros publicados](../20261228-0008-livros-publicados/design.md), D3 · `web/tests/edutrilha-livros-publicacao.spec.tsx` (guarda de sync) |
| `web/app/(workspace)/learning/books/components/BookSidebar.tsx` (título) | o título vira `<TituloDoLivro book={book} …/>`: inteiro, sem `line-clamp`, e trocado pela ficha (rota `PUT /api/edutrilha/livros/{id}/titulo`, só admin) | [livros publicados](../20261228-0008-livros-publicados/design.md), D3 · `web/tests/edutrilha-livros-publicacao.spec.tsx` (guarda de sync) |
| `web/app/(workspace)/learning/books/components/BookSidebar.tsx` (reconstruir) | o bloco "Reconstruir livro" do topo sai; no fim da barra entra `<ReconstruirEscondido …/>` ("Opções avançadas", fechado, confirmação digitando RECONSTRUIR) | [livros publicados](../20261228-0008-livros-publicados/design.md) · `web/tests/edutrilha-livros-acao-perigosa.spec.tsx` (guarda de sync) |
| `web/app/(workspace)/learning/books/components/PageReader.tsx` (gerar de novo) | o botão "Forçar nova geração" vira `<BotaoDeNovaGeracao …/>`, com confirmação e aviso de custo | [livros publicados](../20261228-0008-livros-publicados/design.md) · `web/tests/edutrilha-livros-acao-perigosa.spec.tsx` (guarda de sync) |
| `web/app/(workspace)/learning/books/components/blocks/BlockRenderer.tsx` | a barrinha de ações do bloco fica sempre visível para quem edita; o ↻ abre `ConfirmacaoSevera` (`AVISO_DO_BLOCO`) antes de gerar de novo | [livros publicados](../20261228-0008-livros-publicados/design.md) · `web/tests/edutrilha-livros-acao-perigosa.spec.tsx` (guarda de sync) |
| `web/components/learning/LearningDashboard.tsx` | `<NumerosDosLivros>` antes dos filtros e `CartaoDaAprendizagem` no lugar de `LearningCard` nas duas listas (`livro`, ou `livros` + `chave` do item) | [vitrine dos livros](../20261228-1540-vitrine-dos-livros/design.md) · `web/tests/edutrilha-livros-vitrine.spec.tsx` |
| `web/app/(workspace)/learning/books/components/BookSidebar.tsx` | `<FichaNoLivro book={book} />` abaixo do título: autor e revisão; botão da ficha só para o admin | [vitrine dos livros](../20261228-1540-vitrine-dos-livros/design.md) · `web/tests/edutrilha-livros-vitrine.spec.tsx` |
| `web/tests/learning-dashboard.spec.tsx` | uma linha: `useListaGuiada` simulado (admin), porque o cartão da vitrine pergunta quem vê tudo | [vitrine dos livros](../20261228-1540-vitrine-dos-livros/design.md) |
| `deeptutor/modules/manifests/server.json` (livros) | uma entrada de rota: `/api/edutrilha/livros` → `deeptutor.edutrilha.livros.api:router` (ficha do livro, só admin grava); regerar `router_index.json` | [vitrine dos livros](../20261228-1540-vitrine-dos-livros/design.md) · `tests/multi_user/test_edutrilha_livros_ficha.py` |
| `deeptutor/api/routers/auth.py` (`_learning_surface_for_path`, ferramentas) | no começo, `superficie_do_fork(normalized, method)` (`edutrilha/ferramentas/rotas.py`): Trilha de Domínio (`/api/mastery-paths`, `/api/dashboard/learning-library/mastery`) e ações de IA da escrita (`/api/documents/actions/*`) saem de "chat" para superfícies que só o gestor (escrita) ou ninguém da home guiada (Trilha) tem | [painel do professor e ferramentas do gestor](../20261229-0144-painel-do-professor-e-ferramentas-do-gestor/design.md) · `tests/multi_user/test_edutrilha_ferramentas_guardas.py` (guarda de sync) |
| `deeptutor/api/routers/auth.py` (`require_learning_surface`, cota) | depois de `assert_learning_surface`, `conferir_rota(request.method, request.url.path, route_path)` (`edutrilha/ferramentas/cota.py`): as rotas `ia` do inventário que não são turno (ações da escrita, resumo do "Salvar no Caderno", importações da leitura) passam pela cota | [painel do professor e ferramentas do gestor](../20261229-0144-painel-do-professor-e-ferramentas-do-gestor/design.md) · `tests/multi_user/test_edutrilha_ferramentas_guardas.py` (guarda de sync) |
| `deeptutor/multi_user/learning_access.py` (`apply_learning_policy`, companheiro do Caderno) | antes da cota, `conferir_turno(policy, payload)` (`edutrilha/ferramentas/turno.py`): turno com `note_document_id`/`note_generation` só para quem tem a Escrita com IA | [painel do professor e ferramentas do gestor](../20261229-0144-painel-do-professor-e-ferramentas-do-gestor/design.md) · `tests/multi_user/test_edutrilha_ferramentas_guardas.py` (guarda de sync) |
| `web/app/(workspace)/co-writer/[docId]/page.tsx` | `companion={companheiroDoFork(Companion)}` (o fork guarda um invólucro por companheiro: não remonta): sem a Escrita com IA, um aviso curto no lugar do companheiro (`features/edutrilha/ferramentas/companheiro.tsx`) | [painel do professor e ferramentas do gestor](../20261229-0144-painel-do-professor-e-ferramentas-do-gestor/design.md) · `web/tests/edutrilha-ferramentas.spec.tsx` (guarda de sync) |
| `deeptutor/modules/manifests/server.json` (ferramentas) | uma entrada de rota: `/api/edutrilha` → `deeptutor.edutrilha.ferramentas.api:router` (`/modo` e `/ferramentas`); regerar `router_index.json` | [painel do professor e ferramentas do gestor](../20261229-0144-painel-do-professor-e-ferramentas-do-gestor/design.md) · `tests/multi_user/test_edutrilha_ferramentas_modo.py` |

**Inventário de rotas (spec 20261229-0144, D10).** As chamadas acima só se protegem de sumir; uma rota **nova** do
upstream em `co_writer`, `notebook`, `reading` ou `reading_extensions` nasceria aberta ao professor ou fora da cota.
`deeptutor/edutrilha/ferramentas/inventario.py` lista todas essas rotas, cada uma marcada `ia` ou `sem_ia`, e
`tests/multi_user/test_edutrilha_ferramentas_inventario.py` compara com as rotas registradas no app: rota nova ou sumida
faz o teste falhar no sync. Antes de publicar, classificar a rota no inventário.

O fork já tem customizações anteriores a esta lista (marca, perfil, tradução).
Elas entram conforme forem revisitadas. O roteiro de atualização está em
[SYNC_UPSTREAM_BR.md](../../SYNC_UPSTREAM_BR.md).
