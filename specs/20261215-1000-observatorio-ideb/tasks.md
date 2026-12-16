# Observatório Ideb — Tasks (rascunho, depende da aprovação de requisitos e design)

Legenda: `[ ]` a fazer · quem depende de resposta está marcado com **(?)**.

## Fase 0 — Preparar
- [x] T0.1 Acesso ao SGP2 liberado; escopo Brasil; sem Alembic (scripts manuais).
- [x] T0.2 Colunas e volumes de `tb_uf`, `tb_municipio`, `tb_instituicao` lidos (ver requisitos §2.3). Tipo, situação e dependência também lidos.
- [x] T0.2b Censo completo 2025: origem é `institucional.tb_unidade_ensino_censo_inep` do SGP2 (214.192 escolas), não o CSV do Inep.
- [x] T0.3 `design.md` escrito. **Aguardando aprovação** antes de qualquer script.

## Fase 1 — Esquema e dimensões
- [x] T1.1 Esquema `observatorio` e todas as tabelas criados no banco local (`scripts/observatorio/01_esquema.sql`, recria o esquema); sem tabela de versão (trabalho pontual).
- [x] T1.2 `tb_regiao`, `tb_uf`, `tb_municipio` carregadas por `04_dimensoes.sh`: 5 regiões, 27 UFs, 5.571 municípios. Conferência com o Censo fica para a Fase 2b.
- [x] T1.3 `tb_rede` e `tb_etapa` (listas fixas).
- [x] T1.4 Comentários em todas as tabelas e colunas.

## Fase 2 — Ponte do SGP2 (só instituições com INEP, escolas)
- [x] T2.1 Criar `staging.tb_instituicao_sgp2` (desnormalizada: UF, município, dependência e situação por nome) com só as escolas (tipo 3) que têm INEP, ~227 mil (decidido).
- [x] T2.2 Preencher `co_instituicao` em `staging.tb_unidade_ensino_censo_inep` por INEP; relatório dos que não ligam.

## Fase 2b — Censo 2025 completo (se confirmado)
- [x] T2b.1 Copiar o Censo **2025** do SGP2 para `staging.tb_unidade_ensino_censo_inep` (mesmo layout, 427 colunas) por `\copy` em arquivo temporário (são dois bancos; sem consulta entre eles). Substitui as 3.322 de Alagoas, que já são do mesmo ano e origem.
- [x] T2b.2 Conferir: 214.192 linhas, `co_entidade` único, contagem por UF e dependência igual à origem.

## Fase 3 — Leitura das planilhas
- [x] T3.1 Script `05_carregar_ideb.py` em `deeptutor-br/scripts/observatorio/` (Python, `uv`; não dentro de `ideb2025/`): lê o `.xlsx`, acha a linha de códigos `VL_*`, passa de largo para longo (escola × etapa × edição).
- [x] T3.2 Tratar `-` e demais marcas como nulo; converter vírgula/percentual; validar tipos.
- [x] T3.3 Cobrir os 3 níveis de escola (AI, AF, EM) e os de município, UF/região, Brasil e EM integrado.
- [x] T3.4 Teste do leitor com uma amostra pequena (fixture) antes de rodar nos arquivos inteiros.

> Fase 3 concluída: `scripts/observatorio/ideb_leitor.py` + `test_ideb_leitor.py` (8 testes passam). Perfil: 0 chaves duplicadas, 0 textos desconhecidos; ND e `*` tratados (ver design §4.3).

## Fase 4 — Fatos e escola
- [x] T4.1 `tb_instituicao`: uma linha por INEP (do Ideb, enriquecida pelo Censo onde houver e pelo SGP2 via `co_instituicao_sgp2`).
- [x] T4.2 `tb_ideb_instituicao` com carga idempotente (upsert por escola, etapa, edição) e coluna da fonte.
- [x] T4.3 `tb_ideb_municipio`, `tb_ideb_uf`, `tb_ideb_brasil`.
- [ ] T4.4 Índices pelos acessos de uso: INEP, município, UF, edição.

> Fase 4 concluída no banco local (2 min): 217.763 instituições; ideb 1.046.809 / aprovação 4.757.332 linhas na instituição; município 207.299 / 1.049.894; território 4.164 / 21.942. Vocabulário: instituição (não escola). Ver `scripts/observatorio/LEIAME.md`.

## Fase 5 — Consultas e conferência (concluída; sem views, por decisão de 16/12/2026)
- [x] T5.1 Catálogo de consultas em `scripts/observatorio/CONSULTAS.md` (31 consultas, A a E), todas testadas por `08_testar_consultas.py`. Views: avaliar depois, a partir do uso.
- [x] T5.2 `07_conferir.py`, leitura independente das planilhas: contagem de células por indicador e etapa igual ao banco (21 de 21) e 20 instituições por etapa comparadas célula a célula (5.980 células, 0 diferenças).
- [x] T5.3 Alagoas: 3.419 instituições (3.322 no Censo, 1.704 no Ideb, 3.351 no SGP2); 68 do Ideb sem SGP2.

> Banco remoto (161.153.103.103) carregado em 16/12/2026 com `rodar_tudo.sh`: mesmas contagens do local, conferência independente "tudo confere", 93 tabelas pré-existentes sem diferença e `staging.tb_unidade_ensino_censo_inep` (Alagoas) idêntica (hash).

## Fase 6 — Fechar
- [x] T6.1 Repetir no banco remoto, depois de aprovado o local.
- [ ] T6.2 Conceder leitura ao `tutor_app` só pelas visões.

## Fase 7 — Depois da consolidação (decisões, ainda não iniciadas)
- [ ] T7.1 **(?)** Decidir o que vai para as tabelas do EduTrilha e o que fica só no `observatorio`. Posição atual: o aplicativo **consulta o `observatorio`** (leitura), sem copiar para `trilhas.*`/`identidade.*`.
- [ ] T7.2 **(?)** Acesso do aplicativo: papel de leitura só no esquema `observatorio` (padrão do `tutor_app`: leitura por visões/esquema de leitura, sem escrita).
- [ ] T7.3 **(?)** Censo: nada de consulta ao `staging`. Criar no `observatorio` uma tabela curada do Censo com **nomes do padrão EduTrilha** (e não os 427 códigos do Inep), só com o que o aplicativo vai usar. Definir a lista de campos e o padrão de nomes.
- [ ] T7.4 **(?)** Se a aplicação for ler isso, criar os modelos e objetos do lado do aplicativo (SQLAlchemy/Pydantic, no repositório do backend, fora desta pasta).
- [ ] T7.5 Avaliar views a partir do catálogo de consultas.
- [x] T7.6 `observatorio` renomeado para o padrão EduTrilha (mapa aprovado em 16/12/2026; dimensões com `id` uuid + chave única, fatos com chave natural). Recarregado e reconferido: mesmas contagens, 31 consultas OK, 0 diferenças na amostra.
- [x] T7.7a Metas estimadas pelo método A (`nt2-2007-estendida`, 2023–2031) populadas: instituição 233 mil linhas (AI 27.949 e AF 18.650 instituições), município 60 mil (AI), território 1.830. Consultas F1–F5. Validação: com a mesma fórmula, 89–92% das metas publicadas de 2017/2019/2021 batem na 1ª casa.
- [x] T7.7c Base adaptada (primeira edição disponível) e Anos Finais por município carregados; metas recalculadas (instituição 655 mil linhas, município 200 mil).
- [ ] T7.7b **(?)** Quando chegar o método novo: nova `versao_formula` ao lado da atual (nada é apagado). Metas do Ideb Metas do Ideb para as edições sem meta publicada (2023 em diante): aguardando a fórmula do usuário. Tabela própria (decisão 16/12/2026), com junção com a meta publicada e flag de estimada; `meta_ideb` publicada não é sobrescrita.
