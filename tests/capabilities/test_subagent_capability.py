"""Tests for the subagent capability: binding, activation, tool budget/streaming.

The capability is the connected-agent twin of Obsidian — selecting a
``type: subagent`` KB runs the turn exclusively on ``consult_subagent``. These
tests stub the KB metadata resolver and the backend, so nothing spawns a real
CLI; they verify the wiring (binding, exclusivity, injected spec) and the tool's
authoritative consult-budget + session continuity + event streaming.
"""

from __future__ import annotations

import pytest

from deeptutor.agents._shared.tool_composition import ToolMountFlags, compose_enabled_tools
from deeptutor.capabilities import any_exclusive_capability_active
from deeptutor.capabilities.subagent import (
    SUBAGENT_TOOL_NAMES,
    ConsultSubagentTool,
    SubagentCapability,
    connection_for_turn,
)
from deeptutor.capabilities.subagent import binding as subagent_binding
from deeptutor.core.context import TurnRuntimeContext, UnifiedContext
from deeptutor.runtime.registry.tool_registry import get_tool_registry
from deeptutor.services.subagent.config import BackendConfig
from deeptutor.services.subagent.types import ConsultResult, SubagentEvent


def _bind(monkeypatch, *, kind: str = "claude_code", cwd: str = "", name: str = "myagent") -> None:
    """Make ``resolve_kb_metadata`` report ``name`` as a connected subagent."""
    monkeypatch.setattr(
        "deeptutor.multi_user.knowledge_access.resolve_kb_metadata",
        lambda ref: (
            {"name": ref, "type": "subagent", "agent_kind": kind, "cwd": cwd}
            if ref == name
            else {"name": ref, "type": None}
        ),
    )


# ---- binding & activation ----------------------------------------------------


def test_inactive_without_subagent_kb(monkeypatch) -> None:
    _bind(monkeypatch)
    cap = SubagentCapability()
    ctx = UnifiedContext(user_message="hi", knowledge_bases=["plain-kb"])
    assert cap.is_active(ctx) is False
    assert cap.system_block(ctx, language="en", prompts={}) is None


def test_active_injects_spec_and_min_rounds(monkeypatch) -> None:
    _bind(monkeypatch, kind="codex", cwd="/tmp/proj")
    cap = SubagentCapability()
    ctx = UnifiedContext(user_message="hi", knowledge_bases=["myagent"])
    assert cap.is_active(ctx) is True
    assert tuple(cap.owned_tools) == SUBAGENT_TOOL_NAMES

    block = cap.system_block(ctx, language="en", prompts={})
    assert block is not None and "myagent" in block.content
    # The loop budget floor is lifted so the full consult budget + a finish
    # round always fit.
    assert ctx.runtime.min_loop_rounds >= 2

    spec = cap.augment_kwargs("consult_subagent", {"question": "q"}, ctx)["_subagent"]
    assert spec["kind"] == "codex"
    assert spec["cwd"] == "/tmp/proj"
    assert spec["budget"] >= 1
    assert isinstance(spec["config"], BackendConfig)
    assert spec["state"] == {"count": 0, "session_id": None, "name": "myagent"}
    # Never injected for a non-owned tool.
    assert "_subagent" not in cap.augment_kwargs("rag", {}, ctx)


def test_consult_budget_override_from_runtime_context(monkeypatch) -> None:
    _bind(monkeypatch)
    cap = SubagentCapability()
    # Typed per-turn override from the composer wins over the default.
    ctx = UnifiedContext(
        user_message="hi",
        knowledge_bases=["myagent"],
        runtime=TurnRuntimeContext(subagent_consult_budget=3),
    )
    assert (
        cap.augment_kwargs("consult_subagent", {"question": "q"}, ctx)["_subagent"]["budget"] == 3
    )
    # Out-of-range values are clamped, not trusted.
    ctx_hi = UnifiedContext(
        user_message="hi",
        knowledge_bases=["myagent"],
        runtime=TurnRuntimeContext(subagent_consult_budget=999),
    )
    assert (
        cap.augment_kwargs("consult_subagent", {"question": "q"}, ctx_hi)["_subagent"]["budget"]
        == 12
    )


def test_binding_cached(monkeypatch) -> None:
    calls = {"n": 0}

    def fake(ref):
        calls["n"] += 1
        return {"name": ref, "type": "subagent", "agent_kind": "claude_code", "cwd": ""}

    monkeypatch.setattr("deeptutor.multi_user.knowledge_access.resolve_kb_metadata", fake)
    ctx = UnifiedContext(user_message="hi", knowledge_bases=["a"])
    subagent_binding.connection_for_turn(ctx)
    subagent_binding.connection_for_turn(ctx)
    assert calls["n"] == 1  # second call hits the per-turn cache


# ---- exclusivity -------------------------------------------------------------


def test_exclusive_compose_drops_builtins_but_keeps_coexisting_rag() -> None:
    # Issue #650: the KB built-ins coexist when has_kb is set (a co-selected
    # real KB the capability does not own is searchable and enumerable);
    # other built-ins/toggles stay dropped.
    composed = compose_enabled_tools(
        registry=get_tool_registry(),
        requested_tools=["web_search", "rag"],
        optional_whitelist=["web_search", "rag"],
        mount_flags=ToolMountFlags(has_kb=True, has_exec=True, has_memory=True),
        capability_owned=["consult_subagent"],
        exclusive=True,
    )
    assert set(composed) == {
        "workspace_list",
        "workspace_read",
        "workspace_search",
        "workspace_present",
        "write_note",
        "search_notes",
        "consult_subagent",
        "rag",
        "kb_files",
        "knowledge_frontier",
        "ask_user",
    }


def test_exclusive_compose_pure_subagent_mounts_no_rag() -> None:
    composed = compose_enabled_tools(
        registry=get_tool_registry(),
        requested_tools=["web_search"],
        optional_whitelist=["web_search"],
        mount_flags=ToolMountFlags(has_kb=False),
        capability_owned=["consult_subagent"],
        exclusive=True,
    )
    assert set(composed) == {
        "workspace_list",
        "workspace_read",
        "workspace_search",
        "workspace_present",
        "write_note",
        "search_notes",
        "consult_subagent",
        "ask_user",
    }


def test_registry_flags_subagent_turn_as_exclusive(monkeypatch) -> None:
    _bind(monkeypatch)
    subagent_turn = UnifiedContext(user_message="hi", knowledge_bases=["myagent"])
    plain_turn = UnifiedContext(user_message="hi", knowledge_bases=["plain-kb"])
    assert any_exclusive_capability_active(subagent_turn) is True
    assert any_exclusive_capability_active(plain_turn) is False


def test_owned_kbs_reports_only_agent_ref(monkeypatch) -> None:
    # Issue #650: the agent ref is owned (consulted, not rag'd); a co-selected
    # LlamaIndex KB is not owned, so it keeps its rag surface.
    _bind(monkeypatch)  # only "myagent" resolves as a subagent
    cap = SubagentCapability()
    ctx = UnifiedContext(user_message="hi", knowledge_bases=["myagent", "kb-plain"])
    assert cap.owned_kbs(ctx) == {"myagent"}
    assert subagent_binding.subagent_refs(ctx) == {"myagent"}


# ---- consult tool ------------------------------------------------------------


class _FakeBackend:
    kind = "claude_code"

    def __init__(self) -> None:
        self.calls: list[tuple[str, str | None]] = []
        self.last_images: list[str] | None = None

    async def consult(
        self, question, *, on_event, cwd, session_id, config, images=None, partner_id=None
    ):
        self.calls.append((question, session_id))
        self.last_images = images
        await on_event(SubagentEvent(kind="tool", text="$ ls"))
        await on_event(SubagentEvent(kind="result", text=f"answer:{question}"))
        return ConsultResult(
            final_text=f"answer:{question}",
            session_id="sess-1",
            success=True,
            event_count=2,
        )


def _spec(state: dict, *, budget: int = 2) -> dict:
    return {
        "kind": "claude_code",
        "cwd": "",
        "name": "myagent",
        "budget": budget,
        "config": BackendConfig(),
        "state": state,
    }


@pytest.mark.asyncio
async def test_consult_streams_events_and_threads_session(monkeypatch) -> None:
    backend = _FakeBackend()
    monkeypatch.setattr("deeptutor.services.subagent.get_backend", lambda kind: backend)
    tool = ConsultSubagentTool()
    state: dict = {"count": 0, "session_id": None, "name": "myagent"}
    streamed: list[tuple[str, str, str]] = []

    async def sink(event_type, message, metadata=None):
        streamed.append((event_type, message, (metadata or {}).get("subagent_channel", "")))

    res1 = await tool.execute(question="Q1", _subagent=_spec(state), event_sink=sink)
    assert res1.success is True
    assert "answer:Q1" in res1.content
    assert state["count"] == 1
    assert state["session_id"] == "sess-1"  # captured for continuity
    # Every native event streamed out under the single subagent trace_kind.
    assert all(etype == "subagent_event" for etype, _, _ in streamed)
    channels = {chan for _, _, chan in streamed}
    assert "tool" in channels and "result" in channels

    # Second consult resumes the same backend session.
    await tool.execute(question="Q2", _subagent=_spec(state), event_sink=sink)
    assert backend.calls[1] == ("Q2", "sess-1")


class _FakePartner:
    kind = "partner"

    def __init__(self, rounds):
        self.rounds = rounds

    async def consult(self, question, *, on_event, cwd, session_id, config, images=None, partner_id=None):
        for merge_id, running in self.rounds:
            await on_event(SubagentEvent(kind="text", text=running, meta={"merge_id": merge_id}))
        return ConsultResult(final_text=self.rounds[-1][1], session_id="dt-x", success=True, event_count=3)


@pytest.mark.asyncio
async def test_partner_answer_streams_only_the_long_round(monkeypatch) -> None:
    """Frases curtas de "vou consultar a base" não vão para a resposta; a rodada longa aparece aos poucos."""
    longo = "Resposta do especialista. " * 12  # > 200 caracteres
    rounds = [
        ("text:r1", "Vou conferir a base."),          # curta: fica de fora
        ("text:r2", longo[:150]),                       # ainda abaixo do mínimo
        ("text:r2", longo[:260]),                       # passa do mínimo: começa
        ("text:r2", longo),                             # continua
    ]
    monkeypatch.setattr(
        "deeptutor.services.subagent.partner.PartnerBackend", lambda: _FakePartner(rounds)
    )
    monkeypatch.setattr("deeptutor.edutrilha.cota.especialista.atribuir_ao_professor", lambda *a, **k: 0)
    state: dict = {"count": 0, "session_id": None, "name": "Panda"}
    deltas: list[str] = []

    async def sink(event_type, message, metadata=None):
        if event_type == "answer_delta":
            deltas.append(message)

    spec = {**_spec(state), "kind": "partner", "partner_id": "panda", "name": "Panda", "budget": 1}
    res = await ConsultSubagentTool().execute(question="Q", _subagent=spec, event_sink=sink)
    assert res.success and state["answer"] == longo
    assert "".join(deltas) == longo  # o que apareceu aos poucos é a resposta inteira
    assert len(deltas) == 2          # começou ao passar de 200 caracteres
    assert state["_live"]["text"] == longo


class _FakePartnerComFontes(_FakePartner):
    def __init__(self, rounds, fontes):
        super().__init__(rounds)
        self.fontes = fontes

    async def consult(self, question, *, on_event, cwd, session_id, config, images=None, partner_id=None):
        res = await super().consult(question, on_event=on_event, cwd=cwd, session_id=session_id, config=config)
        res.fontes = list(self.fontes)
        return res


@pytest.mark.asyncio
async def test_partner_fonte_line_is_checked_and_shown_once(monkeypatch) -> None:
    """EduTrilha (spec 20261226-2359): a linha "Fonte:" só aparece no fim, conferida; a resposta sai uma vez só."""
    corpo = "Resposta do especialista.\n" * 12
    texto = corpo + "\nFonte: inventado.md"
    rounds = [("text:r1", texto[:230]), ("text:r1", texto[:len(corpo) + 4]), ("text:r1", texto)]
    monkeypatch.setattr(
        "deeptutor.services.subagent.partner.PartnerBackend",
        lambda: _FakePartnerComFontes(rounds, ["BR-ldb.md", "BR-eca.md", "BR-ldb.md"]),
    )
    monkeypatch.setattr("deeptutor.edutrilha.cota.especialista.atribuir_ao_professor", lambda *a, **k: 0)
    state: dict = {"count": 0, "session_id": None, "name": "Panda"}
    deltas: list[str] = []

    async def sink(event_type, message, metadata=None):
        if event_type == "answer_delta":
            deltas.append(message)

    spec = {**_spec(state), "kind": "partner", "partner_id": "panda", "name": "Panda", "budget": 1}
    res = await ConsultSubagentTool().execute(question="Q", _subagent=spec, event_sink=sink)
    final = corpo.rstrip() + "\n\nFonte: BR-ldb.md, BR-eca.md"
    assert res.success and state["answer"] == final
    assert "inventado.md" not in "".join(deltas)  # a linha do modelo nunca foi para a tela
    assert "".join(deltas).strip() == final.strip()  # a tela tem a resposta inteira, uma vez
    assert state["_live"]["text"] == final  # o override vê igual e não publica de novo


@pytest.mark.asyncio
async def test_consult_budget_is_authoritative(monkeypatch) -> None:
    backend = _FakeBackend()
    monkeypatch.setattr("deeptutor.services.subagent.get_backend", lambda kind: backend)
    tool = ConsultSubagentTool()
    state: dict = {"count": 0, "session_id": None, "name": "myagent"}

    async def sink(*_a, **_k):
        return None

    await tool.execute(question="Q1", _subagent=_spec(state, budget=1), event_sink=sink)
    # Budget of 1 is spent → the second consult is refused without driving the backend.
    refused = await tool.execute(question="Q2", _subagent=_spec(state, budget=1), event_sink=sink)
    assert refused.success is False
    assert "budget" in refused.content.lower()
    assert len(backend.calls) == 1  # backend never invoked the second time


@pytest.mark.asyncio
async def test_consult_without_spec_is_graceful() -> None:
    res = await ConsultSubagentTool().execute(question="hi")
    assert res.success is False and "no subagent" in res.content.lower()


@pytest.mark.asyncio
async def test_session_id_persists_across_turns(monkeypatch, tmp_path) -> None:
    # A backend session id captured in one turn is remembered (keyed by chat
    # session + connection) and resumed by the next turn's augment_kwargs — so
    # the local agent keeps context across DeepTutor's separate messages.
    from deeptutor.services.subagent import sessions as sess

    monkeypatch.setattr(sess, "_path", lambda: tmp_path / "subagent_sessions.json")
    _bind(monkeypatch)  # "myagent" → claude_code
    backend = _FakeBackend()
    monkeypatch.setattr("deeptutor.services.subagent.get_backend", lambda kind: backend)

    cap = SubagentCapability()
    tool = ConsultSubagentTool()

    async def sink(*_a, **_k):
        return None

    # Turn 1: nothing remembered yet → consult creates "sess-1", which persists.
    ctx1 = UnifiedContext(user_message="hi", knowledge_bases=["myagent"], session_id="chatA")
    spec1 = cap.augment_kwargs("consult_subagent", {"question": "Q1"}, ctx1)["_subagent"]
    assert spec1["state"]["session_id"] is None
    await tool.execute(question="Q1", _subagent=spec1, event_sink=sink)
    assert sess.get_session(sess.session_key("chatA", "myagent")) == "sess-1"

    # Turn 2 (fresh context): augment_kwargs seeds the remembered session.
    ctx2 = UnifiedContext(user_message="more", knowledge_bases=["myagent"], session_id="chatA")
    spec2 = cap.augment_kwargs("consult_subagent", {"question": "Q2"}, ctx2)["_subagent"]
    assert spec2["state"]["session_id"] == "sess-1"

    # A different chat session does not inherit the agent session.
    ctx3 = UnifiedContext(user_message="hi", knowledge_bases=["myagent"], session_id="chatB")
    spec3 = cap.augment_kwargs("consult_subagent", {"question": "Q"}, ctx3)["_subagent"]
    assert spec3["state"]["session_id"] is None


def test_group_selection_requires_discussion_and_uses_stable_identity(monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setattr(
        "deeptutor.services.partner_groups.manager.get_partner_group_manager",
        lambda: SimpleNamespace(get_group=lambda _id: SimpleNamespace(name="Study panel")),
    )
    context = UnifiedContext(
        user_message="Original question",
        runtime=TurnRuntimeContext(partner_discussion_group_id="group-1"),
    )
    cap = SubagentCapability()
    assert cap.is_active(context)
    assert "MUST" in cap.system_block(context, language="en", prompts={}).content
    assert cap.finish_instruction(context, "An answer without discussion")
    spec = cap.augment_kwargs("consult_subagent", {}, context)["_subagent"]
    assert spec["kind"] == "partner_group"
    assert spec["partner_id"] == "group-1"
    assert spec["budget"] == 1
    assert spec["original_question"] == "Original question"
    spec["state"]["count"] = 1
    assert not cap.finish_instruction(context, "Synthesis")


def test_partner_selected_directly_without_connection_kb(monkeypatch):
    monkeypatch.setattr(
        "deeptutor.multi_user.partner_access.visible_partner_cards",
        lambda: [{"partner_id": "panda", "name": "Panda"}],
    )
    context = UnifiedContext(
        user_message="Question", runtime=TurnRuntimeContext(consult_partner_id="panda")
    )
    conn = connection_for_turn(context)
    assert conn == {"name": "Panda", "kind": "partner", "partner_id": "panda", "cwd": ""}
    assert SubagentCapability().finish_instruction(context, "Must consult first")


def test_partner_turn_is_closed_and_forwards_message_unchanged(monkeypatch):
    """EduTrilha: com um parceiro, a mensagem segue sem reescrita, sem web, uma consulta."""
    monkeypatch.setattr(
        "deeptutor.multi_user.partner_access.visible_partner_cards",
        lambda: [{"partner_id": "panda", "name": "Panda"}],
    )
    context = UnifiedContext(
        user_message="Registre a oficina de hoje: Oficina 1, turma 9ºA",
        runtime=TurnRuntimeContext(consult_partner_id="panda"),
    )
    cap = SubagentCapability()
    assert cap.coexisting_tools_for(context) == ()
    assert "write_note" in cap.suppressed_tools_for(context)
    spec = cap.augment_kwargs("consult_subagent", {"question": "reescrita"}, context)["_subagent"]
    assert spec["original_question"] == "Registre a oficina de hoje: Oficina 1, turma 9ºA"
    assert spec["budget"] == 1
    text = cap.system_block(context, language="pt", prompts={}).content
    assert "exactly as it came" in text


def test_partner_answer_is_published_verbatim_after_consult(monkeypatch):
    """EduTrilha: a resposta do parceiro é a do turno; o modelo do chat não a reescreve."""
    monkeypatch.setattr(
        "deeptutor.multi_user.partner_access.visible_partner_cards",
        lambda: [{"partner_id": "panda", "name": "Panda"}],
    )
    context = UnifiedContext(
        user_message="Registre a oficina", runtime=TurnRuntimeContext(consult_partner_id="panda")
    )
    cap = SubagentCapability()
    assert cap.buffers_visible_output_for(context)
    assert "workspace_export" in cap.suppressed_tools_for(context)
    # EduTrilha (spec 20261226-1810): com parceiro, o chat não pergunta ao usuário antes de consultá-lo
    assert "ask_user" in cap.suppressed_tools_for(context)
    # antes da consulta não há o que publicar
    assert cap.final_text_override(context, "") is None
    spec = cap.augment_kwargs("consult_subagent", {}, context)["_subagent"]
    spec["state"]["answer"] = "Rascunho do parceiro, **inteiro**."
    assert cap.final_text_override(context, "texto reescrito") == "Rascunho do parceiro, **inteiro**."


def test_partner_receives_the_conversation_context_block(monkeypatch):
    monkeypatch.setattr(
        "deeptutor.multi_user.partner_access.visible_partner_cards",
        lambda: [{"partner_id": "panda", "name": "Panda"}],
    )
    context = UnifiedContext(
        user_message="Monte a oficina",
        runtime=TurnRuntimeContext(consult_partner_id="panda"),
        metadata={"learner_profile_prompt": "Turma 9º A: 12 alunos no Básico"},
    )
    spec = SubagentCapability().augment_kwargs("consult_subagent", {}, context)["_subagent"]
    assert spec["context_block"] == "Turma 9º A: 12 alunos no Básico"
    assert spec["original_question"] == "Monte a oficina"


def test_partner_failure_does_not_improvise(monkeypatch):
    monkeypatch.setattr(
        "deeptutor.multi_user.partner_access.visible_partner_cards",
        lambda: [{"partner_id": "panda", "name": "Panda"}],
    )
    context = UnifiedContext(
        user_message="Q", runtime=TurnRuntimeContext(consult_partner_id="panda")
    )
    cap = SubagentCapability()
    spec = cap.augment_kwargs("consult_subagent", {}, context)["_subagent"]
    spec["state"]["failed"] = True
    text = cap.final_text_override(context, "improviso do chat")
    assert text and "especialista" in text and "improviso" not in text


def test_other_subagents_keep_web_tools(monkeypatch):
    _bind(monkeypatch, kind="claude_code")
    context = UnifiedContext(user_message="Q", knowledge_bases=["myagent"])
    assert SubagentCapability().coexisting_tools_for(context) == ("web_search", "web_fetch")
    assert not SubagentCapability().buffers_visible_output_for(context)
    assert SubagentCapability().final_text_override(context, "x") is None


def test_legacy_partner_kb_is_not_a_subagent_selection(monkeypatch):
    _bind(monkeypatch, kind="partner")
    context = UnifiedContext(user_message="hi", knowledge_bases=["myagent"])
    assert not SubagentCapability().is_active(context)
