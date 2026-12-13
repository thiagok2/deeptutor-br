# Tasks: banco de questões do Tutor

> Estado: aguardando aprovação do `design.md`. Marcar `[x]` ao concluir.

## Fase 0: acesso e teste
- [x] T0.1 Pedir ao EduTrilha as concessões de `tutor_questoes.sql` (desenvolvimento e produção).
- [x] T0.2 (30/30 aprovadas em 44 tentativas, 68%) Spike do multiplicador (design §7): 3 sementes MT + 3 LP × 5 variantes; relatório de custo, tempo, reprovas e acerto do gabarito.
- [x] T0.3 (laço enxuto próprio) Decidir: laço enxuto próprio ou reaproveitar mais do gerador do DeepTutor.

## Regra de evolução com o upstream (vale para todas as fases)
- Tudo novo fica em pastas só do fork (`deeptutor/edutrilha/banco_questoes/`, `web/lib/folhas-impressao.ts`); o que tocar em arquivo do upstream é o mínimo e fica anotado aqui.
- Catálogo no Postgres do EduTrilha (esquema `tutor`), independente do SQLite e das migrações do DeepTutor.
- Conversão catálogo → formato nativo de questão/quiz/caderno em **um único adaptador**, com **teste de contrato** que quebra se o upstream mudar o esquema.
- Registro da ferramenta `banco_questoes`: verificar antes o ponto de menor atrito no upstream (uma linha) e anotar o arquivo tocado.
- Impressão de `[ID]` e figuras vai em `folhas-impressao.ts`, não no componente `AssistantResponse.tsx`.
- Arquivos do upstream tocados (T3.1): `deeptutor/modules/manifests/questions.json` (bloco `banco_questoes`) e `deeptutor/tools/builtin/__init__.py` (uma linha em `CONFIGURABLE_BUILTIN_TOOL_NAMES`).
- Após cada fase, testar o merge na branch `sync/upstream-test`.

- **Decisão (13/12):** o banco só serve questões **completas**; a descrição da figura não substitui a figura. Figuras liberadas: o servidor entrega o SVG validado (`GET /api/edutrilha/contexto/figura/{id}.svg`), a folha traz o marcador `[[figura:ID]]` e a página /imprimir o troca pela imagem; o multiplicador confere a figura **rasterizando o SVG** e resolvendo o item só pela imagem.

## Fase 1: banco
- [x] T1.1 Migração do esquema `tutor` (`questoes`, `questoes_usadas`) e módulo `deeptutor/edutrilha/banco_questoes/` (modelo, leitura das sementes direto de `trilhas.itens`, gravação).
- [x] T1.2 (471 sementes: LP 240, MT 231, no desenvolvimento) Importar as sementes (9º ano, MT e LP; ATIVO e RASCUNHO por ora) como `origem=EDUTRILHA`, `situacao_revisao=REVISADO_IA`.
- [x] T1.3 (ids `T-<semente>-<n>`; `T-…-N-…` para questões novas fica para quando houver geração livre) Geração de ids (`T-…`) e testes.
- [ ] T1.4 Adaptador catálogo → formato nativo (`question_id/options/correct_answer/explanation`) + teste de contrato.

- [x] T1.0 Tabelas `tutor.questoes`, `tutor.questoes_usadas`, `tutor.cadernos`, `tutor.cadernos_questoes` criadas no desenvolvimento (DDL a repetir em produção, documentar no roteiro).
- [x] T1.5 (`cadernos.py`; ações `montar_caderno`, `caderno`, `meus_cadernos` na ferramenta; folhas com os títulos que a impressão reconhece) Módulo de cadernos (criar, adicionar/ordenar questões, listar) e impressão a partir do caderno (folha do aluno e do professor).

## Fase 2: multiplicador
- [x] T2.1 Gerador de variantes (um item por vez) mantendo descritor, nível e Bloom.
- [x] T2.2 Portão de qualidade (esquema, gabarito por segunda passada, distratores, nível, cópia, adequação).
- [x] T2.3 (script `scripts/multiplicar_questoes.py`, retomável, orçamento por `--max-sementes`; piloto de 1 semente gravou 2 variantes; **lote completo aguarda aprovação de custo**) Lote assíncrono com orçamento, retomada e amostra para revisão; meta 5 por semente, aceita menos.

## Fase 3: especialista e impressão
- [x] T3.1 (ações `buscar` e `ver`; `marcar_uso` e cadernos em T1.5) Ferramenta `banco_questoes` (`buscar`, `ver`, `marcar_uso`) para os parceiros; sem repetir na estação.
- [x] T3.2 Alma (Matemática e LP, via `_modelo.md` e `parametros.json`): o especialista **oferece** questões, simulados e testes do banco (por descritor, nível e Bloom), monta **cadernos** com `[ID]`, sempre fecha com folha do aluno e do professor (gabarito), não repete questão na estação, e só gera questão nova quando o banco não cobre; conferência com novos casos (C15 simulado do banco, C16 teste por descritor). Depende de T3.1.
- [x] T3.3 Impressão com `[ID]` e figuras (marcador `[[figura:ID]]` → `/imprimir` busca o SVG pelo servidor). No chat o marcador aparece como texto até a folha ser impressa.
- [~] T3.4 (C15, C16, C17 e roteiro 6c escritos; falta rodar a conferência como professor) Conferência (C03 e novos casos) e roteiro de produção.

## Depois
- [ ] Quiz do Tutor com o mesmo registro; revisão por pessoa na tela; outros anos.
