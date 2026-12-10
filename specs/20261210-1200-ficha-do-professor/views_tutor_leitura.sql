-- Papel e views de contrato para o EduTrilha Tutor (spec 20261210-1200-ficha-do-professor).
-- Aplicar com um usuário que possa criar papéis e esquemas. NÃO foi executado pelo Tutor.
-- A senha vem de variável de ambiente, nunca do arquivo:
--   TUTOR_APP_PASSWORD='uma-senha-forte' psql -h HOST -p PORTA -U ADMIN -d BANCO \
--        -v senha="$TUTOR_APP_PASSWORD" -f views_tutor_leitura.sql
-- O trecho "views" é gerado por deeptutor/edutrilha/ficha/consultas.py (sql_das_views());
-- o teste test_o_arquivo_sql_esta_em_dia falha se os dois divergirem.

-- 1) papel do Tutor: login, sem superusuário, com poucas conexões e prazo de consulta
--    A senha entra pela variável do psql :senha (aspas e escape são do psql).
\if :{?senha}
\else
  \echo 'Faltou -v senha=... (use a variável de ambiente TUTOR_APP_PASSWORD)'
  \quit
\endif
CREATE ROLE tutor_app LOGIN PASSWORD :'senha' NOSUPERUSER NOCREATEDB NOCREATEROLE CONNECTION LIMIT 10;
ALTER ROLE tutor_app SET statement_timeout = '5s';

-- 2) esquemas: o do Tutor (dele, para cota/uso/auditoria) e o de leitura (do EduTrilha)
CREATE SCHEMA IF NOT EXISTS tutor AUTHORIZATION tutor_app;
CREATE SCHEMA IF NOT EXISTS tutor_leitura;
GRANT USAGE ON SCHEMA tutor_leitura TO tutor_app;

-- 3) views de contrato (somente o necessário: sem CPF, telefone, e-mail, laudo, saúde;
--    dos grupos de estação, só a quantidade de alunos, nunca os ids)
CREATE OR REPLACE VIEW tutor_leitura.professor_escolas AS
SELECT u.id AS professor_id,
       COALESCE(NULLIF(u.nome_exibicao, ''), u.nome) AS nome_exibicao,
       u.cargo, u.especialidade, u.demonstracao,
       v.funcao,
       e.id AS escola_id, e.nome AS escola_nome, e.codigo_inep,
       e.rede_id, r.nome AS rede_nome, r.municipio AS rede_municipio
FROM identidade.users u
JOIN identidade.vinculos_escola v
  ON v.user_id = u.id AND v.deleted_at IS NULL
 AND (v.fim IS NULL OR v.fim >= current_date)
JOIN identidade.escolas e ON e.id = v.escola_id AND e.deleted_at IS NULL
LEFT JOIN identidade.redes r ON r.id = e.rede_id AND r.deleted_at IS NULL
WHERE u.deleted_at IS NULL AND u.is_active;

CREATE OR REPLACE VIEW tutor_leitura.professor_turmas AS
SELECT tp.professor_id, tp.tipo_vinculo,
       t.id AS turma_id, t.nome AS turma_nome, t.etapa, t.ano_escolar,
       t.escola_id, t.demonstracao
FROM pedagogico.turma_professores tp
JOIN pedagogico.turmas t ON t.id = tp.turma_id AND t.deleted_at IS NULL
WHERE tp.deleted_at IS NULL;

CREATE OR REPLACE VIEW tutor_leitura.turma_faixas AS
SELECT g.turma_id, g.componente, g.faixa, g.nome_da_faixa,
       g.nivel_complexidade, cardinality(g.estudantes_ids) AS quantidade
FROM trilhas.grupos g
WHERE g.deleted_at IS NULL;

-- 4) permissões: o Tutor só lê as views; nada das tabelas cruas
GRANT SELECT ON ALL TABLES IN SCHEMA tutor_leitura TO tutor_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA tutor_leitura GRANT SELECT ON TABLES TO tutor_app;

-- 5) conferência (deve devolver linhas; o segundo deve dar "permission denied")
-- SET ROLE tutor_app;
-- SELECT count(*) FROM tutor_leitura.professor_escolas;
-- SELECT count(*) FROM identidade.users;

-- Reverter (se precisar):
-- DROP SCHEMA tutor_leitura CASCADE;
-- REASSIGN OWNED BY tutor_app TO postgres; DROP OWNED BY tutor_app; DROP ROLE tutor_app;
