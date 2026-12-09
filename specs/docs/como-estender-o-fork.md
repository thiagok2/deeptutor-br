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

O fork já tem customizações anteriores a esta lista (marca, perfil, tradução).
Elas entram conforme forem revisitadas. O roteiro de atualização está em
[SYNC_UPSTREAM_BR.md](../../SYNC_UPSTREAM_BR.md).
