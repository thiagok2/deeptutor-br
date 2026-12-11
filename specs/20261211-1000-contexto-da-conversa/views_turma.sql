-- Views de contrato da PÁGINA DA TURMA (spec 20261211-1000-contexto-da-conversa, §10, pedido 15).
-- Complementam views_estacao.sql (pedido 14, que já foi aplicado): precisam de `tutor_leitura.estacao_resultados`.
-- NÃO foi executado pelo Tutor; a equipe do EduTrilha revisa e aplica.
--   psql -h HOST -p PORTA -U ADMIN -d BANCO -f views_turma.sql
--
-- Regras de privacidade: do aluno, só o NOME DE EXIBIÇÃO (quem usa nome social aparece só com ele),
-- e só para a tela do professor da turma; nunca CPF, nascimento, matrícula, laudo ou tags de perfil.
-- O arquivo é gerado de deeptutor/edutrilha/contexto/consultas.py (CORPOS_TURMA); o teste
-- test_sql_da_turma_esta_em_dia falha se os dois divergirem.
--
-- Período letivo: vale o ano da turma; senão o da escola SE tiver períodos (hoje a escola "segue a
-- rede" e não tem); senão o da rede da escola; senão a base. Peço à equipe que confirme esta regra.

CREATE OR REPLACE VIEW tutor_leitura.turma_detalhes AS
SELECT t.id AS turma_id, t.nome, t.etapa, t.ano_escolar, t.turno, t.demonstracao,
       t.escola_id, e.nome AS escola_nome, r.nome AS rede_nome
FROM pedagogico.turmas t
JOIN identidade.escolas e ON e.id = t.escola_id AND e.deleted_at IS NULL
LEFT JOIN identidade.redes r ON r.id = e.rede_id AND r.deleted_at IS NULL
WHERE t.deleted_at IS NULL;

CREATE OR REPLACE VIEW tutor_leitura.turma_estudantes AS
SELECT s.turma_id, s.id AS estudante_id,
       CASE WHEN s.usa_nome_social THEN NULLIF(s.nome_exibicao, '')
            ELSE COALESCE(NULLIF(s.nome_exibicao, ''), s.nome) END AS nome,
       s.situacao
FROM pedagogico.estudantes s
WHERE s.deleted_at IS NULL AND s.is_active;

CREATE OR REPLACE VIEW tutor_leitura.estacao_objetivos AS
SELECT g.turma_id, g.componente, g.faixa, f.nome AS nome_da_faixa, a.ano_avaliado,
       n.nivel, n.descricao
FROM trilhas.grupos g
JOIN trilhas.avaliacoes_diagnosticas a ON a.id = g.avaliacao_id AND a.deleted_at IS NULL
JOIN trilhas.faixas_de_estacao f
  ON f.referencia_id = a.faixas_id AND f.componente = g.componente
 AND f.ano_avaliado = a.ano_avaliado AND f.ordem = g.faixa AND f.deleted_at IS NULL
JOIN trilhas.niveis_da_escala n
  ON n.referencia_id = a.escala_id AND n.componente = g.componente
 AND n.ano_avaliado = a.ano_avaliado
 AND n.nivel BETWEEN f.nivel_de AND COALESCE(f.nivel_ate, 99) AND n.deleted_at IS NULL
WHERE g.deleted_at IS NULL AND g.faixa IS NOT NULL;

CREATE OR REPLACE VIEW tutor_leitura.turma_periodos AS
SELECT t.id AS turma_id, al.ano, al.escopo, p.numero, p.rotulo, p.inicio, p.fim
FROM pedagogico.turmas t
JOIN identidade.escolas e ON e.id = t.escola_id AND e.deleted_at IS NULL
JOIN LATERAL (
  SELECT x.id, x.ano, x.escopo
  FROM pedagogico.anos_letivos x
  WHERE x.deleted_at IS NULL
    AND EXISTS (SELECT 1 FROM pedagogico.periodos_letivos q
                WHERE q.ano_letivo_id = x.id AND q.deleted_at IS NULL)
    AND (x.turma_id = t.id OR x.escola_id = t.escola_id
         OR x.rede_id = e.rede_id OR x.escopo = 'BASE')
  ORDER BY CASE WHEN x.turma_id = t.id THEN 0 WHEN x.escola_id = t.escola_id THEN 1
                WHEN x.rede_id = e.rede_id THEN 2 ELSE 3 END,
           x.ano DESC
  LIMIT 1
) al ON true
JOIN pedagogico.periodos_letivos p ON p.ano_letivo_id = al.id AND p.deleted_at IS NULL
WHERE t.deleted_at IS NULL;

GRANT SELECT ON tutor_leitura.turma_detalhes, tutor_leitura.turma_estudantes,
                tutor_leitura.estacao_objetivos, tutor_leitura.turma_periodos TO tutor_app;

-- conferência
-- SET ROLE tutor_app;
-- SELECT count(*) FROM tutor_leitura.turma_estudantes;
-- SELECT count(*) FROM pedagogico.estudantes;   -- deve dar "permission denied"

-- Reverter:
-- DROP VIEW tutor_leitura.turma_detalhes, tutor_leitura.turma_estudantes,
--           tutor_leitura.estacao_objetivos, tutor_leitura.turma_periodos;
