-- Spec 20261227-1700, tarefa 6: turmas de demonstração dos anos leves e de conteúdo, SÓ NO BANCO LOCAL.
-- Uso: psql -d edutrilha -f turmas_demo_local.sql   (idempotente; ids fixos; demonstracao = true)
-- Professor: c94300a9-… (polivalente do 5º Ano D, escola 7979d4f8-…). O seeder oficial do EduTrilha vem depois.
\set ON_ERROR_STOP on
do $$
begin
  if coalesce(host(inet_server_addr()), 'local') not in ('local', '127.0.0.1', '::1') then
    raise exception 'turmas_demo_local.sql só roda no banco local';
  end if;
end $$;

begin;
insert into pedagogico.turmas (id, nome, avaliacao, turno, etapa, escola_id, ano_escolar, demonstracao)
select v.id::uuid, v.nome, '{"escala_max": 10, "media_aprovacao": 6, "permite_decimais": true}'::jsonb, 'Matutino',
       'ENSINO_FUNDAMENTAL', '7979d4f8-5aca-4631-aea4-74ed4df2b8b7'::uuid, v.ano, true
from (values
  ('d1700000-0000-4000-8000-000000000001', '1º Ano Demo', '1º ano'),
  ('d1700000-0000-4000-8000-000000000002', '2º Ano Demo', '2º ano'),
  ('d1700000-0000-4000-8000-000000000003', '3º Ano Demo', '3º ano'),
  ('d1700000-0000-4000-8000-000000000004', '4º Ano Demo', '4º ano'),
  ('d1700000-0000-4000-8000-000000000006', '6º Ano Demo', '6º ano'),
  ('d1700000-0000-4000-8000-000000000007', '7º Ano Demo', '7º ano'),
  ('d1700000-0000-4000-8000-000000000008', '8º Ano Demo', '8º ano')
) as v(id, nome, ano)
on conflict (id) do nothing;

insert into pedagogico.turma_professores (id, turma_id, professor_id, tipo_vinculo)
select ('d1700000-0000-4000-9000-00000000000' || right(t.id::text, 1))::uuid, t.id,
       'c94300a9-4033-40b6-8bac-8aa14f075f4f'::uuid, 'POLIVALENTE'
from pedagogico.turmas t
where t.id::text like 'd1700000-0000-4000-8000-%'
on conflict (id) do nothing;
commit;

select t.turma_nome, t.ano_escolar from tutor_leitura.professor_turmas t
where t.professor_id = 'c94300a9-4033-40b6-8bac-8aa14f075f4f' order by t.ano_escolar;
