-- Banco de questões do Tutor (esquema tutor). Executar como tutor_app (ou dono do esquema) no Postgres do EduTrilha.
-- Idempotente. Sem dado de aluno.
create table if not exists tutor.questoes (
  id text primary key,
  origem text not null check (origem in ('EDUTRILHA','TUTOR_VARIANTE','TUTOR_NOVO')),
  semente_id text references tutor.questoes(id),
  item_edutrilha_id uuid,
  componente text not null check (componente in ('MT','LP')),
  ano_avaliado text not null,
  descritor_codigo text not null,
  nivel int, bloom text, texto_base text,
  enunciado text not null,
  alternativas jsonb not null,
  gabarito text not null check (gabarito in ('A','B','C','D','E')),
  nota_pedagogica text, figura_svg text, figura_descricao text,
  situacao_revisao text not null default 'REVISADO_IA'
    check (situacao_revisao in ('IMPORTADO','GERADO_IA','REVISADO_IA','REVISADO_PESSOA','APOSENTADO')),
  revisor_id uuid, revisado_em timestamptz, portao jsonb,
  usos int not null default 0,
  criado_em timestamptz not null default now(),
  atualizado_em timestamptz not null default now(),
  removido_em timestamptz,
  constraint questoes_bloom_ck check (bloom is null or bloom in ('LEMBRAR','ENTENDER','APLICAR','ANALISAR','AVALIAR','CRIAR'))
);
create index if not exists questoes_norte_idx on tutor.questoes (componente, ano_avaliado, descritor_codigo) where removido_em is null;
create index if not exists questoes_semente_idx on tutor.questoes (semente_id);
create unique index if not exists questoes_item_edu_uq on tutor.questoes (item_edutrilha_id) where item_edutrilha_id is not null;
create table if not exists tutor.questoes_usadas (
  questao_id text not null references tutor.questoes(id),
  turma_id uuid not null, estacao text not null, oficina text,
  usado_em timestamptz not null default now(),
  primary key (questao_id, turma_id, estacao)
);
create table if not exists tutor.cadernos (
  id text primary key,
  titulo text not null,
  professor_id uuid not null,
  turma_id uuid,
  componente text check (componente in ('MT','LP')),
  ano_avaliado text,
  criado_em timestamptz not null default now(),
  atualizado_em timestamptz not null default now(),
  removido_em timestamptz
);
create index if not exists cadernos_professor_idx on tutor.cadernos (professor_id) where removido_em is null;
create table if not exists tutor.cadernos_questoes (
  caderno_id text not null references tutor.cadernos(id) on delete cascade,
  questao_id text not null references tutor.questoes(id),
  ordem int not null,
  primary key (caderno_id, questao_id),
  unique (caderno_id, ordem)
);
