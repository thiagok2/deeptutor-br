"""Importa as sementes de ``trilhas.itens`` (leitura direta, sem views) para ``tutor.questoes``."""

from __future__ import annotations

from deeptutor.edutrilha.banco_questoes import repositorio
from deeptutor.edutrilha.banco_questoes.modelo import Questao

_SQL = """
select i.id, i.codigo, i.componente, d.codigo, i.nivel, i.nivel_cognitivo, i.texto_base, i.enunciado,
       i.alternativas, i.gabarito, i.nota_pedagogica, i.figura_svg, i.figura_descricao, i.ano_avaliado
from trilhas.itens i join trilhas.descritores d on d.id = i.descritor_id
where i.deleted_at is null and i.atual and i.situacao in ('ATIVO', 'RASCUNHO')
  and i.componente in ('MT', 'LP') and i.ano_avaliado = %s
order by i.codigo
"""


def sementes(ano_avaliado: str = "9º ano") -> list[Questao]:
    with repositorio._cursor() as cur:
        cur.execute(_SQL, (ano_avaliado,))
        linhas = cur.fetchall()
    return [
        Questao(
            id=r[1], origem="EDUTRILHA", item_edutrilha_id=str(r[0]), componente=r[2], descritor_codigo=r[3],
            nivel=r[4], bloom=r[5], texto_base=r[6], enunciado=r[7], alternativas=list(r[8]), gabarito=r[9],
            nota_pedagogica=r[10], figura_svg=r[11], figura_descricao=r[12], ano_avaliado=r[13],
            situacao_revisao="REVISADO_IA",
        )
        for r in linhas
    ]


def importar(ano_avaliado: str = "9º ano") -> dict[str, int]:
    """Idempotente: ids já existentes são mantidos. Devolve contagem de novas e já existentes."""
    todas = sementes(ano_avaliado)
    novas = repositorio.gravar_varias(todas)
    return {"novas": novas, "ja_existiam": len(todas) - novas}
