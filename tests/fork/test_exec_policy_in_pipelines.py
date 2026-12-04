"""Fork guard: question/research pipelines must honour the exec *policy*.

Upstream mounts ``exec`` there on ``exec_capability_available()`` alone, which
only says "a sandbox backend is configured". Under APPLICATION isolation (no
real OS jail) exec is admin-only, so a non-admin must NOT get it even though a
backend exists. ``run()`` therefore computes ``exec_allowed_for_user()`` once and
the sync mount code reads that result. If an upstream merge drops this, these
tests fail.
"""

from __future__ import annotations

import pytest

from deeptutor.agents.question import pipeline as question_pipeline
from deeptutor.agents.research import pipeline as research_pipeline

MODULES = [question_pipeline, research_pipeline]


@pytest.mark.parametrize("module", MODULES, ids=["question", "research"])
def test_policy_denial_wins_over_a_configured_backend(module, monkeypatch):
    monkeypatch.setattr(module, "exec_capability_available", lambda *a, **k: True)
    assert module._exec_mounted(False) is False


@pytest.mark.parametrize("module", MODULES, ids=["question", "research"])
def test_policy_allowance_mounts_exec(module, monkeypatch):
    monkeypatch.setattr(module, "exec_capability_available", lambda *a, **k: False)
    assert module._exec_mounted(True) is True


@pytest.mark.parametrize("module", MODULES, ids=["question", "research"])
def test_unevaluated_policy_falls_back_to_capability_check(module, monkeypatch):
    monkeypatch.setattr(module, "exec_capability_available", lambda *a, **k: True)
    assert module._exec_mounted(None) is True
    monkeypatch.setattr(module, "exec_capability_available", lambda *a, **k: False)
    assert module._exec_mounted(None) is False


@pytest.mark.parametrize(
    "path",
    ["deeptutor/agents/question/pipeline.py", "deeptutor/agents/research/pipeline.py"],
)
def test_run_computes_the_policy_before_mounting(path):
    """``run()`` must await exec_allowed_for_user(); a bare capability check is the bug."""
    from pathlib import Path

    src = (Path(__file__).resolve().parents[2] / path).read_text(encoding="utf-8")
    assert "self._exec_enabled = await exec_allowed_for_user()" in src
