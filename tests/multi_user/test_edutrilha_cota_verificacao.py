"""Bloqueio da cota: barra só por limite; qualquer erro de medição deixa o turno passar."""

from __future__ import annotations

import pytest
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401

from deeptutor.edutrilha.cota import config as cfgmod
from deeptutor.edutrilha.cota import verificacao as v
from deeptutor.edutrilha.cota.config import interpretar

POLITICA = {"guiada": True}


@pytest.fixture(autouse=True)
def _limpa():
    cfgmod._cache.clear()
    yield
    cfgmod._cache.clear()


def _liga(monkeypatch, **kw):
    cfg = interpretar({"ativa": True, "perfis": {"padrao": {"janela_uu": 100, "semana_uu": 1000}}, **kw})
    monkeypatch.setattr(cfgmod, "carregar", lambda *a, **k: cfg)
    return cfg


class _Conta:
    id = "u1"
    is_admin = False


def _como_professor(monkeypatch):
    import deeptutor.multi_user.context as ctx

    monkeypatch.setattr(ctx, "get_current_user", lambda: _Conta())


def test_cota_e_sempre_ligada_por_padrao():
    assert cfgmod.Config().ativa is True


def test_conta_sem_politica_guiada_nao_tem_cota(monkeypatch):
    monkeypatch.setattr(v, "avaliar", lambda *a, **k: pytest.fail("não devia avaliar"))
    v.verificar_turno(None, {})
    v.verificar_turno({"guiada": False}, {})


def test_bloqueio_vira_permission_error_com_texto_amigavel(monkeypatch):
    _como_professor(monkeypatch)
    monkeypatch.setattr(v, "avaliar", lambda *a, **k: (_ for _ in ()).throw(v.Bloqueio("limite!")))
    with pytest.raises(PermissionError, match="limite!"):
        v.verificar_turno(POLITICA, {})


@pytest.mark.parametrize("erro", [OSError("disco"), ValueError("x"), KeyError("k"), RuntimeError("r"), ZeroDivisionError()])
def test_qualquer_outro_erro_deixa_passar(monkeypatch, erro):
    _como_professor(monkeypatch)
    monkeypatch.setattr(v, "avaliar", lambda *a, **k: (_ for _ in ()).throw(erro))
    v.verificar_turno(POLITICA, {"content": "oi"})  # não levanta


def test_erro_ao_achar_a_conta_deixa_passar(monkeypatch):
    import deeptutor.multi_user.context as ctx

    monkeypatch.setattr(ctx, "get_current_user", lambda: (_ for _ in ()).throw(RuntimeError("sem conta")))
    v.verificar_turno(POLITICA, {})


def test_admin_nunca_bloqueia(monkeypatch):
    import deeptutor.multi_user.context as ctx

    class Admin(_Conta):
        is_admin = True

    monkeypatch.setattr(ctx, "get_current_user", lambda: Admin())
    monkeypatch.setattr(v, "avaliar", lambda *a, **k: (_ for _ in ()).throw(v.Bloqueio("x")))
    v.verificar_turno(POLITICA, {})


def test_avaliar_abre_a_janela_e_bloqueia_no_limite(monkeypatch, tmp_path):
    _liga(monkeypatch)
    guardado: dict = {}
    monkeypatch.setattr(v.estado_mod, "ler", lambda uid, **k: dict(guardado))
    monkeypatch.setattr(v.estado_mod, "abrir_janela", lambda uid, agora, **k: guardado.update(janela_inicio=agora) or dict(guardado))
    uso = {"valor": (0.0, 0.0)}
    monkeypatch.setattr(v, "_uso", lambda conta, agora, cfg: uso["valor"])
    v.avaliar("u1", "DOCENTE", {"content": "oi"}, agora=1_000_000.0)  # abre a janela e passa
    assert guardado["janela_inicio"] == 1_000_000.0
    uso["valor"] = (100.0, 100.0)
    with pytest.raises(v.Bloqueio, match="limite"):
        v.avaliar("u1", "DOCENTE", {"content": "oi"}, agora=1_000_100.0)


def test_mensagem_gigante_e_recusada_com_orientacao(monkeypatch):
    _liga(monkeypatch, por_mensagem_max_uu=10)
    monkeypatch.setattr(v.estado_mod, "ler", lambda uid, **k: {"janela_inicio": 1_000_000.0})
    monkeypatch.setattr(v, "_uso", lambda *a: (0.0, 0.0))
    with pytest.raises(v.Bloqueio, match="grande"):
        v.avaliar("u1", None, {"content": "x" * 400}, agora=1_000_010.0)


def test_apply_learning_policy_chama_a_cota_e_sobrevive_a_import_quebrado(monkeypatch):
    import sys

    from deeptutor.multi_user import learning_access as la

    monkeypatch.setattr(la, "current_learning_policy", lambda: {"allowed_capabilities": ["chat"], "guiada": True})
    chamadas = []
    monkeypatch.setattr(v, "verificar_turno", lambda policy, payload: chamadas.append(1))
    la.apply_learning_policy({"capability": "chat"})
    assert chamadas == [1]  # a ligação existe: o teste falha se um sync a apagar

    monkeypatch.setitem(sys.modules, "deeptutor.edutrilha.cota.verificacao", None)  # import quebrado
    assert la.apply_learning_policy({"capability": "chat"})["capability"] == "chat"


def test_uso_le_o_registro_real_e_respeita_a_zeragem(monkeypatch, tmp_path):
    from deeptutor.services.llm import usage_ledger as led

    caminho = tmp_path / "usage.sqlite3"
    monkeypatch.setattr(led, "ledger_path", lambda: caminho)
    chamada = {"call_id": "", "prompt_tokens": 1000, "completion_tokens": 100, "cache_read_input_tokens": 0, "estimated": False}
    agora = 2_000_000.0
    for i, quando in enumerate((agora - 600, agora - 300, agora - 10)):
        led.record_call(caminho, {**chamada, "call_id": f"c{i}"}, started_at=quando)
    cfg = interpretar({"ativa": True, "janela_horas": 5})
    conta = {"janela_inicio": agora - 700}
    por_chamada = 1000 + 100 * 4
    assert v._uso(conta, agora, cfg) == (3 * por_chamada, 3 * por_chamada)
    zerada = {**conta, "zerado_janela_em": agora - 400, "zerado_semana_em": agora - 400}
    assert v._uso(zerada, agora, cfg) == (2 * por_chamada, 2 * por_chamada)  # só o que veio depois da marca


def test_gestor_usa_o_limite_maior_e_o_consumo_registrado_nao_muda(monkeypatch, tmp_path):
    """Spec 20261224-1643: mesmo uso, mesma medida; só o limite do gestor é maior."""
    from deeptutor.services.llm import usage_ledger as led

    caminho = tmp_path / "usage.sqlite3"
    monkeypatch.setattr(led, "ledger_path", lambda: caminho)
    agora = 2_000_000.0
    chamada = {"call_id": "c0", "prompt_tokens": 1000, "completion_tokens": 100, "cache_read_input_tokens": 0, "estimated": False}
    led.record_call(caminho, chamada, started_at=agora - 10)
    cfg = interpretar({"ativa": True, "perfis": {"padrao": {"janela_uu": 7000, "semana_uu": 70000}}})
    monkeypatch.setattr(cfgmod, "carregar", lambda *a, **k: cfg)
    monkeypatch.setattr(v.estado_mod, "ler", lambda uid, **k: {"janela_inicio": agora - 700})
    prof = v.estado_da_conta("u1", "DOCENTE", agora=agora)
    gestor = v.estado_da_conta("u1", "GESTOR_REDE", agora=agora)
    assert v._uso({"janela_inicio": agora - 700}, agora, cfg) == (1400.0, 1400.0)
    assert prof["janela_pct"] == 20  # 1400 de 7000
    assert gestor["janela_pct"] == 0  # 1400 de 800 mil
    assert prof["conversa_longa_tokens"] == gestor["conversa_longa_tokens"] == 20_000.0
