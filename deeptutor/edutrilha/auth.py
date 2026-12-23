"""Entrada com a conta do EduTrilha (spec 20261208-2340-login).

O EduTrilha confere o CPF e a senha. O Tutor lê quatro campos do token dele,
cria ou atualiza a conta vinculada e descarta o resto. Senha e token não vão
para disco nem para log. O CPF fica na conta vinculada (``users.json``) só para
o administrador ver na lista de usuários (spec 20261222-2346-ajustes-tela-do-chat,
requisito 5); nunca vai para log nem para o modelo de IA.
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
import json
import logging
import re
import secrets
from urllib.parse import urlsplit
from uuid import UUID

from fastapi import HTTPException
import httpx

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 10.0
ADMIN_ROLE = "ADMINISTRADOR"
ALLOWED_ROLES = frozenset({ADMIN_ROLE, "GESTOR_REDE", "GESTOR_ESCOLAR", "DOCENTE"})
# Do mais para o menos abrangente: quem tem mais de uma função fica com a maior.
ROLE_PRIORITY = (ADMIN_ROLE, "GESTOR_REDE", "GESTOR_ESCOLAR", "DOCENTE")
USERNAME_PREFIX = "edu_"

_CPF = re.compile(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}")
_LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})

INVALID_CREDENTIALS = (401, "CPF ou senha inválidos")
NOT_ALLOWED = (403, "O Tutor é para professores e gestores")
PASSWORD_CHANGE = (403, "Troque a sua senha em edutrilha.com.br e volte")
DISABLED = (403, "Conta desativada. Procure o administrador")
TOO_MANY = (429, "Muitas tentativas. Aguarde alguns minutos")
UNAVAILABLE = (503, "Não foi possível falar com o EduTrilha. Tente mais tarde")


@dataclass(frozen=True)
class Person:
    edutrilha_id: str
    name: str
    is_admin: bool
    perfil: str = "DOCENTE"


def _refuse(reason: tuple[int, str]) -> HTTPException:
    return HTTPException(status_code=reason[0], detail=reason[1])


def base_url() -> str:
    """Endereço configurado do EduTrilha, ou vazio quando não vale usar.

    Só HTTPS; ``http`` é aceito apenas para a própria máquina (desenvolvimento).
    """
    from deeptutor.services.config import load_auth_settings

    url = str(load_auth_settings().get("edutrilha_url") or "").strip().rstrip("/")
    if not url:
        return ""
    parts = urlsplit(url)
    if parts.scheme == "https" and parts.hostname:
        return url
    if parts.scheme == "http" and parts.hostname in _LOCAL_HOSTS:
        return url
    logger.warning("edutrilha_url ignorada: use https")
    return ""


def cpf_digits(identifier: str) -> str:
    """Os 11 dígitos quando o identificador é um CPF; senão, vazio."""
    text = identifier.strip()
    return re.sub(r"\D", "", text) if _CPF.fullmatch(text) else ""


def _claims(token: str) -> dict:
    # Sem conferir assinatura: o token chega direto do EduTrilha, na resposta
    # HTTPS ao nosso próprio pedido, e é descartado em seguida.
    payload = token.split(".")[1]
    payload += "=" * (-len(payload) % 4)
    claims = json.loads(base64.urlsafe_b64decode(payload))
    if not isinstance(claims, dict):
        raise ValueError("claims")
    return claims


def _person(claims: dict) -> Person:
    roles = claims["funcoes"]
    if not isinstance(roles, list):
        raise ValueError("funcoes")
    if not ALLOWED_ROLES.intersection(roles):
        raise _refuse(NOT_ALLOWED)
    if claims.get("needsPasswordChange"):
        raise _refuse(PASSWORD_CHANGE)
    return Person(
        edutrilha_id=str(UUID(str(claims["sub"]))),
        name=str(claims.get("nome") or "").strip()[:200],
        is_admin=ADMIN_ROLE in roles,
        perfil=next(role for role in ROLE_PRIORITY if role in roles),
    )


async def verify(
    cpf: str,
    password: str,
    *,
    url: str,
    origin: str = "",
    transport: httpx.AsyncBaseTransport | None = None,
) -> Person:
    """Pergunta ao EduTrilha. Levanta ``HTTPException`` com o motivo da recusa."""
    headers = {"X-Forwarded-For": origin} if origin else {}
    try:
        async with httpx.AsyncClient(
            timeout=TIMEOUT_SECONDS, follow_redirects=False, transport=transport
        ) as client:
            response = await client.post(
                f"{url}/api/auth/login",
                data={"username": cpf, "password": password},
                headers=headers,
            )
        if response.status_code == 401:
            raise _refuse(INVALID_CREDENTIALS)
        if response.status_code == 429:
            raise _refuse(TOO_MANY)
        if response.status_code != 200:
            logger.warning("EduTrilha respondeu %s ao login", response.status_code)
            raise _refuse(UNAVAILABLE)
        return _person(_claims(response.json()["access_token"]))
    except HTTPException:
        raise
    except Exception as exc:  # rede, tempo esgotado ou resposta inesperada
        # Só o tipo: a mensagem poderia carregar o conteúdo da resposta.
        logger.warning("Falha no login pelo EduTrilha: %s", type(exc).__name__)
        raise _refuse(UNAVAILABLE) from None


def link_account(person: Person, cpf: str = "") -> tuple[str, dict]:
    """Cria ou atualiza a conta vinculada e devolve ``(usuario, registro)``.

    Não usa ``identity.save_user``: aquela função promove a primeira conta a
    administrador, e aqui o papel vem sempre do EduTrilha.
    """
    from deeptutor.multi_user import identity
    from deeptutor.services.auth import hash_password

    username = f"{USERNAME_PREFIX}{person.edutrilha_id}"
    with identity._USERS_WRITE_LOCK:
        users = identity.load_users()
        record = dict(users.get(username) or {})
        if record.get("disabled"):
            raise _refuse(DISABLED)
        if not record:
            record = {
                "id": identity.new_user_id(),
                # O formato exige um hash; o segredo é descartado.
                "hash": hash_password(secrets.token_urlsafe(32)),
                "created_at": identity.utc_now(),
                "disabled": False,
                "avatar": "",
                "preset": "standard",
            }
        record["role"] = "admin" if person.is_admin else "user"
        record["full_name"] = person.name
        record["edutrilha_id"] = person.edutrilha_id
        record["edutrilha_role"] = person.perfil
        if cpf_digits(cpf):
            record["cpf"] = cpf_digits(cpf)
        users[username] = record
        identity._write_users(users)
    return username, record


def preencher_cpfs(cpf_por_pessoa: dict[str, str], *, gravar: bool) -> dict[str, int]:
    """Carga única: grava o CPF das contas vinculadas que ainda não o têm (specs/20261223-1130-tela-de-professores).

    ``cpf_por_pessoa`` vai do id da pessoa no EduTrilha ao CPF. Nunca troca um CPF já gravado; devolve só contagens.
    """
    from deeptutor.multi_user import identity

    conta = {"vinculadas": 0, "ja_tinham": 0, "preenchidas": 0, "sem_cpf_no_edutrilha": 0}
    with identity._USERS_WRITE_LOCK:
        users = identity.load_users()
        for record in users.values():
            pessoa = record.get("edutrilha_id")
            if not pessoa:
                continue
            conta["vinculadas"] += 1
            if record.get("cpf"):
                conta["ja_tinham"] += 1
                continue
            digitos = cpf_digits(cpf_por_pessoa.get(str(pessoa), ""))
            if not digitos:
                conta["sem_cpf_no_edutrilha"] += 1
                continue
            record["cpf"] = digitos
            conta["preenchidas"] += 1
        if gravar and conta["preenchidas"]:
            identity._write_users(users)
    return conta


def pessoas_sem_cpf() -> list[str]:
    """Ids no EduTrilha das contas vinculadas que ainda não têm CPF guardado."""
    from deeptutor.multi_user import identity

    return [str(r["edutrilha_id"]) for r in identity.load_users().values() if r.get("edutrilha_id") and not r.get("cpf")]


def set_disabled(username: str, disabled: bool) -> bool:
    """Marca a conta como desativada ou ativa. ``False`` se ela não existe."""
    from deeptutor.multi_user import identity

    with identity._USERS_WRITE_LOCK:
        users = identity.load_users()
        if username not in users:
            return False
        users[username]["disabled"] = bool(disabled)
        identity._write_users(users)
    return True


def is_linked(record: dict | None) -> bool:
    return bool(record and record.get("edutrilha_id"))
