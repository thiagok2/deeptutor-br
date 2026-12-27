# Design: Prática do aluno sem IA, ligada ao EduTrilha

Status: v4 (27/12/2026): D15 (sessão única; PIN adiado) aguardando ok; v3.2 em implementação. POC de várias escolas: 100 alunos simultâneos, com radar. A v2 estava aprovada; a v3 troca a conta do aluno por uma sessão
do fork (escala e aluno sem chat por construção), acrescenta revisão espaçada e caderno de erros com o agendador do
DeepTutor (R10), a importação para o banco do professor (R11) e a escala de POC com radar (R12).

## Visão geral

```
Aluno (navegador, páginas /aluno/*, FORA do AppShell do DeepTutor)
  /aluno ── código ──► POST /api/edutrilha/aluno/entrar ─────────► tutor.pratica_codigos + tutor_leitura.turma_estudantes
         ── nome ───► POST /api/edutrilha/aluno/entrar/escolher ─► cookie "et_aluno" (sessão do fork, assinada)
  /aluno/pratica ───► /api/edutrilha/aluno/* (só a sessão do fork) ─► banco em memória + tutor.pratica_* (Postgres)
                                                                   └► agendador do DeepTutor (biblioteca, adaptador)
Professor (conta do DeepTutor, AppShell normal)
  /turma/[id] ──────► /api/edutrilha/pratica/* (require_auth) ─────► código, liberações, resumo 30 dias
  "Trazer para meu banco" ─► adaptador da importação do DeepTutor ─► Praticar / Banco de questões do professor
  calendário ◄── adaptador do CalendarStore (agrupado, fora da resposta do aluno)
Parceiro (chat do professor) ─► banco_questoes acao='pratica' ─────► tentativas por ALUNO_… (nunca nome)
```

Nenhum passo da Prática chama modelo de IA. Código novo: `deeptutor/edutrilha/pratica/` e
`web/features/edutrilha/pratica/`; páginas novas em `web/app/(publico)/aluno/`.

## D1. O aluno não é conta do DeepTutor

**Validates: Requirements 1.1, 1.3, 2.1, 2.5, 12.1**

- **Por quê:** o DeepTutor guarda as contas num único `users.json`, lido e convertido a cada requisição autenticada de
  qualquer pessoa (`decode_token → current_role → load_users`) e regravado inteiro a cada cadastro. Milhares de alunos
  ali deixariam todo o Tutor lento. Além disso, sem token do DeepTutor o aluno não alcança nenhuma rota do upstream:
  "aluno sem chat" vale por construção, sem depender da política nem de linha no upstream.
- **Sessão do fork** (`pratica/sessao.py`): cookie `et_aluno` (HttpOnly, SameSite=Lax, Secure em produção), com
  `estudante_id`, `turma_id`, `codigo_id`, `emitido`, `vence` assinados por HMAC-SHA256 com chave derivada do segredo que o DeepTutor já tem (`HMAC(load_or_create_auth_secret(), "edutrilha-aluno-v1")`; nenhum segredo novo)
  (mínimo 32 caracteres; sem segredo a entrada do aluno fica desligada, como a entrada já logada). Validade: **8 horas**
  (um dia de escola; como a sessão é do fork, não herda os 7 dias do DeepTutor).
- Conferência por requisição: assinatura + validade (memória) + "código ativo" (cache de 60 s por `codigo_id`). Ida ao
  banco só quando o cache vence (barato e simples).
- **Login futuro do EduTrilha (R2.5):** o EduTrilha devolve `sub` = usuário; o aluno se acha por
  `pedagogico.estudantes.user_id`. A spec futura emite o mesmo cookie `et_aluno` para aquele `estudante_id`. Nada aqui
  usa o código como identidade; tentativas e revisões apontam para `estudante_id`.
- **Defesa extra (R1.5, tarefa 3, feita):** perfil `ALUNO` em `politica_docente`/`papel.py` nega todo modo e toda
  superfície, caso uma conta do DeepTutor com esse perfil apareça um dia. `allowed_surfaces` é `["pratica"]`, porque o
  upstream lê `allowed_surfaces or ["chat", "reading"]` (lista vazia liberaria chat e leitura).

## D2. Separação das rotas

**Validates: Requirements 1.1–1.4, 8.1**

- Dois routers do fork, duas entradas no manifesto `server.json`:
  - `/api/edutrilha/aluno` → `pratica.api_aluno:router`, `auth: public`. Toda rota (menos `entrar`) exige a sessão
    `et_aluno` por dependência do fork; sem ela, 401. Nenhuma rota daqui aceita o token do DeepTutor.
  - `/api/edutrilha/pratica` → `pratica.api_professor:router`, `auth: authenticated` (professor/gestor, pelo papel).
- O cookie `et_aluno` não é o `dt_token`: qualquer rota do upstream chamada pelo aluno responde 401 (R1.3).
- **Teste de varredura:** com só o cookie `et_aluno`, percorre `app.routes` e chama cada rota; fora de
  `/api/edutrilha/aluno/*` e das públicas do upstream (login, status, plugins públicos), tudo 401/403/404. Rota nova do
  upstream que escape aparece no próximo sync.
- A linha que estava prevista em `quiz_judge.py` **não é mais necessária** (o aluno não tem token do DeepTutor).

## D3. Tabelas (esquema `tutor`)

**Validates: Requirements 2.2–2.4, 4.4, 5.1, 6.1–6.2, 9.1, 10.1, 10.5**

As quatro de `pratica_ddl.sql` (já escritas, não aplicadas) mais uma, para a revisão espaçada:

```sql
create table if not exists tutor.pratica_revisoes (
  estudante_id uuid not null,
  questao_id text not null references tutor.questoes(id),
  estado jsonb not null,           -- o estado do agendador do DeepTutor, como ele devolve
  vence_em timestamptz not null,   -- próxima revisão (copiado do estado, para indexar)
  ultima_certa boolean not null,   -- para "Meus erros"
  atualizado_em timestamptz not null default now(),
  primary key (estudante_id, questao_id)
);
create index if not exists pratica_revisoes_vence_idx on tutor.pratica_revisoes (estudante_id, vence_em);
```

- `tutor.pratica_eventos` passa a ser só do calendário do **professor** (o do aluno vem das tentativas, D11).
- DDL idempotente, `tutor_app` é dono do esquema. **Desenvolvimento = produção:** aplicar é a tarefa 2, com ok.

## D4. Entrada por código

**Validates: Requirements 2.2, 2.3, 2.4**

- Professor (`api_professor`): `POST/GET/DELETE /turmas/{turma_id}/codigo`. Gera 6 caracteres sem ambíguos, validade
  30 dias, desativa o anterior. Só turma do alcance (`turmas_da_tela()`) e de 9º ano (`turma_detalhes.ano_escolar`).
- Aluno (`api_aluno`, públicas, `Throttle` por origem como o login):
  - `POST /entrar {codigo}` → `{turma, alunos: [{chave, nome}]}`; `chave` = HMAC(`estudante_id`, `codigo_id`), opaca.
    Código vencido, desativado ou inexistente: mesma resposta genérica.
  - `POST /entrar/escolher {codigo, chave}` → confere de novo, grava o cookie `et_aluno`. Só aluno ativo da turma.
  - `POST /sair` → apaga o cookie.
- Código desativado derruba a sessão em até 60 s (cache do D1).

## D5. Estação e ordem das questões

**Validates: Requirements 3.1–3.5, 4.1, 6.1–6.3, 10.4**

- Estação por componente: `estacao_resultados` do aluno, rodada publicada mais recente (cache 5 min por aluno).
  Próxima estação: `bloco.proxima_estacao`. Níveis: `estacao_objetivos`.
- Candidatas = banco em memória (D14) ∩ liberações da turma (cache 60 s por turma); `por_estacao` → níveis da estação.
- Ordem (`pratica/ordem.py`, função pura):
  0. revisão vencida (`pratica_revisoes.vence_em <= agora`): antes de tudo, erradas primeiro (R10.4);
  1. não feita (+4; feita e errada +1; feita e certa 0);
  2. nível da estação atual (+3);
  3. descritor fraco do aluno na avaliação (+2);
  desempate estável por `hash(estudante_id, questao_id)`.
- Sem estação: regras 0 e 1. Nunca se inventa estação.

## D6. API do aluno

**Validates: Requirements 3.2, 4.1–4.5, 5.2, 9.2, 10.3**

| Rota (`/api/edutrilha/aluno`) | Devolve |
|------|---------|
| `GET /inicio` | nome, turma, por componente: estação atual → próxima, liberado, resumo, revisões de hoje |
| `GET /proxima?componente=&descritor=&modo=` | próxima questão (`modo`: `praticar`, `revisar`, `erros`), **sem** gabarito, resolução, nível, id do banco |
| `GET /descritores?componente=` | descritores liberados |
| `POST /responder {questao, alternativa}` | `{acertou, gabarito, resolucao}`; grava tentativa e revisão (D12) numa transação |
| `GET /calendario?mes=AAAA-MM` | dias com prática no mês, por componente (feitas, certas), das tentativas |

- Turma e aluno vêm só da sessão, nunca do navegador. Id da questão opaco (HMAC com a sessão).
- **Resolução** (`pratica/resolucao.py`): `nota_pedagogica` sem a abertura "Nível N da escala: …"; conferência nas
  1.856 questões, com lista das estranhas nesta pasta.

## D7. O que o professor vê e faz

**Validates: Requirements 5.3, 6.1, 6.2**

- Página da turma (`/turma/[id]`, do fork): bloco "Prática dos alunos" com código (gerar, ver, desativar), liberações
  (componente + descritores, ou "a estação de cada aluno") e tabela por aluno (nome na tela): estação LP/MT, última
  prática, feitas e acertos (1ª tentativa) nos últimos **30 dias**, revisões em atraso.
- Rotas em `api_professor`: `/turmas/{id}/liberacoes` (GET/POST/DELETE), `/turmas/{id}/resumo?dias=30`.

## D8. O parceiro do professor

**Validates: Requirements 7.1–7.5**

- Ação `pratica` na ferramenta `banco_questoes`: `turma_id`, `componente?`, `faixa?`, `aluno?` (`ALUNO_…`), `dias?`
  (padrão 30). Texto por aluno: `ALUNO_7F3A… · estação MT 2 → 3 · 12 feitas, 8 certas · última 26/12 · erra mais: D28,
  D29 · 3 revisões atrasadas`; linha "sem prática no período". Sem tentativas: diz isso.
- Alcance por `turmas_da_tela()`; só códigos (`contexto/codigos.py`), nunca nome.
- Bloco do contexto: ` · prática 12/8 (26/12)` por aluno como parte opcional (limite de 3.000). Uma consulta por turma,
  cache 5 min.
- Linha nas almas dos parceiros do professor ("use `acao='pratica'`; nunca invente números"). Publicar em prod: à parte.

## D9. Telas do aluno

**Validates: Requirements 1.2, 2.2, 3.2, 4.1–4.5, 9.2, 10.3**

- Páginas no grupo `(publico)`, **sem o AppShell do DeepTutor** (sem menu, sem chat, sem nada do professor):
  - `web/app/(publico)/aluno/page.tsx`: código → nomes (botões grandes) → `/aluno/pratica`.
  - `web/app/(publico)/aluno/pratica/page.tsx`: topo com nome, turma e "estação atual → próxima" por componente;
    abas **Praticar**, **Revisar** (com o número de hoje), **Meus erros**, **Meu calendário** (mês) e **Meu resumo**;
    questão com texto-base, figura saneada, alternativas, "Confirmar", resultado, resolução e "Próxima"; "Sair" visível.
- `proxy-policy.ts`: `/aluno` entra na lista de páginas sem login do DeepTutor, ao lado do `/sobre` (linha do fork
  que já existe). As rotas `/api/edutrilha/aluno/*` já passam pelo proxy do backend.
- Componentes do DeepTutor (cartão de questão, opções, calendário do mês): usar os de `web/components/` por import
  quando servirem como estão; nada copiado nem alterado. Se um não servir sem mexer, o fork faz o seu.

## D10. Testes

**Validates: Requirement 8.4, 8.1a**

- Varredura de rotas só com `et_aluno` (D2); cookie adulterado, vencido ou de código desativado → 401.
- Sem gabarito/resolução/nível/id do banco antes de responder; turma vinda do navegador ignorada; aluno de A não vê B.
- `primeira` só na 1ª; revisão: errou → volta antes, acertou → mais longe (pelo agendador real).
- Ordem D5 (função pura). Resolução nos dois formatos. Ferramenta `pratica` sem nome e no alcance.
- **Testes de contrato dos adaptadores** (quebram se um sync mudar a API): agendador (`schedule`), calendário
  (`CalendarStore` num diretório temporário), importação (`normalize_question`, `stage_import`, `commit_import`).
- Calendário do professor: agrupado, um evento por dia, recriado se apagado, falha não afeta o aluno.
- Importação: duas vezes não duplica; figura entra ou é avisada.

## D11. A prática no calendário

**Validates: Requirements 9.1–9.5, 12.1**

- **Aluno:** "Meu calendário" é montado das tentativas (`GET /calendario`, uma consulta indexada por mês). Sem arquivo
  de calendário por aluno (R12.1). Visual de calendário do mês, no estilo do DeepTutor.
- **Professor:** evento de dia inteiro por turma e componente no calendário do DeepTutor da conta do professor, num
  calendário próprio "Prática dos alunos", sem lembrete, com link `/turma/{id}` e sem nome de aluno.
  - Adaptador único `pratica/calendario.py` (`CalendarStore`, `EventInput`, troca de usuário com `set_current_user` /
    `reset_current_user` só durante a gravação). Nenhum arquivo do upstream alterado.
  - **Agrupado (simples na POC; radar item 6):** a resposta do aluno só marca "(turma, componente, dia) mudou" num conjunto em memória; uma
    tarefa de fundo a cada 60 s grava os marcados (um update por evento). Professores: contas do Tutor em
    `tutor_leitura.professor_turmas`. Id do evento em `tutor.pratica_eventos`; apagado pela pessoa → recriado.

## D12. Revisão espaçada e caderno de erros (agendador do DeepTutor)

**Validates: Requirements 10.1–10.5**

- Adaptador `pratica/revisao.py`: importa `deeptutor.services.practice.scheduler.schedule` e chama
  `schedule(estado, nota, agora)`; nota = `"again"` se errou, `"good"` se acertou (R10.2). Estado guardado como o
  agendador devolve (`jsonb`), `vence_em` copiado para indexar.
- "Revisar": `vence_em <= agora`, erradas primeiro. "Meus erros": `ultima_certa = false`.
- Gravado na mesma transação da tentativa (uma ida ao banco por resposta).

## D13. "Trazer para meu banco" (professor, banco do DeepTutor)

**Validates: Requirements 11.1–11.5**

- Rota `POST /api/edutrilha/pratica/meu-banco {componente, descritores?, turma_id+faixa?}` no `api_professor`, rodando
  com o usuário do professor (o banco do DeepTutor é por conta).
- Adaptador `pratica/meu_banco.py`: monta cada questão no formato da planilha do DeepTutor e usa a importação dele como
  biblioteca: `normalize_question` → `PracticeStore.stage_import(..., target="bank")` → `commit_import`. Campos:
  enunciado (com o id do banco do Tutor no início, como já combinado na spec do banco), alternativas A–D, gabarito,
  explicação = resolução (D6), tipo `single_choice`.
- Sem duplicar: antes de importar, lê as entradas do professor e pula as que já começam com o mesmo id.
- Figura: se o importador não aceitar SVG, a questão fica de fora e o retorno lista quantas (R11.4).
- Na tela: botão "Trazer para meu banco" na página da turma (por estação) e na área do banco de questões do fork.

## D14. Escala da prova de conceito (várias escolas, 100 alunos simultâneos)

**Validates: Requirements 12.1–12.5**

- **Nada do aluno no disco do Tutor nem no `users.json`** (D1).
- **Pool de conexões do fork** (`pratica/banco.py`), porque o Postgres do EduTrilha aceita **100 conexões no total**
  (`max_connections`, conferido em 27/12: 14 em uso), divididas com o próprio EduTrilha. Com conexão por consulta, 100
  alunos ao mesmo tempo poderiam esgotar o banco e derrubar o EduTrilha. O pool:
  - sem dependência nova (o `psycopg_pool` não está instalado; pô-lo mexeria no manifesto do upstream): uma fila de
    conexões `psycopg` reaproveitadas, com limite (`EDUTRILHA_PRATICA_CONEXOES`, padrão 8), espera curta (2 s) e
    descarte de conexão quebrada;
  - só a Prática usa o pool nesta spec; levar o resto do fork para ele é o item 2 do radar.
- **Por resposta:** 1 transação (tentativa + revisão), leituras por índice, nada de IA, nada de disco.
- **Banco de questões em memória** (recarga a cada 10 min) e caches curtos: sessão/código 60 s, liberações 60 s,
  estação 5 min, resumo da turma 5 min.
- **Calendário do professor agrupado** a cada 60 s (D11), fora da resposta do aluno.
- **Teste de carga** (`carga.py` nesta pasta, contra o `edutrilha_test` local): ~2.000 alunos sintéticos, **100
  respondendo ao mesmo tempo**; mede p50/p95 das rotas do aluno, `/api/auth/status` de um professor durante a carga e o
  máximo de conexões abertas pela Prática (deve ficar no limite do pool). Meta: p95 < 300 ms.
- Fora desta spec, no radar (`specs/docs/radar-de-escala.md`): `users.json` dos professores, caches compartilhados entre
  processos, SQLite por conta, milhares de simultâneos.

## D15. PIN por aluno e sessão única (R13, v4)

**Validates: Requirements 13.5, 13.6** (primeiro teste). O PIN (13.1–13.4) está escrito abaixo, marcado como
**adiado**: não entra no DDL nem nas tarefas agora.

Agora só `pratica_sessoes` entra em `pratica_ddl.sql`; `pratica_pins` fica aqui para quando o PIN voltar:

```sql
create table if not exists tutor.pratica_pins (
  turma_id uuid not null,
  estudante_id uuid not null,
  pin_hash text not null,               -- HMAC(chave da prática, estudante_id || pin); nunca o PIN
  criado_por text not null,
  criado_em timestamptz not null default now(),
  erros smallint not null default 0,    -- erros seguidos (zera ao acertar)
  travado_ate timestamptz,
  primary key (turma_id, estudante_id)
);
create table if not exists tutor.pratica_sessoes (
  id uuid primary key default gen_random_uuid(),
  estudante_id uuid not null,
  turma_id uuid not null,
  iniciada_em timestamptz not null default now(),
  encerrada_em timestamptz,
  motivo text check (motivo in ('sair','outra_entrada','codigo','vencida'))
);
create unique index if not exists pratica_sessoes_ativa_uq on tutor.pratica_sessoes (estudante_id) where encerrada_em is null;
create index if not exists pratica_sessoes_turma_idx on tutor.pratica_sessoes (turma_id, iniciada_em);
```

- **PIN (adiado)** (`pratica/pins.py`): 4 dígitos de `secrets`, sem sequências óbvias (1234, 0000, 1111…). Hash com HMAC da chave
  derivada (D1) + `estudante_id`: vazar só a tabela não basta para achar o PIN. Professor: `POST /turmas/{id}/pins`
  (todos os alunos ativos sem PIN, ou `refazer=true` para todos) e `POST /turmas/{id}/pins/{chave}` (um aluno) devolvem os
  PINs **uma vez**; a tela abre a lista para imprimir. `GET /turmas/{id}` passa a dizer, por aluno, se tem PIN e se está
  travado (sem o PIN).
- **Entrada com PIN (adiado):** `POST /entrar/escolher {codigo, chave, pin}`. Ordem: código ativo → aluno ativo da turma → travado? →
  confere o PIN (comparação em tempo constante). Erro: `erros+1`; no 5º, `travado_ate = now()+15 min`. Acerto: zera.
  Mensagens: sem PIN → "Peça seu PIN ao professor."; PIN errado → "PIN não confere." (com quantas tentativas restam).
  A lista de nomes em `/entrar` mostra todos (o professor gera os PINs de quem falta).
- **Sessão única:** ao entrar (hoje: código + nome; com PIN, depois de acertar), numa transação: encerra a sessão ativa do aluno (`motivo='outra_entrada'`) e cria
  outra; o cookie `et_aluno` ganha o campo `s` (id da sessão). Cookies antigos sem `s` → 401 (nada em produção ainda).
- **Conferência:** `aluno_da_sessao` passa a olhar "sessão ativa" junto do "código ativo", com cache de **15 s** por
  sessão (a sessão antiga cai em até 15 s; ~7 consultas/s com 100 alunos, dentro do pool). `/sair` encerra
  (`motivo='sair'`); desativar o código encerra as sessões da turma (`motivo='codigo'`).
- **Aviso ao aluno:** 401 com `detail.motivo = "outra_entrada"`; a tela volta para `/aluno` com a mensagem da R13.5.
- **Aviso ao professor:** `GET /turmas/{id}` traz `duplicadas_7d` por aluno (contagem de `motivo='outra_entrada'`); a
  tabela da turma mostra um selo "entrou em 2 aparelhos (3×)" com dica de conversar com a turma.
- **Login futuro (R13.7):** a entrada do EduTrilha cria a sessão pela mesma função (`abrir_sessao`), sem PIN.
- **Fora:** IP, aparelho, impressão digital do navegador (dado a mais, sem ganho para a POC).

## Arquivos do upstream tocados (só 2, cada um com teste e linha em `specs/docs/como-estender-o-fork.md`)

1. `deeptutor/modules/manifests/server.json`: duas entradas de rota (`/api/edutrilha/aluno`, `/api/edutrilha/pratica`),
   no padrão das 5 de hoje; `router_index.json` regerado pelo script.
2. `web/lib/proxy-policy.ts`: `/aluno` na lista de páginas sem login, na linha do fork que já existe (`/sobre`).

O resto usa o DeepTutor por import (agendador, calendário, importação, componentes), cada um atrás de um adaptador com
teste de contrato.

## Pontos que pedem ok

1. Aplicar o DDL (cinco tabelas) no banco do EduTrilha, que é o mesmo de produção (tarefa 2).
2. ~~Segredo novo~~ — decidido 27/12: chave derivada do segredo do DeepTutor; nada novo no `.env` nem no Coolify.
   Decidido também: sem sync com o upstream agora (fechar versão antes); sem "ver como aluno"; sem CPF na tela (entrada é código + nome).
3. Sessão do aluno de 8 horas (antes: 7 dias, herdados do DeepTutor).
4. (v4) Sessão única com queda da anterior em até 15 s e aviso ao professor. O DDL passa a ter **6 tabelas**. PIN por
   aluno adiado (fora do primeiro teste).
