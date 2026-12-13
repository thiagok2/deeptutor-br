-- Pedido ao EduTrilha (13/12/2026): banco de questões do Tutor. Esquema `tutor` já existe (vazio).
GRANT USAGE, CREATE ON SCHEMA tutor TO tutor_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA tutor GRANT ALL ON TABLES TO tutor_app;

-- Sementes: leitura direta, só as colunas necessárias (sem autor e revisor).
GRANT USAGE ON SCHEMA trilhas TO tutor_app;
GRANT SELECT (id, codigo, versao, atual, componente, ano_avaliado, descritor_id, nivel, nivel_cognitivo,
              texto_base, enunciado, alternativas, gabarito, fonte, situacao, origem, demonstracao,
              figura_svg, figura_descricao, nota_pedagogica, deleted_at)
  ON trilhas.itens TO tutor_app;
GRANT SELECT ON trilhas.descritores TO tutor_app;

-- PEI (spec 20261213-1000-pei-do-aluno): leitura direta da tabela, decisão do Thiago.
GRANT USAGE ON SCHEMA pedagogico TO tutor_app;
GRANT SELECT (estudante_id, texto, updated_at, deleted_at) ON pedagogico.peis_do_estudante TO tutor_app;
-- A resolução do nome do aluno e da turma usa pedagogico.estudantes (id, nome, nome_exibicao,
-- usa_nome_social, turma_id, is_active, deleted_at): conceder só essas colunas. NUNCA laudos_do_estudante.
GRANT SELECT (id, nome, nome_exibicao, usa_nome_social, turma_id, is_active, deleted_at) ON pedagogico.estudantes TO tutor_app;
