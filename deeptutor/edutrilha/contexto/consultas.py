"""Consultas da avaliação por estação (pedido 14). Mesma ideia da Ficha: uma definição, duas formas de ler.

O corpo de cada view é o SQL entregue à equipe do EduTrilha (``views_estacao.sql``); um teste
falha se o arquivo e este módulo divergirem. Sem nome, CPF, matrícula, e-mail ou dado de saúde.
"""

from __future__ import annotations

CORPOS: dict[str, str] = {
    "estacao_resultados": """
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
WHERE g.deleted_at IS NULL""",
    "descritores": """
SELECT d.componente, d.ano_avaliado, d.codigo, d.tema, d.eixo_cognitivo, d.descricao
FROM trilhas.descritores d
WHERE d.deleted_at IS NULL""",
}

# Pedido 15 (página da turma): `views_turma.sql`. Nome social: quem usa só aparece com ele.
CORPOS_TURMA: dict[str, str] = {
    "turma_detalhes": """
SELECT t.id AS turma_id, t.nome, t.etapa, t.ano_escolar, t.turno, t.demonstracao,
       t.escola_id, e.nome AS escola_nome, r.nome AS rede_nome
FROM pedagogico.turmas t
JOIN identidade.escolas e ON e.id = t.escola_id AND e.deleted_at IS NULL
LEFT JOIN identidade.redes r ON r.id = e.rede_id AND r.deleted_at IS NULL
WHERE t.deleted_at IS NULL""",
    "turma_estudantes": """
SELECT s.turma_id, s.id AS estudante_id,
       CASE WHEN s.usa_nome_social THEN NULLIF(s.nome_exibicao, '')
            ELSE COALESCE(NULLIF(s.nome_exibicao, ''), s.nome) END AS nome,
       s.situacao
FROM pedagogico.estudantes s
WHERE s.deleted_at IS NULL AND s.is_active""",
    "estacao_objetivos": """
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
WHERE g.deleted_at IS NULL AND g.faixa IS NOT NULL""",
    "turma_periodos": """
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
WHERE t.deleted_at IS NULL""",
}

# PEI do aluno (spec 20261213-1000-pei-do-aluno, `views_pei.sql`). Fina por escolha do Thiago (13/12/2026):
# entrega o texto do PEI e quem filtra as seções pedagógicas é o Tutor (contexto/pei.py). Só alunos ativos.
CORPOS_PEI: dict[str, str] = {
    "pei_pedagogico": """
SELECT s.turma_id, p.estudante_id, p.texto, p.updated_at
FROM pedagogico.peis_do_estudante p
JOIN pedagogico.estudantes s ON s.id = p.estudante_id AND s.deleted_at IS NULL AND s.is_active
WHERE p.deleted_at IS NULL""",
}

FILTROS = {
    "pei_pedagogico": "turma_id = %s::uuid",
    "estacao_resultados": "turma_id = %s::uuid AND componente = %s AND faixa = %s::int",
    "descritores": "componente = %s AND ano_avaliado = %s",
    "turma_detalhes": "turma_id = %s::uuid",
    "turma_estudantes": "turma_id = %s::uuid",
    "estacao_objetivos": "turma_id = %s::uuid",
    "turma_periodos": "turma_id = %s::uuid",
}
FILTRO_POR_TURMA = "turma_id = %s::uuid"
FILTRO_POR_TURMAS = "turma_id = ANY(%s::uuid[])"
# Alcance do gestor (spec 20261226-1810): as turmas das escolas que ele alcança, pela mesma view da página da turma.
FILTRO_POR_ESCOLAS = "escola_id = ANY(%s::uuid[])"

# Escolas ativas de uma ou mais redes, direto em ``identidade`` (mesma permissão da consulta das redes do gestor,
# pedido 16). Só ids: o nome da escola vem da view ``turma_detalhes``.
ESCOLAS_DAS_REDES = """
SELECT e.id AS escola_id
FROM identidade.escolas e
WHERE e.deleted_at IS NULL AND e.rede_id = ANY(%s::uuid[])"""


def sql_das_views(corpos: dict[str, str], schema: str = "tutor_leitura") -> str:
    return "\n\n".join(f"CREATE OR REPLACE VIEW {schema}.{n} AS{c};" for n, c in corpos.items())


def redes_com_turma(modo: str = "views", schema: str = "tutor_leitura") -> str:
    """Redes ativas com pelo menos uma turma, com o número de escolas e turmas (spec 20261226-1810, D9).

    As turmas vêm da view ``turma_detalhes`` (como o alcance); escolas e redes, de ``identidade`` (pedido 16).
    """
    fonte = f"({CORPOS_TURMA['turma_detalhes']})" if modo == "cru" else f"{schema}.turma_detalhes"
    return f"""SELECT r.id AS rede_id, r.nome AS rede_nome, r.uf, r.municipio, r.esfera::text AS esfera,
       count(DISTINCT t.escola_id) AS escolas, count(*) AS turmas
FROM {fonte} t
JOIN identidade.escolas e ON e.id = t.escola_id AND e.deleted_at IS NULL
JOIN identidade.redes r ON r.id = e.rede_id AND r.deleted_at IS NULL AND r.ativa
GROUP BY r.id, r.nome, r.uf, r.municipio, r.esfera
ORDER BY r.nome"""


def montar(
    nome: str,
    modo: str = "views",
    schema: str = "tutor_leitura",
    *,
    por_turma: bool = False,
    por_turmas: bool = False,
    por_escolas: bool = False,
) -> str:
    filtro = (
        FILTRO_POR_ESCOLAS if por_escolas
        else FILTRO_POR_TURMAS if por_turmas
        else FILTRO_POR_TURMA if por_turma
        else FILTROS[nome]
    )
    corpo = {**CORPOS, **CORPOS_TURMA, **CORPOS_PEI}[nome]
    if modo == "cru":
        return f"WITH {nome} AS ({corpo}) SELECT * FROM {nome} WHERE {filtro}"
    return f"SELECT * FROM {schema}.{nome} WHERE {filtro}"
