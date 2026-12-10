# Pedido à equipe do EduTrilha: acesso do Tutor ao banco

> Rascunho de 10/12/2026 para o Thiago encaminhar. O SQL abaixo é **proposta**: foi escrito contra as colunas reais do banco (consulta somente leitura), mas **não foi executado**. Cabe à equipe do EduTrilha revisar, ajustar e aplicar como migração.

## Contexto

O EduTrilha Tutor (assistente do professor) precisa **ler** dados escolares do
professor logado e **gravar** seus próprios dados (cota de uso, auditoria) no
mesmo Postgres. Decisão do Thiago (10/12/2026): acesso direto ao banco, em vez
de uma API. Em troca, pedimos que o contato seja por um **contrato estreito**,
para o EduTrilha poder mudar suas tabelas sem quebrar o Tutor.

## O que pedimos

1. **Papel `tutor_app`** (login, sem superusuário, sem `CREATEDB`/`CREATEROLE`), com TLS obrigatório. A credencial de superusuário que existe hoje no `.env` de desenvolvimento **não** deve ser usada pelo Tutor em produção.
2. **Esquema `tutor`**, dono `tutor_app`. As migrações do Alembic do EduTrilha devem **ignorar** esse esquema (`include_object`/`include_schemas`); as migrações do Tutor ficam no repositório do Tutor, com tabela de versão própria (`tutor.alembic_version`).
3. **Esquema `tutor_leitura`** com **views de contrato**, só leitura, mantidas pelo EduTrilha. O papel `tutor_app` **não** tem acesso às tabelas cruas.
4. **Nada em `ia.*`.** O Tutor **não** escreve nem depende das tabelas `ia.*` (agentes, gateways, cotas, execuções): elas podem mudar sem aviso. Tudo do Tutor (cota, uso, auditoria) fica no esquema `tutor`. Se a rede quiser enxergar o uso do Tutor, o EduTrilha cria **uma view sua** em cima de `tutor.uso_resumo`, quando e como quiser.
5. Decisões de dados: **formação** do professor (campo novo ou usar `cargo`/`especialidade`/`tags`), e a ligação **habilidade ↔ faixa de estação**.

## Rascunho do SQL

```sql
-- 1) papel e esquemas
CREATE ROLE tutor_app LOGIN PASSWORD '<definir fora do repositório>' NOSUPERUSER NOCREATEDB NOCREATEROLE;
CREATE SCHEMA tutor AUTHORIZATION tutor_app;
CREATE SCHEMA tutor_leitura;
GRANT USAGE ON SCHEMA tutor_leitura TO tutor_app;

-- 2) views de contrato (só o necessário; sem CPF, telefone, e-mail, laudo, saúde)

-- professor, escolas ativas e função em cada uma
CREATE VIEW tutor_leitura.professor_escolas AS
SELECT u.id            AS professor_id,
       u.cargo, u.especialidade, u.tags,
       u.demonstracao,
       v.funcao,
       e.id            AS escola_id,
       e.nome          AS escola_nome,
       e.codigo_inep,
       e.rede_id
FROM identidade.users u
JOIN identidade.vinculos_escola v
  ON v.user_id = u.id AND v.deleted_at IS NULL
 AND (v.fim IS NULL OR v.fim >= current_date)
JOIN identidade.escolas e ON e.id = v.escola_id AND e.deleted_at IS NULL
WHERE u.deleted_at IS NULL AND u.is_active;

-- turmas do professor
CREATE VIEW tutor_leitura.professor_turmas AS
SELECT tp.professor_id, tp.tipo_vinculo,
       t.id AS turma_id, t.nome AS turma_nome, t.etapa, t.ano_escolar,
       t.escola_id, t.demonstracao
FROM pedagogico.turma_professores tp
JOIN pedagogico.turmas t ON t.id = tp.turma_id AND t.deleted_at IS NULL
WHERE tp.deleted_at IS NULL;

-- alunos por faixa (só identificadores)
CREATE VIEW tutor_leitura.turma_faixas AS
SELECT g.turma_id, g.componente, g.faixa, g.nome_da_faixa,
       g.nivel_complexidade, cardinality(g.estudantes_ids) AS quantidade,
       g.estudantes_ids
FROM trilhas.grupos g
WHERE g.deleted_at IS NULL;

-- referência das faixas (deduplicada)
CREATE VIEW tutor_leitura.faixas_de_estacao AS
SELECT DISTINCT componente, ano_avaliado, ordem, nome, nivel_de, nivel_ate
FROM trilhas.faixas_de_estacao WHERE deleted_at IS NULL;

-- nomes dos alunos: SÓ para a máscara e a tela do Tutor; nunca vão à IA.
-- A definir pela equipe: apenas id e nome (ou nome social), sem laudo, saúde ou CPF.
-- CREATE VIEW tutor_leitura.alunos_da_turma AS ...

GRANT SELECT ON ALL TABLES IN SCHEMA tutor_leitura TO tutor_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA tutor_leitura GRANT SELECT ON TABLES TO tutor_app;

-- 3) o Tutor não usa o esquema ia: tudo dele vive em tutor.* (criado e migrado pelo Tutor)
```

Observações para quem revisar:

- `trilhas.faixas_de_estacao` tem linhas **repetidas** no 9º ano (daí o `DISTINCT`); vale entender se são duas referências.
- Há registros com `demonstracao = true`; as views mantêm a marca para o Tutor não tratar demonstração como dado real.
- `trilhas.grupos` mistura rodada atual e histórico? Se houver histórico, a view deve filtrar a rodada vigente (confirmar com o dono do módulo Trilhas).
- O Tutor sempre consulta **filtrando por `professor_id`** na aplicação, e o papel só enxerga as views.

## O que o Tutor entrega do lado dele

Esquema `tutor` com as tabelas de cota (configuração, estado, zeragens, resumo de uso, auditoria) e cópia da ficha; leitura só das views acima; máscara de dados pessoais antes de qualquer envio à IA; reserva em JSON se o banco ficar indisponível. Detalhes em `specs/20261210-1130-cota-de-uso/` e `specs/20261210-1200-ficha-do-professor/`.

## Perguntas ao EduTrilha

1. Quem mantém o servidor do banco, o TLS e a cópia de segurança?
2. Formação do professor: campo novo ou `cargo`/`especialidade`/`tags`?
3. Ligação habilidade ↔ faixa de estação: onde está?
4. Estações: só a rodada atual ou também o histórico?
5. Quais colunas de `pedagogico.estudantes` podem ir na view dos nomes (para a máscara)?
