-- Fale com a equipe (specs/20270102-1410-fale-com-a-equipe). Esquema tutor, Postgres do EduTrilha.
-- Idempotente. Aplicar no banco LOCAL; em produção só com ok do Thiago, antes do deploy.

begin;

create table if not exists tutor.mensagens (
  id bigserial primary key,
  conta text not null,                 -- conta de quem escreveu no Tutor
  nome text not null default '',       -- nome, perfil, rede e escola como estavam no envio
  perfil text not null default '',
  rede_id text not null default '',
  rede_nome text not null default '',
  escola_nome text not null default '',
  tipo text not null check (tipo in ('ERRO', 'SUGESTAO', 'ELOGIO', 'OUTRO')),
  texto text not null check (char_length(texto) between 1 and 2000),
  tela text not null default '',
  versao text not null default '',
  criada_em timestamptz not null default now(),
  resposta text check (char_length(resposta) between 1 and 2000),
  respondida_em timestamptz,
  respondida_por text,                 -- conta do administrador
  resposta_lida_em timestamptz,        -- volta a nulo quando a resposta é corrigida
  arquivada_em timestamptz,
  check ((resposta is null) = (respondida_em is null))
);
create index if not exists mensagens_conta_idx on tutor.mensagens (conta, id desc);

do $$
begin
  if exists (select 1 from pg_roles where rolname = 'tutor_app') then
    grant select, insert, update on tutor.mensagens to tutor_app;
    revoke delete, truncate on tutor.mensagens from tutor_app;  -- o esquema concede por padrão
    grant usage, select on sequence tutor.mensagens_id_seq to tutor_app;
  end if;
end $$;

commit;
