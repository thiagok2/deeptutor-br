"""De/para: turma e componente -> parceiro (especialista) que atende o docente.

O docente não escolhe parceiro (spec especialistas, decisão 14): o servidor decide pela turma
selecionada e pelo componente. Só identificadores entram aqui; o navegador nunca manda o parceiro.
Sem par no mapa, ou com mais de um componente em dúvida, devolve ``None`` e o chat segue sem
especialista (começa flexível, spec roteamento 12/12/2026).
"""

from __future__ import annotations

import json
import logging
import re
from functools import lru_cache
from pathlib import Path

from deeptutor.edutrilha.contexto.selecao import Selecao
from deeptutor.edutrilha.ficha.modelos import Ficha, Turma

logger = logging.getLogger(__name__)

_ARQUIVO = Path(__file__).with_name("mapa_parceiros.json")


@lru_cache(maxsize=1)
def _mapa() -> dict[tuple[str, str], str]:
    try:
        bruto = json.loads(_ARQUIVO.read_text(encoding="utf-8"))
        return {
            (str(p["componente"]).upper(), ano_chave(str(p["ano"]))): str(p["parceiro"]).strip()
            for p in bruto.get("parceiros", [])
            if p.get("componente") and p.get("ano") and p.get("parceiro")
        }
    except Exception:
        logger.warning("mapa de parceiros ilegível; docente segue sem especialista", exc_info=True)
        return {}


def ano_chave(ano: str) -> str:
    """"9º ano" e "9" viram "9"; "3ª série" (médio) vira "3S", para não confundir com o 3º ano."""
    texto = (ano or "").strip().lower()
    achado = re.search(r"\d+", texto)
    if not achado:
        return ""
    return f"{achado.group()}S" if "série" in texto or "serie" in texto else achado.group()


def _turma(ficha: Ficha | None, turma_id: str | None) -> Turma | None:
    if ficha is None or not turma_id:
        return None
    return next((t for t in ficha.turmas if t.turma_id == turma_id), None)


def _componente(turma: Turma, selecao: Selecao) -> str | None:
    """O componente da estação escolhida; senão o único componente da turma; senão ``None``."""
    if selecao.componente:
        return selecao.componente.upper()
    componentes = {f.componente.upper() for f in turma.faixas if f.componente}
    return next(iter(componentes)) if len(componentes) == 1 else None


def parceiro_da_selecao(ficha: Ficha | None, selecao: Selecao) -> str | None:
    """Id do parceiro para a turma (e componente) selecionados, ou ``None``."""
    turma = _turma(ficha, selecao.turma_id)
    if turma is None:
        return None
    componente = _componente(turma, selecao)
    if componente is None:
        return None
    return _mapa().get((componente, ano_chave(turma.ano_escolar)))


def todos_os_especialistas() -> list[str]:
    """Ids de todos os especialistas do mapa, na ordem do arquivo (concedidos no login, spec 20261226-1810 D4)."""
    return list(dict.fromkeys(_mapa().values()))


def especialistas_do_componente(componente: str) -> set[str]:
    """Ids dos especialistas de um componente ("LP" ou "MT"), para os quadros do Painel do administrador."""
    return {parceiro for (c, _ano), parceiro in _mapa().items() if c == componente}
