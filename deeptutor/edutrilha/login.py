"""Escolhe quem confere a senha: o EduTrilha (CPF) ou o próprio Tutor."""

from __future__ import annotations

import ipaddress
from typing import Any, Callable

from fastapi import HTTPException

from deeptutor.edutrilha import auth as edutrilha
from deeptutor.edutrilha.throttle import Throttle

local_throttle = Throttle()


def client_origin(request: Any) -> str:
    """Endereço da pessoa, ou vazio quando não dá para saber.

    Atrás do proxy do frontend todos chegam por ``127.0.0.1``; limitar por esse
    endereço travaria a escola inteira. Nesse caso vale o ``X-Forwarded-For``
    posto pelo proxy, e sem ele não há limite por origem.
    """
    client = getattr(request, "client", None)
    peer = getattr(client, "host", "") or ""
    try:
        loopback = ipaddress.ip_address(peer).is_loopback
    except ValueError:
        return ""
    if not loopback:
        return peer
    forwarded = getattr(request, "headers", {}).get("x-forwarded-for", "")
    try:
        address = ipaddress.ip_address(forwarded.split(",")[0].strip())
    except ValueError:
        return ""
    return "" if address.is_loopback else str(address)


async def sign_in(
    identifier: str,
    password: str,
    request: Any,
    *,
    local: Callable[[str, str], Any],
) -> Any:
    """Devolve o ``TokenPayload`` da sessão, ou ``None`` se a senha local falhar."""
    from deeptutor.services.auth import TokenPayload

    origin = client_origin(request)
    cpf = edutrilha.cpf_digits(identifier)
    url = edutrilha.base_url() if cpf else ""
    if url:
        person = await edutrilha.verify(cpf, password, url=url, origin=origin)
        username, record = edutrilha.link_account(person, cpf)
        if not person.is_admin:
            from deeptutor.edutrilha import politica_docente

            politica_docente.conceder_modelo(record["id"])
        return TokenPayload(username=username, role=record["role"], user_id=record["id"])

    account_key = f"user:{identifier.strip().lower()}"
    keys = [account_key, *([f"origin:{origin}"] if origin else [])]
    if local_throttle.blocked(*keys):
        raise HTTPException(status_code=edutrilha.TOO_MANY[0], detail=edutrilha.TOO_MANY[1])
    result = local(identifier, password)
    if result:
        local_throttle.success(account_key)
    else:
        local_throttle.failure(*keys)
    return result
