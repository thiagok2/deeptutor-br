"""Consulta das redes de cada gestor, direto nas tabelas do EduTrilha (``identidade``), somente leitura.

Sem nome, CPF, e-mail ou telefone: só ``pessoa_id``, função e rede.

A ``GESTOR_REDE`` não tem escola (``ck_vinculo_escopo_da_funcao``); por isso a consulta lê o vínculo
direto, e não passa pela consulta ``professor_escolas`` da Ficha, que exige escola.
"""

from __future__ import annotations

GESTOR_REDES = """
SELECT v.user_id AS pessoa_id, v.funcao,
       r.id AS rede_id, r.nome AS rede_nome, r.esfera::text AS esfera,
       r.uf, r.municipio, r.codigo_ibge, v.escola_id
FROM identidade.vinculos_escola v
JOIN identidade.redes r ON r.id = v.rede_id AND r.deleted_at IS NULL AND r.ativa
WHERE v.deleted_at IS NULL
  AND (v.fim IS NULL OR v.fim >= current_date)
  AND v.funcao IN ('GESTOR_REDE', 'GESTOR_ESCOLAR')
  AND v.user_id = ANY(%s)"""


# Redes pelo id (administrador "como gestor da rede") e pelas escolas (rede do docente, para o parceiro de normas).
# Spec 20261226-1810 (D9, D10). Mesmas colunas de ``GESTOR_REDES``, sem pessoa nem função.
_REDES = """
SELECT DISTINCT '' AS funcao, r.id AS rede_id, r.nome AS rede_nome, r.esfera::text AS esfera,
       r.uf, r.municipio, r.codigo_ibge, '' AS escola_id
FROM identidade.redes r"""
REDES_POR_ID = _REDES + """
WHERE r.deleted_at IS NULL AND r.ativa AND r.id = ANY(%s::uuid[])"""
REDES_DAS_ESCOLAS = _REDES + """
JOIN identidade.escolas e ON e.rede_id = r.id AND e.deleted_at IS NULL
WHERE r.deleted_at IS NULL AND r.ativa AND e.id = ANY(%s::uuid[])"""
