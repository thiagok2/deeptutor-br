-- Quiz gamificado (spec 20261227-1343, D1): modo jogo no quiz e pontos gravados na resposta.
-- Idempotente. Depende de acompanhamento_ddl.sql (spec 20261227-0954). Local primeiro; produção só com ok.
begin;

alter table tutor.pratica_quizzes    add column if not exists modo_jogo boolean not null default true;
alter table tutor.pratica_tentativas add column if not exists pontos smallint;   -- só no quiz com modo jogo
alter table tutor.pratica_tentativas add column if not exists dificil boolean;   -- era difícil no momento da resposta

commit;
