"""O gasto do especialista entra na cota de quem perguntou (parceiro roda na base do administrador)."""

from __future__ import annotations

import json
import sqlite3
from types import SimpleNamespace

from deeptutor.edutrilha.cota import especialista
from deeptutor.services.llm import usage_ledger


def _base(caminho, linhas):
    usage_ledger.record_call  # a função existe
    for cid, sessao, inicio in linhas:
        usage_ledger.record_call(
            caminho, {"call_id": cid, "prompt_tokens": 100, "completion_tokens": 10, "total_tokens": 110},
            started_at=inicio, session_id=sessao, turn_id="t", source="chat",
        )


def test_copia_so_as_chamadas_da_sessao_do_parceiro_na_consulta(tmp_path, monkeypatch):
    admin = tmp_path / "admin"
    prof = tmp_path / "prof"
    admin.mkdir(); prof.mkdir()
    sess = "partner:p1:dt-aaa"
    _base(admin / "usage.sqlite3", [
        ("c1", sess, 1000.0), ("c2", sess, 1003.0),            # desta consulta
        ("c3", sess, 900.0),                                    # consulta antiga
        ("c4", "partner:p1:dt-outra", 1001.0),                  # outra sessão
    ])
    monkeypatch.setattr("deeptutor.multi_user.context.get_current_user", lambda: SimpleNamespace(is_admin=False))
    monkeypatch.setattr("deeptutor.multi_user.paths.get_admin_path_service", lambda: SimpleNamespace(get_user_root=lambda: admin))
    monkeypatch.setattr(usage_ledger, "ledger_path", lambda: prof / "usage.sqlite3")
    monkeypatch.setattr(especialista.time, "time", lambda: 1010.0)

    assert especialista.atribuir_ao_professor("p1", "dt-aaa", 999.0) == 2
    assert especialista.atribuir_ao_professor("p1", "dt-aaa", 999.0) == 2  # repetir não duplica
    with sqlite3.connect(prof / "usage.sqlite3") as c:
        ids = sorted(r[0] for r in c.execute("select call_id from llm_calls"))
    assert ids == ["c1", "c2"]


def test_admin_nao_copia_e_erro_nao_levanta(tmp_path, monkeypatch):
    monkeypatch.setattr("deeptutor.multi_user.context.get_current_user", lambda: SimpleNamespace(is_admin=True))
    assert especialista.atribuir_ao_professor("p1", "dt-aaa", 0.0) == 0
    monkeypatch.setattr("deeptutor.multi_user.context.get_current_user", lambda: (_ for _ in ()).throw(RuntimeError("x")))
    assert especialista.atribuir_ao_professor("p1", "dt-aaa", 0.0) == 0
    assert especialista.atribuir_ao_professor("", "", 0.0) == 0
