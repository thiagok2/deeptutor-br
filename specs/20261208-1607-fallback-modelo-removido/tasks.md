# Implementation Plan: fallback de modelo removido

## Overview

Bottom-up: primeiro a regra isolada num módulo do fork, depois a ligação no
preparo do turno, depois os testes e a documentação.

## Tasks

- [x] 1. Regra de substituição
  - [x] 1.1 Criar `replace_stale_llm_selection` em `deeptutor/services/model_selection/stale_fallback.py`
    - Devolver a seleção quando existir no catálogo (com modelos pessoais)
    - Tratar como órfã só se o perfil não existir ou se for a guardada
    - Administrador recebe o modelo ativo; Aluno recebe `None`
    - Registrar a substituição no log
    - _Requirements: 2.1, 2.3, 2.4, 3.1, 3.2_

- [x] 2. Integração
  - [x] 2.1 Chamar a regra em `deeptutor/services/session/turns/request_preparer.py`
    - Inserir antes de `apply_allowed_llm_selection`
    - Passar `preferences.get("llm_selection")` como seleção guardada
    - _Requirements: 2.1, 2.2, 2.3, 3.3, 3.4, 3.5_

- [x] 3. Testes
  - [x] 3.1 Criar `tests/fork/test_stale_llm_selection.py`
    - 5 testes da regra e 1 de integração com `start_turn`
    - _Requirements: 2.1, 2.2, 3.1, 3.2_
  - [ ] 3.2 Testar turno completo de Aluno com seleção órfã em `tests/fork/test_stale_llm_selection.py`
    - Aluno com modelo liberado: usa esse modelo e regrava a preferência
    - Aluno sem modelo liberado: erro de acesso
    - Aluno com seleção existente não liberada: recusado
    - _Requirements: 2.3, 3.3, 3.4_
  - [ ] 3.3 Testar a linha de log em `tests/fork/test_stale_llm_selection.py`
    - Usar `caplog` numa substituição
    - _Requirements: 2.4_
  - [ ]* 3.4 Escrever property tests das Properties 1 a 4 em `tests/fork/test_stale_llm_selection.py`
    - _Requirements: 2.1, 2.3, 3.1, 3.2_

- [x] 4. Documentação
  - [x] 4.1 Registrar a customização em `SYNC_UPSTREAM_BR.md`
    - Linha na tabela de customizações e ajuste da seção de armadilhas
    - _Requirements: 2.1_

- [ ] 5. Checkpoint - Validação local
  - Apagar um modelo de teste usado numa conversa e enviar nova mensagem: a resposta chega sem erro
  - O terminal mostra `Replacing a model selection that no longer exists in the catalog`
  - Só depois: levar para a `develop`, publicar e reiniciar o serviço

## Resultados dos testes (2026-12-08)

- Teste novo: 6 passam. Sem a correção, o de integração falha.
- Turnos, sessões, seleção de modelo, multiusuário, co-writer e partners:
  1306 passam, 1 pulado, 2 falham.
- As 2 falhas (`test_regenerate.py`) ocorrem também sem a mudança: os testes
  leem o idioma `pt` do `data/` local.
- Suíte completa do backend: não executada para esta mudança.

## Notes

- Tasks marcadas com `*` são opcionais.
- Ajuste durante a implementação: a primeira versão importava a validação no
  topo do módulo e quebrou um teste do upstream; passou a importar na chamada.
- Fora de escopo, possível próxima spec: co-writer, partners e bases de
  conhecimento validam o modelo por conta própria e não têm este fallback.

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1"] },
    { "id": 1, "tasks": ["2.1"] },
    { "id": 2, "tasks": ["3.1", "4.1"] },
    { "id": 3, "tasks": ["3.2", "3.3", "3.4"] }
  ]
}
```
