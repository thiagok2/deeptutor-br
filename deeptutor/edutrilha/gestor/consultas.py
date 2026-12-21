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
