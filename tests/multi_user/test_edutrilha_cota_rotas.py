"""Rotas da conta guiada: classificar é recomendado, mas rota nova nunca quebra a atualização."""

from __future__ import annotations

import glob
import json
from pathlib import Path

import pytest

from deeptutor.edutrilha.cota import rotas
from deeptutor.edutrilha.cota.rotas import GASTAM, MEDIDAS

LIVRES = set(json.loads((Path(__file__).parent / "cota_rotas_classificadas.json").read_text("utf-8"))["livres"])


def _rotas_da_conta_guiada(monkeypatch) -> set[str]:
    from deeptutor.api.main import _router_loader
    from deeptutor.api.routers import auth
    from deeptutor.multi_user import learning_access as la

    from deeptutor.edutrilha.politica_docente import POLITICA_DOCENTE

    monkeypatch.setattr(la, "current_learning_policy", lambda: POLITICA_DOCENTE)
    achadas = set()
    for arquivo in glob.glob("deeptutor/modules/manifests/*.json"):
        for r in json.load(open(arquivo, encoding="utf-8"))["routes"]:
            prefixo = r["options"].get("prefix", "")
            for rt in _router_loader.records[r["reference"]].routes:
                for metodo in getattr(rt, "methods", None) or []:
                    caminho = prefixo + rt.path
                    if auth._learning_surface_for_path(caminho, metodo, route_path=caminho) == "chat":
                        achadas.add(f"{metodo} {caminho}")
    return achadas


def test_rotas_novas_da_conta_guiada_so_geram_aviso(monkeypatch):
    """Rota nova do upstream NÃO quebra o teste nem o sync: vira aviso e segue livre (deixar usar)."""
    import warnings

    achadas = _rotas_da_conta_guiada(monkeypatch)
    classificadas = LIVRES | {f"{m} {p}" for m, p in GASTAM | MEDIDAS}
    novas = sorted(achadas - classificadas)
    sumidas = sorted({f"{m} {p}" for m, p in GASTAM | MEDIDAS} - achadas)
    if novas:
        warnings.warn(
            "Rota nova alcançável pela conta guiada (hoje livre, sem cota). Se ela chama o modelo, ponha em "
            f"GASTAM ou MEDIDAS em edutrilha/cota/rotas.py; senão, no JSON de rotas livres: {novas}",
            stacklevel=1,
        )
    if sumidas:
        warnings.warn(f"Rota classificada que não existe mais (ajuste rotas.py): {sumidas}", stacklevel=1)


def test_rota_que_gasta_passa_pela_cota_e_so_barra_por_limite(monkeypatch):
    chamadas = []
    monkeypatch.setattr(
        "deeptutor.edutrilha.cota.verificacao.verificar_turno", lambda policy, payload: chamadas.append(1)
    )
    monkeypatch.setattr("deeptutor.multi_user.learning_access.current_learning_policy", lambda: {"guiada": True})
    rotas.verificar_rota("POST", "/api/notebooks/actions/add-record")
    assert chamadas == [1]
    rotas.verificar_rota("GET", "/api/sessions")  # rota livre: nem consulta a cota
    rotas.verificar_rota("GET", None)
    assert chamadas == [1]


def test_rota_que_gasta_com_limite_estourado_recusa_e_com_erro_deixa_passar(monkeypatch):
    monkeypatch.setattr("deeptutor.multi_user.learning_access.current_learning_policy", lambda: {"guiada": True})

    def estoura(policy, payload):
        raise PermissionError("limite")

    monkeypatch.setattr("deeptutor.edutrilha.cota.verificacao.verificar_turno", estoura)
    with pytest.raises(PermissionError):
        rotas.verificar_rota("POST", "/api/mastery-paths/topics/draft")

    def quebra(policy, payload):
        raise OSError("disco")

    monkeypatch.setattr("deeptutor.edutrilha.cota.verificacao.verificar_turno", quebra)
    rotas.verificar_rota("POST", "/api/mastery-paths/topics/draft")  # não levanta
