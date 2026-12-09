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
5. **Texto de tela** vai para `web/overlays/pt-BR.json`.
6. Antes de construir, conferir se o upstream já não fez.

## Arquivos do upstream alterados

| Arquivo | Motivo | Spec |
|---|---|---|
| *(preencher a cada implementação)* | | |

O fork já tem customizações anteriores a esta lista (marca, perfil, tradução).
Elas entram conforme forem revisitadas. O roteiro de atualização está em
[SYNC_UPSTREAM_BR.md](../../SYNC_UPSTREAM_BR.md).
