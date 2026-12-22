# Design: busca do parceiro do gestor

## Components and Interfaces
- `specs/20261219-1100-base-de-achados/scripts/financiamento_potencial.py`: tira a estimativa própria do VAAR perdido
  (rede e tabela do estado) e aponta a conta oficial (plano de ganho e ficha). Arquivos das 3 redes e do estado regerados.
- `specs/20261219-1100-base-de-achados/scripts/conferir_numeros.py`: toda faixa de "VAAR que deixou de entrar" nos
  arquivos da rede tem de estar na ficha ou no plano de ganho. Chamado por `criar_parceiros._publicar` (local e produção).
- `specs/20261220-1500-parceiros-gestor/numeros_da_rede.py`: `alma_completa(chave)` = alma + bloco de números
  (ficha: como está, onde ver, deficiências, VAAR ano a ano, 2019 a 2025; placar do PME/PEE). Usado por
  `rodar_perguntas.py` e `criar_parceiros.py`.
- `deeptutor/edutrilha/gestor/busca.py`: `ajuste_da_busca(partner_id)` e `consulta_da_busca(pergunta, ajuste)`; nomes
  da rede e dos 102 municípios em `mapa_parceiros_gestor.json` (`busca`, `municipios_al`).
- `deeptutor/services/partners/runtime.py`: põe `metadata["kb_seed"] = {"query", "chars_per_kb"}` no turno do parceiro
  do gestor (fora de grupo). Falha vira busca sem ajuste.
- `deeptutor/agents/loop/pipeline.py` (`_retrieve_kb_seed_block`): usa `kb_seed` quando existe; sem ele, igual ao upstream.

## Error Handling
Mapa ilegível ou parceiro fora do mapa: `None`, busca como no DeepTutor. Divergência de número: publicação para.

## Testing Strategy
- `tests/multi_user/test_edutrilha_gestor_busca.py` (consulta com e sem município, nomes ambíguos, Estado).
- `tests/agents/chat/test_kb_seed_context.py::test_run_uses_caller_pinned_seed_query_and_budget`.
- `conferir_numeros.py` contra os arquivos antigos (pega Maceió 34,9–69,4 e Palmeira 6,0–11,9) e os novos (ok).
- As 32 perguntas de novo, comparando com final-32.json.
