"""As consultas da Ficha. Uma única definição serve às duas formas de ler:

* ``views`` (produção): ``SELECT`` nas views ``tutor_leitura.*`` mantidas pelo EduTrilha;
* ``cru`` (desenvolvimento, antes das views existirem): a mesma definição como ``WITH``.

O corpo de cada view é o SQL entregue à equipe do EduTrilha (``sql_das_views``).
Sem CPF, telefone, e-mail, laudo ou saúde. Dos grupos de estação, só a quantidade.
"""

from __future__ import annotations

CORPOS: dict[str, str] = {
    "professor_escolas": """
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
WHERE u.deleted_at IS NULL AND u.is_active""",
    "professor_turmas": """
SELECT tp.professor_id, tp.tipo_vinculo,
       t.id AS turma_id, t.nome AS turma_nome, t.etapa, t.ano_escolar,
       t.escola_id, t.demonstracao
FROM pedagogico.turma_professores tp
JOIN pedagogico.turmas t ON t.id = tp.turma_id AND t.deleted_at IS NULL
WHERE tp.deleted_at IS NULL""",
    "turma_faixas": """
SELECT g.turma_id, g.componente, g.faixa, g.nome_da_faixa,
       g.nivel_complexidade, cardinality(g.estudantes_ids) AS quantidade
FROM trilhas.grupos g
WHERE g.deleted_at IS NULL""",
}

COLUNAS_FILTRO = {
    "professor_escolas": "professor_id",
    "professor_turmas": "professor_id",
    "turma_faixas": "turma_id",
}


def sql_das_views(schema: str = "tutor_leitura") -> str:
    """O SQL para a equipe do EduTrilha criar as views de contrato."""
    return "\n\n".join(
        f"CREATE OR REPLACE VIEW {schema}.{nome} AS{corpo};" for nome, corpo in CORPOS.items()
    )


def montar(nome: str, modo: str = "views", schema: str = "tutor_leitura") -> str:
    """``SELECT`` da relação ``nome`` filtrando por ``= ANY(%s)`` (professor ou turmas)."""
    filtro = COLUNAS_FILTRO[nome]
    if modo == "cru":
        return f"WITH {nome} AS ({CORPOS[nome]}) SELECT * FROM {nome} WHERE {filtro} = ANY(%s)"
    return f"SELECT * FROM {schema}.{nome} WHERE {filtro} = ANY(%s)"
