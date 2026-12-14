-- Libera o usuário tutor_app de uma vez, para o Tutor não depender de pedido novo a cada tela.
-- Execute UMA vez, com o dono/admin do banco do EduTrilha, em CADA banco a que o Tutor se conecta
-- (desenvolvimento e produção). Idempotente: pode repetir.
--
-- O que faz:
--   * leitura (SELECT) em tudo de identidade, pedagogico, trilhas e tutor_leitura, inclusive tabelas FUTURAS;
--   * escrita completa só no esquema tutor (banco de questões, cadernos e o que vier), inclusive criar tabelas;
--   * nada de escrita nos esquemas do EduTrilha.
-- A proteção de dado pessoal (CPF, nascimento, laudo, saúde) continua no código do Tutor: nada disso vai ao modelo.

-- 1) Entrar nos esquemas
GRANT USAGE ON SCHEMA identidade, pedagogico, trilhas, tutor, tutor_leitura TO tutor_app;

-- 2) Leitura nos esquemas do EduTrilha (hoje: identidade 0/10, pedagogico 0/30, trilhas 6/26 tabelas legíveis)
GRANT SELECT ON ALL TABLES IN SCHEMA identidade, pedagogico, trilhas, tutor_leitura TO tutor_app;

-- 3) Esquema do Tutor: tudo, inclusive criar tabelas e usar sequências
GRANT CREATE ON SCHEMA tutor TO tutor_app;
GRANT ALL ON ALL TABLES IN SCHEMA tutor TO tutor_app;
GRANT ALL ON ALL SEQUENCES IN SCHEMA tutor TO tutor_app;

-- 4) Tabelas FUTURAS: vale para as que cada dono de tabela criar daqui em diante
DO $$
DECLARE dono text; esq text;
BEGIN
  FOR dono, esq IN
    SELECT DISTINCT pg_get_userbyid(c.relowner), n.nspname
    FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname IN ('identidade', 'pedagogico', 'trilhas', 'tutor_leitura') AND c.relkind IN ('r', 'v', 'm', 'p')
  LOOP
    EXECUTE format('ALTER DEFAULT PRIVILEGES FOR ROLE %I IN SCHEMA %I GRANT SELECT ON TABLES TO tutor_app', dono, esq);
  END LOOP;
  FOR dono IN SELECT DISTINCT pg_get_userbyid(c.relowner) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = 'tutor'
  LOOP
    EXECUTE format('ALTER DEFAULT PRIVILEGES FOR ROLE %I IN SCHEMA tutor GRANT ALL ON TABLES TO tutor_app', dono);
    EXECUTE format('ALTER DEFAULT PRIVILEGES FOR ROLE %I IN SCHEMA tutor GRANT ALL ON SEQUENCES TO tutor_app', dono);
  END LOOP;
END $$;

-- 5) Conferência: "sem_select" deve sair 0 em todos os esquemas
SELECT n.nspname AS esquema, count(*) AS tabelas,
       count(*) FILTER (WHERE has_table_privilege('tutor_app', c.oid, 'SELECT')) AS com_select,
       count(*) FILTER (WHERE NOT has_table_privilege('tutor_app', c.oid, 'SELECT')) AS sem_select
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE c.relkind IN ('r', 'v', 'm', 'p') AND n.nspname IN ('identidade', 'pedagogico', 'trilhas', 'tutor', 'tutor_leitura')
GROUP BY 1 ORDER BY 1;

-- Para desfazer a leitura ampla (só se precisar):
-- REVOKE SELECT ON ALL TABLES IN SCHEMA identidade, pedagogico, trilhas FROM tutor_app;
