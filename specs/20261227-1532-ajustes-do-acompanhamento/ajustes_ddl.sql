-- Ajustes do acompanhamento (spec 20261227-1532, D10): o professor escolhe se os alunos veem o ranking do quiz.
-- Idempotente. Depende de jogo_ddl.sql (spec 20261227-1343). Local primeiro; produção só com ok, antes do deploy.
begin;

alter table tutor.pratica_quizzes add column if not exists ranking_para_alunos boolean not null default false;

commit;
