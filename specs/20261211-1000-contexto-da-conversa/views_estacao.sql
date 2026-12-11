-- Views de contrato para o contexto da conversa (spec 20261211-1000-contexto-da-conversa, pedido 14).
-- Complementam views_tutor_leitura.sql (pedidos 1 e 2): o papel tutor_app e o esquema
-- tutor_leitura já devem existir. NÃO foi executado pelo Tutor; a equipe do EduTrilha revisa e aplica.
--   psql -h HOST -p PORTA -U ADMIN -d BANCO -f views_estacao.sql
--
-- Regra: sem nome, CPF, matrícula, e-mail ou dado de saúde. O aluno é só `estudante_id`
-- (o Tutor troca por um código antes de falar com o modelo). Os nomes ficam no pedido 6.

-- 1) alunos de cada estação, com a avaliação do grupo e o resultado de cada um.
--    Uma linha por (grupo de estação, aluno). Aluno sem resultado vem com campos nulos.
CREATE OR REPLACE VIEW tutor_leitura.estacao_resultados AS
SELECT g.turma_id, g.componente, g.faixa, g.nome_da_faixa, g.nivel_complexidade,
       g.avaliacao_id, a.rodada, a.nome_da_rodada, a.ano_avaliado, a.publicada_em, a.demonstracao,
       x.estudante_id,
       r.nivel, r.proficiencia, r.acertos, r.itens_validos,
       r.acertos_por_nivel, r.acertos_por_descritor, r.calculado_em
FROM trilhas.grupos g
JOIN trilhas.avaliacoes_diagnosticas a ON a.id = g.avaliacao_id AND a.deleted_at IS NULL
CROSS JOIN LATERAL unnest(g.estudantes_ids) AS x(estudante_id)
LEFT JOIN trilhas.resultados r
  ON r.avaliacao_id = g.avaliacao_id AND r.estudante_id = x.estudante_id AND r.deleted_at IS NULL
WHERE g.deleted_at IS NULL;

-- 2) texto dos descritores (para dizer "D15: Inferir o sentido de uma palavra", não só o código)
CREATE OR REPLACE VIEW tutor_leitura.descritores AS
SELECT d.componente, d.ano_avaliado, d.codigo, d.tema, d.eixo_cognitivo, d.descricao
FROM trilhas.descritores d
WHERE d.deleted_at IS NULL;

-- 3) permissões (o papel já lê o esquema; garante as views novas)
GRANT SELECT ON tutor_leitura.estacao_resultados, tutor_leitura.descritores TO tutor_app;

-- 4) conferência
-- SET ROLE tutor_app;
-- SELECT count(*), count(proficiencia) FROM tutor_leitura.estacao_resultados;
-- SELECT count(*) FROM trilhas.resultados;   -- deve dar "permission denied"

-- Reverter:
-- DROP VIEW tutor_leitura.estacao_resultados, tutor_leitura.descritores;
