"""A sessão vale enquanto a conta valer.

O upstream confia no token até ele vencer. Com sessão de 7 dias, uma conta
apagada, desativada ou rebaixada precisa perder o acesso na hora.
"""

from __future__ import annotations


def current_role(users: dict[str, dict], username: str, user_id: str) -> str | None:
    """O papel atual da conta, ou ``None`` se a sessão não vale mais."""
    record = users.get(username)
    if not record or record.get("disabled"):
        return None
    stored_id = str(record.get("id") or "")
    if user_id and stored_id and user_id != stored_id:
        return None  # conta apagada e recriada com o mesmo nome
    return str(record.get("role") or "user")
