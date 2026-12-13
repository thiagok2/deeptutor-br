-- PEI do aluno para o Tutor (pedido 12, atualizado em 13/12/2026).
-- View FINA, por decisão do Thiago: entrega o texto do PEI dos alunos ativos e quem filtra as seções
-- pedagógicas (deixa de fora "Necessidades", anamnese e o que for desconhecido) é o Tutor
-- (deeptutor/edutrilha/contexto/pei.py). O Tutor só pergunta por alunos da turma selecionada do professor.
-- Papel tutor_app: SELECT só nesta view. Nunca na tabela pedagogico.peis_do_estudante.
CREATE OR REPLACE VIEW tutor_leitura.pei_pedagogico AS
SELECT s.turma_id, p.estudante_id, p.texto, p.updated_at
FROM pedagogico.peis_do_estudante p
JOIN pedagogico.estudantes s ON s.id = p.estudante_id AND s.deleted_at IS NULL AND s.is_active
WHERE p.deleted_at IS NULL;
GRANT SELECT ON tutor_leitura.pei_pedagogico TO tutor_app;
