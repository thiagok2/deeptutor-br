"""Fork: recover a conversation whose saved model no longer exists.

Conversations (and browser drafts) remember a ``profile_id``/``model_id`` pair.
Removing or recreating a model in Settings leaves that pair dangling, and every
later turn failed with "selected profile/model was not found".
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


def _exists(catalog: dict[str, Any], selection: dict[str, Any]) -> bool:
    # Looked up per call, like the turn preparer does, so both validate alike.
    from deeptutor.services.model_selection import apply_llm_selection_to_catalog

    try:
        apply_llm_selection_to_catalog(catalog, selection)
    except ValueError:
        return False
    return True


def replace_stale_llm_selection(
    selection: dict[str, str] | None,
    saved: Any,
) -> dict[str, str] | None:
    """Return *selection*, or a usable replacement when it is left over.

    "Left over" means its profile is gone altogether, or it is the pair this
    conversation had saved. Any other unknown pair is a bad request and is
    returned untouched so the regular validation still rejects it.

    Admins get the active model, which also overwrites the saved preference.
    Other users get ``None`` so the caller pins one of their granted models.
    """
    if not selection:
        return selection

    from deeptutor.multi_user.context import get_current_user
    from deeptutor.multi_user.personal_models import merge_personal_llm_profiles
    from deeptutor.services.config import get_model_catalog_service

    catalog = merge_personal_llm_profiles(get_model_catalog_service().load())
    if _exists(catalog, selection):
        return selection

    service = (catalog.get("services") or {}).get("llm") or {}
    profile_known = any(
        isinstance(profile, dict) and profile.get("id") == selection.get("profile_id")
        for profile in service.get("profiles") or []
    )
    was_saved = isinstance(saved, dict) and all(
        saved.get(key) == selection.get(key) for key in ("profile_id", "model_id")
    )
    if profile_known and not was_saved:
        return selection

    logger.info("Replacing a model selection that no longer exists in the catalog")
    if not get_current_user().is_admin:
        return None
    active = {
        "profile_id": str(service.get("active_profile_id") or ""),
        "model_id": str(service.get("active_model_id") or ""),
    }
    return active if all(active.values()) and _exists(catalog, active) else None
