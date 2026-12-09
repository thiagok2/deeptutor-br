# Design Document: fallback de modelo removido

## Overview

A correção troca a Selecao_Orfa por uma utilizável **no servidor, no momento do
preparo do turno**, antes das validações que já existem. Assim o chat web, a CLI
e o SDK se comportam igual, e conversas antigas se consertam sozinhas no
primeiro envio.

A regra fica num módulo próprio do fork. O arquivo do upstream recebe só a
chamada, para reduzir conflito nos próximos merges (ver `SYNC_UPSTREAM_BR.md`).

## Architecture

```mermaid
flowchart TD
    A[Mensagem: Selecao do cliente ou Selecao_Guardada] --> B[request_preparer]
    B --> C[replace_stale_llm_selection]
    C -->|existe no Catalogo| D[Selecao mantida]
    C -->|inexistente mas não órfã| D
    C -->|órfã, administrador| E[Modelo_Ativo]
    C -->|órfã, Aluno| F[None]
    D --> G[Validações do upstream: permissão e existência]
    E --> G
    F --> H[Upstream escolhe o primeiro modelo liberado]
    H --> G
    G --> I[Executa o turno e grava a preferência]
```

### Design Decisions

| Decisão | Alternativas Consideradas | Justificativa |
|---------|---------------------------|---------------|
| Corrigir no servidor | Tratar no frontend; botão "limpar dados" | Vale para web, CLI e SDK; o Aluno não precisa entender o problema. Tradeoff: o seletor na tela pode mostrar o valor antigo até recarregar. |
| Substituir só a Selecao_Orfa | Substituir toda seleção inexistente | O upstream exige recusar um pedido inválido (`test_turn_runtime_rejects_invalid_llm_selection`). |
| Aluno recebe `None` | Dar o Modelo_Ativo a todos | O Modelo_Ativo pode não estar liberado para o Aluno; o caminho de concessão já existe. |
| Módulo separado | Escrever a regra dentro de `request_preparer.py` | 4 linhas no arquivo do upstream em vez de ~50. |
| Importar a validação na hora da chamada | Importar no topo do módulo | Os testes do upstream substituem a função no pacote; o preparo do turno faz o mesmo. |

## Components and Interfaces

### `deeptutor/services/model_selection/stale_fallback.py` (novo, do fork)

Decide se a Selecao é órfã e devolve a substituta.

```python
def replace_stale_llm_selection(
    selection: dict[str, str] | None,
    saved: Any,                      # preferences["llm_selection"] da conversa
) -> dict[str, str] | None:
    ...
```

Dependências: `get_model_catalog_service().load()`,
`merge_personal_llm_profiles`, `apply_llm_selection_to_catalog`,
`get_current_user`.

### `deeptutor/services/session/turns/request_preparer.py` (upstream, 4 linhas)

Chama a função logo após interpretar a Selecao e antes de
`apply_allowed_llm_selection`.

## Data Models

Nenhum modelo novo e nenhuma migração.

| Campo | Tipo | Descrição | Constraints |
|-------|------|-----------|-------------|
| `preferences.llm_selection.profile_id` | str | Perfil escolhido na conversa | Reescrito quando órfão |
| `preferences.llm_selection.model_id` | str | Modelo escolhido na conversa | Reescrito quando órfão |

`reasoning_effort` da Selecao_Orfa é descartado na substituição.

## Correctness Properties

### Property 1: Seleção existente é preservada
*For any* Catalogo e Selecao existente nele:
`replace_stale_llm_selection(Selecao, guardada)` SHALL devolver a própria Selecao.

**Validates: Requirements 3.1**

### Property 2: Resultado de seleção órfã é utilizável
*For any* Selecao_Orfa enviada pelo administrador:
o resultado SHALL ser `None` ou um par existente no Catalogo.

**Validates: Requirements 2.1**

### Property 3: Pedido inválido não é mascarado
*For any* Selecao inexistente com Perfil existente e diferente da guardada:
o resultado SHALL ser a própria Selecao, para ser recusada adiante.

**Validates: Requirements 3.2**

### Property 4: Aluno nunca ganha modelo por esta função
*For any* Selecao_Orfa enviada por um Aluno:
o resultado SHALL ser `None`.

**Validates: Requirements 2.3, 3.3**

## Error Handling

| Cenário | Tratamento | Impacto no Usuário |
|---------|------------|-------------------|
| Não há Modelo_Ativo válido (administrador) | Devolve `None`; segue o padrão do upstream | Usa a configuração padrão; a preferência antiga não é regravada |
| Aluno sem modelo liberado | Erro de acesso do upstream | Mensagem de falta de acesso |
| Selecao incompleta (só um dos ids) | Recusada antes de chegar à função | Erro `profile_id and model_id are required` |
| Pedido inválido não órfão | Validação do upstream | Erro `Invalid LLM selection` |

## Testing Strategy

### Property Tests
Não implementados. Candidatos: Properties 1 a 4 com Hypothesis, gerando
catálogos com 0 a 3 perfis e seleções existentes e inexistentes.

### Unit Tests (`tests/fork/test_stale_llm_selection.py`)
- Seleção existente é mantida.
- Perfil removido cai no Modelo_Ativo.
- Modelo removido e guardado na conversa cai no Modelo_Ativo.
- Modelo inexistente nunca guardado permanece, para ser recusado.
- Aluno recebe `None`.

### Integration Tests
- Conversa com Selecao_Guardada órfã executa `start_turn` e regrava a preferência.
- Não coberto: turno completo de um Aluno com seleção órfã.
- Manual: no app local, usar um modelo de teste numa conversa, apagá-lo e enviar nova mensagem.
