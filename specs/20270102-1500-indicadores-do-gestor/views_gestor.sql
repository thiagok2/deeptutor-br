-- Views de contrato do PAINEL DO GESTOR (02/01/2027). Ainda NÃO aplicadas: aplicar só com o ok do Thiago.
--   psql -h HOST -p PORTA -U ADMIN -d BANCO -f views_gestor.sql
-- Só totais por escola: nenhuma coluna de estudante ou turma sai daqui.
-- Gerado de deeptutor/edutrilha/painel/aprendizagem.py (CORPOS); test_sql_do_gestor_esta_em_dia falha se divergirem.

CREATE OR REPLACE VIEW tutor_leitura.rede_aprendizagem AS
SELECT r.escola_id, a.componente, a.ano_avaliado, a.ano_letivo, a.rodada, a.nome_da_rodada, a.demonstracao,
       f.ordem AS faixa, f.nome AS nome_da_faixa, count(*) AS alunos
FROM trilhas.resultados r
JOIN trilhas.avaliacoes_diagnosticas a ON a.id = r.avaliacao_id AND a.deleted_at IS NULL
JOIN trilhas.faixas_de_estacao f
  ON f.referencia_id = a.faixas_id AND f.componente = a.componente AND f.ano_avaliado = a.ano_avaliado
 AND r.nivel BETWEEN f.nivel_de AND COALESCE(f.nivel_ate, 99) AND f.deleted_at IS NULL
WHERE r.deleted_at IS NULL AND a.publicada_em IS NOT NULL
GROUP BY r.escola_id, a.componente, a.ano_avaliado, a.ano_letivo, a.rodada, a.nome_da_rodada, a.demonstracao,
         f.ordem, f.nome;

CREATE OR REPLACE VIEW tutor_leitura.escola_metas AS
SELECT o.escola_id, e.nome AS escola_nome, o.etapa, o.edicao, o.ideb, m.edicao AS meta_edicao, m.meta_ideb,
       e.codigo_inep::text AS codigo_inep
FROM (SELECT DISTINCT ON (x.escola_id, x.etapa) x.escola_id, x.etapa, x.edicao, x.ideb
      FROM trilhas.resultados_oficiais x
      WHERE x.deleted_at IS NULL AND x.ideb IS NOT NULL
      ORDER BY x.escola_id, x.etapa, x.edicao DESC) o
JOIN identidade.escolas e ON e.id = o.escola_id AND e.deleted_at IS NULL
JOIN LATERAL (SELECT y.edicao, y.meta_ideb
              FROM trilhas.metas_da_escola y
              WHERE y.escola_id = o.escola_id AND y.etapa = o.etapa AND y.edicao > o.edicao
                AND y.meta_ideb IS NOT NULL AND y.deleted_at IS NULL
              ORDER BY y.edicao LIMIT 1) m ON true;

GRANT SELECT ON tutor_leitura.rede_aprendizagem, tutor_leitura.escola_metas TO tutor_app;
