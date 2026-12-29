"""Inventário de rotas (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D10, reforço de sync).

Se este teste falhar depois de um sync com o upstream, há rota nova (ou sumida) no Caderno, nos cadernos ou na leitura:
classifique-a em ``deeptutor/edutrilha/ferramentas/inventario.py`` (``ia`` ou ``sem_ia``) antes de publicar. Uma rota
``ia`` nova precisa ser fechada ao professor ou medida pela cota.
"""

from __future__ import annotations

from importlib import import_module
import json
from pathlib import Path

import pytest

from deeptutor.edutrilha.ferramentas import inventario


def _rotas_registradas(referencia: str) -> set[tuple[str, str]]:
    modulo, nome = referencia.split(":")
    router = getattr(import_module(modulo), nome)
    return {(metodo, rota.path) for rota in router.routes for metodo in (getattr(rota, "methods", None) or ())}


@pytest.mark.parametrize("referencia", sorted(inventario.ROUTERS))
def test_toda_rota_do_upstream_esta_classificada(referencia):
    _, lista = inventario.ROUTERS[referencia]
    registradas = _rotas_registradas(referencia)
    novas = registradas - set(lista)
    sumidas = set(lista) - registradas
    assert not novas, f"rotas novas sem classificação em inventario.py: {sorted(novas)}"
    assert not sumidas, f"rotas que não existem mais (tirar de inventario.py): {sorted(sumidas)}"


@pytest.mark.parametrize("referencia", sorted(inventario.ROUTERS))
def test_prefixo_confere_com_o_manifesto(referencia):
    prefixos = {}
    for arquivo in Path("deeptutor/modules/manifests").glob("*.json"):
        for rota in json.loads(arquivo.read_text(encoding="utf-8")).get("routes", []):
            prefixos[rota["reference"]] = rota.get("options", {}).get("prefix", "")
    assert prefixos[referencia] == inventario.ROUTERS[referencia][0]


def test_so_ia_ou_sem_ia():
    for _, lista in inventario.ROUTERS.values():
        assert set(lista.values()) <= {inventario.IA, inventario.SEM_IA}
