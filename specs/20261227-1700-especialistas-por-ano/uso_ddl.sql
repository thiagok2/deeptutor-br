-- Uso do professor por ano (specs/20261227-1700-especialistas-por-ano, R6 e D7). Esquema tutor, Postgres do EduTrilha.
-- Idempotente. Aplicar no banco LOCAL; em produção só com ok do Thiago, antes do deploy.
-- Sem dado de aluno: só a conta do professor, a turma e o ano.

begin;

create table if not exists tutor.uso_professor (
  id bigserial primary key,
  conta text not null,                -- conta do professor no Tutor (edu_<uuid>)
  professor_id uuid,                  -- id do professor no EduTrilha, quando houver
  turma_id uuid,                      -- null: ação sem turma escolhida
  ano_escolar text not null default '',
  tipo_ano text check (tipo_ano in ('prova', 'leve', 'conteudo')),
  acao text not null check (acao in ('conversa', 'conteudo', 'folha', 'quiz', 'pratica')),
  dia date not null default current_date,
  criado_em timestamptz not null default now()
);
-- Conversa conta no máximo uma vez por conta, turma e dia (P5).
create unique index if not exists uso_professor_conversa_dia_uq
  on tutor.uso_professor (conta, coalesce(turma_id, '00000000-0000-0000-0000-000000000000'::uuid), dia)
  where acao = 'conversa';
create index if not exists uso_professor_dia_idx on tutor.uso_professor (dia, acao);
create index if not exists uso_professor_conta_idx on tutor.uso_professor (conta, dia);

do $$
begin
  if exists (select 1 from pg_roles where rolname = 'tutor_app') then
    grant select, insert on tutor.uso_professor to tutor_app;
    grant usage, select on sequence tutor.uso_professor_id_seq to tutor_app;
  end if;
end $$;

commit;

-- Conferência: select acao, tipo_ano, count(*) from tutor.uso_professor group by 1, 2;
