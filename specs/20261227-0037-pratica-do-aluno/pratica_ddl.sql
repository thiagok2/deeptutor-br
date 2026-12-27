-- Prática do aluno (specs/20261227-0037-pratica-do-aluno, D3, D11 e D12). Esquema tutor, Postgres do EduTrilha.
-- Executar como tutor_app (ou dono do esquema). Idempotente: pode rodar de novo sem efeito.
-- ATENÇÃO: o banco de desenvolvimento é o de produção. Aplicar só com ok (tarefa 2).
-- Dado de aluno: só estudante_id (uuid do EduTrilha). Nenhum nome, CPF ou data de nascimento.

begin;

-- Código da turma para a entrada do aluno (D4). Um código ativo por turma (o anterior é desativado pelo Tutor).
create table if not exists tutor.pratica_codigos (
  id uuid primary key default gen_random_uuid(),
  turma_id uuid not null,
  codigo text not null check (codigo ~ '^[A-HJKMNP-Z2-9]{6}$'),  -- sem 0/O, 1/I/L
  criado_por text not null,                                       -- conta do professor no Tutor
  criado_em timestamptz not null default now(),
  vence_em timestamptz not null,
  desativado_em timestamptz,
  constraint pratica_codigos_validade_ck check (vence_em > criado_em)
);
create unique index if not exists pratica_codigos_ativo_uq on tutor.pratica_codigos (codigo) where desativado_em is null;
create index if not exists pratica_codigos_turma_idx on tutor.pratica_codigos (turma_id) where desativado_em is null;

-- O que o professor liberou para a turma (D5, R6).
create table if not exists tutor.pratica_liberacoes (
  id uuid primary key default gen_random_uuid(),
  turma_id uuid not null,
  componente text not null check (componente in ('LP','MT')),
  descritor_codigo text,                                          -- null = todos do componente
  por_estacao boolean not null default false,                     -- só os níveis da estação de cada aluno
  criado_por text not null,
  criado_em timestamptz not null default now(),
  removido_em timestamptz
);
create index if not exists pratica_liberacoes_turma_idx on tutor.pratica_liberacoes (turma_id) where removido_em is null;

-- Cada resposta do aluno (D3, R5). "primeira" conta nos acertos; refazer é só prática.
create table if not exists tutor.pratica_tentativas (
  id bigserial primary key,
  estudante_id uuid not null,
  turma_id uuid not null,
  questao_id text not null references tutor.questoes(id),
  componente text not null check (componente in ('LP','MT')),
  descritor_codigo text not null,
  alternativa text not null check (alternativa in ('A','B','C','D','E')),
  acertou boolean not null,
  primeira boolean not null,
  faixa text,                                                     -- estação do aluno no componente naquele momento
  criado_em timestamptz not null default now()
);
create index if not exists pratica_tentativas_turma_idx on tutor.pratica_tentativas (turma_id, criado_em);
create index if not exists pratica_tentativas_aluno_idx on tutor.pratica_tentativas (estudante_id, questao_id);
-- No máximo uma "primeira" por aluno e questão, mesmo com dois cliques ao mesmo tempo.
create unique index if not exists pratica_tentativas_primeira_uq
  on tutor.pratica_tentativas (estudante_id, questao_id) where primeira;

-- Revisão espaçada do aluno (D12): estado do agendador do DeepTutor por aluno e questão.
create table if not exists tutor.pratica_revisoes (
  estudante_id uuid not null,
  questao_id text not null references tutor.questoes(id),
  estado jsonb not null,                                          -- como o agendador do DeepTutor devolve
  vence_em timestamptz not null,                                  -- próxima revisão (copiado do estado, para indexar)
  ultima_certa boolean not null,                                  -- "Meus erros"
  atualizado_em timestamptz not null default now(),
  primary key (estudante_id, questao_id)
);
create index if not exists pratica_revisoes_vence_idx on tutor.pratica_revisoes (estudante_id, vence_em);

-- Evento do calendário do DeepTutor do PROFESSOR que corresponde a cada dia (D11). O do aluno vem das tentativas.
create table if not exists tutor.pratica_eventos (
  conta text not null,                                            -- conta do Tutor dona do calendário
  chave text not null,                                            -- '<turma_id>:MT' | '<turma_id>:LP'
  dia date not null,
  evento_id text not null,
  atualizado_em timestamptz not null default now(),
  primary key (conta, chave, dia)
);

-- Sessão única do aluno (D15, R13): uma ativa por estudante; a anterior cai com motivo 'outra_entrada'.
create table if not exists tutor.pratica_sessoes (
  id uuid primary key default gen_random_uuid(),
  estudante_id uuid not null,
  turma_id uuid not null,
  iniciada_em timestamptz not null default now(),
  encerrada_em timestamptz,
  motivo text check (motivo in ('sair','outra_entrada','codigo','vencida')),
  constraint pratica_sessoes_encerrada_ck check ((encerrada_em is null) = (motivo is null))
);
create unique index if not exists pratica_sessoes_ativa_uq on tutor.pratica_sessoes (estudante_id) where encerrada_em is null;
create index if not exists pratica_sessoes_turma_idx on tutor.pratica_sessoes (turma_id, iniciada_em);

-- Acesso do Tutor. Hoje o tutor_app é dono do esquema (e das tabelas que criar), então estas concessões só valem se
-- outro papel rodar o DDL. A regra de uso (sem apagar tentativa; código e liberação só se desativam) fica no código.
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'tutor_app') then
    grant select, insert, update on tutor.pratica_codigos, tutor.pratica_liberacoes to tutor_app;
    grant select, insert on tutor.pratica_tentativas to tutor_app;
    grant usage, select on sequence tutor.pratica_tentativas_id_seq to tutor_app;
    grant select, insert, update on tutor.pratica_revisoes to tutor_app;
    grant select, insert, update, delete on tutor.pratica_eventos to tutor_app;
    grant select, insert, update on tutor.pratica_sessoes to tutor_app;
  end if;
end $$;

commit;

-- Conferência depois de aplicar (deve dar 5 linhas, todas com 0):
-- select 'codigos', count(*) from tutor.pratica_codigos union all
-- select 'liberacoes', count(*) from tutor.pratica_liberacoes union all
-- select 'tentativas', count(*) from tutor.pratica_tentativas union all
-- select 'revisoes', count(*) from tutor.pratica_revisoes union all
-- select 'eventos', count(*) from tutor.pratica_eventos;
