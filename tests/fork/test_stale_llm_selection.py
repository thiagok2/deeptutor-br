"""Fork: a conversation must survive its model being removed or recreated."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from deeptutor.services.model_selection.stale_fallback import replace_stale_llm_selection
from deeptutor.services.session.sqlite_store import SQLiteSessionStore
from deeptutor.services.session.turn_runtime import TurnRuntimeManager

ACTIVE = {"profile_id": "p-new", "model_id": "m-new"}
GONE = {"profile_id": "p-old", "model_id": "m-old"}


def _catalog() -> dict:
    return {
        "version": 1,
        "services": {
            "llm": {
                "active_profile_id": "p-new",
                "active_model_id": "m-new",
                "profiles": [
                    {
                        "id": "p-new",
                        "name": "OpenAI",
                        "binding": "openai",
                        "base_url": "https://api.openai.com/v1",
                        "api_key": "sk-test",
                        "models": [{"id": "m-new", "name": "New", "model": "gpt-4o-mini"}],
                    }
                ],
            }
        },
    }


@pytest.fixture(autouse=True)
def catalog(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "deeptutor.services.config.get_model_catalog_service",
        lambda: SimpleNamespace(load=_catalog),
    )


def test_existing_selection_is_kept() -> None:
    assert replace_stale_llm_selection(ACTIVE, None) == ACTIVE


def test_removed_profile_falls_back_to_the_active_model() -> None:
    assert replace_stale_llm_selection(GONE, None) == ACTIVE


def test_removed_model_saved_in_the_conversation_falls_back() -> None:
    stale = {"profile_id": "p-new", "model_id": "m-removed"}
    assert replace_stale_llm_selection(stale, stale) == ACTIVE


def test_unknown_model_that_was_never_saved_is_still_rejected_later() -> None:
    bad = {"profile_id": "p-new", "model_id": "m-removed"}
    assert replace_stale_llm_selection(bad, None) == bad


def test_ordinary_user_is_left_for_grant_pinning(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "deeptutor.multi_user.context.get_current_user",
        lambda: SimpleNamespace(id="u_1", is_admin=False),
    )
    monkeypatch.setattr(
        "deeptutor.multi_user.personal_models.merge_personal_llm_profiles",
        lambda catalog: catalog,
    )
    assert replace_stale_llm_selection(GONE, GONE) is None


@pytest.mark.asyncio
async def test_old_conversation_runs_and_its_preference_is_repaired(tmp_path) -> None:
    store = SQLiteSessionStore(tmp_path / "chat_history.db")
    runtime = TurnRuntimeManager(store)
    session = await store.create_session("old chat")
    await store.update_session_preferences(session["id"], {"llm_selection": GONE})

    _, turn = await runtime.start_turn(
        {
            "type": "start_turn",
            "content": "oi",
            "session_id": session["id"],
            "capability": None,
            "tools": [],
            "knowledge_bases": [],
            "attachments": [],
            "language": "pt",
            "config": {},
            "llm_selection": GONE,
        }
    )

    detail = await store.get_session_with_messages(session["id"])
    assert detail["preferences"]["llm_selection"] == ACTIVE
    await runtime.cancel_turn(turn["id"])
