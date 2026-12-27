-- Acompanhamento da prática (spec 20261227-0954, D1): quiz do professor e origem da tentativa.
-- Idempotente. Depende de pratica_ddl.sql (spec 20261227-0037). Local primeiro; produção só com ok.
begin;

create table if not exists tutor.pratica_quizzes (
  id uuid primary key default gen_random_uuid(),
  turma_id uuid not null,
  nome text not null check (length(nome) between 1 and 80),
  componente text not null check (componente in ('LP','MT')),
  descritores text[] not null default '{}',          -- vazio = todos do componente
  abre_em timestamptz not null default now(),
  fecha_em timestamptz not null,
  encerrado_em timestamptz,                           -- encerrado antes do prazo
  criado_por text not null,
  criado_em timestamptz not null default now(),
  removido_em timestamptz,
  constraint pratica_quizzes_prazo_ck check (fecha_em > abre_em)
);
create index if not exists pratica_quizzes_turma_idx on tutor.pratica_quizzes (turma_id, abre_em desc) where removido_em is null;

create table if not exists tutor.pratica_quiz_questoes (
  quiz_id uuid not null references tutor.pratica_quizzes(id),
  posicao smallint not null check (posicao between 1 and 30),
  questao_id text not null references tutor.questoes(id),
  primary key (quiz_id, posicao),
  unique (quiz_id, questao_id)
);

alter table tutor.pratica_tentativas add column if not exists quiz_id uuid references tutor.pratica_quizzes(id);
-- Uma resposta por aluno e questão dentro do quiz, mesmo com dois cliques.
create unique index if not exists pratica_tentativas_quiz_uq
  on tutor.pratica_tentativas (quiz_id, estudante_id, questao_id) where quiz_id is not null;
create index if not exists pratica_tentativas_questao_idx on tutor.pratica_tentativas (questao_id, criado_em);

do $$
begin
  if exists (select 1 from pg_roles where rolname = 'tutor_app') then
    grant select, insert, update on tutor.pratica_quizzes to tutor_app;
    grant select, insert, delete on tutor.pratica_quiz_questoes to tutor_app;
  end if;
end $$;

commit;
