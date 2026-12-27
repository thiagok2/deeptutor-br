"""Sessão do aluno na Prática (spec 20261227-0037, D1): cookie próprio, assinado, de 8 horas.

O aluno NÃO é conta do DeepTutor: nada no ``users.json``, nenhum token ``dt_token``. Por isso nenhuma rota do upstream
responde a ele, e só as rotas ``/api/edutrilha/aluno`` aceitam este cookie.

A chave é **derivada** do segredo que o DeepTutor já gera e guarda (``load_or_create_auth_secret``) com um rótulo
próprio: nada novo para configurar, e a chave é outra (um cookie de aluno nunca vale como token do DeepTutor). Para
derrubar todas as sessões de aluno sem deslogar os professores, troque ``ROTULO`` (``v1`` → ``v2``).

O conteúdo: estudante, turma, código usado, sessão (D15), emissão e validade. Sem nome, sem CPF.

Sessão única (D15): cada entrada abre uma linha em ``tutor.pratica_sessoes`` e encerra a anterior do mesmo aluno. A
conferência olha "sessão ativa" com cache de 15 s, então o aparelho antigo cai em até 15 s.
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
import hashlib
import hmac
import json
import logging
import threading
import time

from fastapi import HTTPException, Request

logger = logging.getLogger(__name__)

COOKIE = "et_aluno"
ROTULO = b"edutrilha-aluno-v1"
VALIDADE = 8 * 3600
CACHE_CODIGO = 60.0
CACHE_SESSAO = 15.0
CABECALHO_MOTIVO = "X-Pratica-Motivo"
MENSAGEM_OUTRA_ENTRADA = "Seu nome entrou em outro aparelho. Se não foi você, avise seu professor."

_chave: bytes | None = None
_chave_lock = threading.Lock()


def chave() -> bytes:
    """A chave da sessão do aluno (adaptador do segredo do DeepTutor; teste de contrato em ``test_edutrilha_pratica``)."""
    global _chave
    with _chave_lock:
        if _chave is None:
            from deeptutor.multi_user.identity import load_or_create_auth_secret

            segredo = str(load_or_create_auth_secret() or "")
            if len(segredo) < 32:
                raise RuntimeError("segredo do DeepTutor ausente ou curto")
            _chave = hmac.new(segredo.encode(), ROTULO, hashlib.sha256).digest()
        return _chave


def trocar_chave(nova: bytes | None) -> None:
    """Para testes."""
    global _chave
    with _chave_lock:
        _chave = nova


def _b64(dados: bytes) -> str:
    return base64.urlsafe_b64encode(dados).rstrip(b"=").decode()


def _de_b64(texto: str) -> bytes:
    return base64.urlsafe_b64decode(texto + "=" * (-len(texto) % 4))


def assinar(dados: bytes) -> str:
    return _b64(hmac.new(chave(), dados, hashlib.sha256).digest())


@dataclass(frozen=True)
class Aluno:
    estudante_id: str
    turma_id: str
    codigo_id: str
    vence: float
    sessao_id: str


def emitir(estudante_id: str, turma_id: str, codigo_id: str, sessao_id: str, *, agora: float | None = None) -> str:
    agora = time.time() if agora is None else agora
    corpo = json.dumps(
        {"e": estudante_id, "t": turma_id, "c": codigo_id, "s": sessao_id, "i": int(agora), "v": int(agora + VALIDADE)},
        separators=(",", ":"),
    ).encode()
    return f"{_b64(corpo)}.{assinar(corpo)}"


def ler(token: str | None, *, agora: float | None = None) -> Aluno | None:
    """O aluno do cookie, ou ``None`` (ausente, adulterado, vencido). Não olha o código: ver ``aluno_da_sessao``."""
    if not token or token.count(".") != 1 or len(token) > 1000:
        return None
    corpo_b64, assinatura = token.split(".")
    try:
        corpo = _de_b64(corpo_b64)
        if not hmac.compare_digest(assinar(corpo), assinatura):
            return None
        d = json.loads(corpo)
        vence = float(d["v"])
        if vence <= (time.time() if agora is None else agora):
            return None
        if not d.get("s"):  # cookie de antes da sessão única
            return None
        return Aluno(str(d["e"]), str(d["t"]), str(d["c"]), vence, str(d["s"]))
    except Exception:
        return None


# --- o código ainda vale? (cache curto: a sessão cai em até 60 s depois de desativar) -----------------------------

_codigos: dict[str, tuple[float, bool]] = {}
_codigos_lock = threading.Lock()


def codigo_ativo(codigo_id: str, *, agora: float | None = None) -> bool:
    agora = time.monotonic() if agora is None else agora
    with _codigos_lock:
        guardado = _codigos.get(codigo_id)
        if guardado and agora - guardado[0] < CACHE_CODIGO:
            return guardado[1]
    from deeptutor.edutrilha.pratica import codigos

    ativo = codigos.ativo(codigo_id)
    with _codigos_lock:
        if len(_codigos) > 5000:
            _codigos.clear()
        _codigos[codigo_id] = (agora, ativo)
    return ativo


def esquecer_codigo(codigo_id: str | None = None) -> None:
    with _codigos_lock:
        if codigo_id is None:
            _codigos.clear()
        else:
            _codigos.pop(codigo_id, None)


# --- a sessão ainda é a ativa do aluno? (cache curto: o aparelho antigo cai em até 15 s) -------------------------

_sessoes: dict[str, tuple[float, str | None]] = {}
_sessoes_lock = threading.Lock()


def situacao_da_sessao(sessao_id: str, *, agora: float | None = None) -> str | None:
    """``None`` = ativa; senão o motivo (``outra_entrada``, ``sair``, ``codigo``…)."""
    agora = time.monotonic() if agora is None else agora
    with _sessoes_lock:
        guardado = _sessoes.get(sessao_id)
        if guardado and agora - guardado[0] < CACHE_SESSAO:
            return guardado[1]
    from deeptutor.edutrilha.pratica import sessoes

    motivo = sessoes.situacao(sessao_id)
    with _sessoes_lock:
        if len(_sessoes) > 5000:
            _sessoes.clear()
        _sessoes[sessao_id] = (agora, motivo)
    return motivo


def esquecer_sessao(sessao_id: str | None = None) -> None:
    with _sessoes_lock:
        if sessao_id is None:
            _sessoes.clear()
        else:
            _sessoes.pop(sessao_id, None)


def _recusa(mensagem: str, motivo: str) -> HTTPException:
    return HTTPException(status_code=401, detail=mensagem, headers={CABECALHO_MOTIVO: motivo})


def aluno_da_sessao(request: Request) -> Aluno:
    """Dependência das rotas do aluno: 401 sem sessão válida, com código desativado/vencido ou com a sessão
    encerrada (outra entrada do mesmo aluno). O motivo vai no cabeçalho ``X-Pratica-Motivo`` para a tela avisar."""
    aluno = ler(request.cookies.get(COOKIE))
    if aluno is None:
        raise _recusa("Entre com o código da turma.", "sem_sessao")
    try:
        ativo = codigo_ativo(aluno.codigo_id)
        motivo = situacao_da_sessao(aluno.sessao_id) if ativo else None
    except Exception:
        logger.warning("pratica: não conferiu a sessão", exc_info=False)
        raise HTTPException(status_code=503, detail="Prática indisponível no momento.") from None
    if not ativo:
        raise _recusa("O código da turma não vale mais. Peça um novo ao professor.", "codigo")
    if motivo == "outra_entrada":
        raise _recusa(MENSAGEM_OUTRA_ENTRADA, "outra_entrada")
    if motivo is not None:
        raise _recusa("Sua sessão terminou. Entre de novo com o código da turma.", motivo)
    return aluno


def cookie_seguro() -> bool:
    """Mesmo critério do cookie do DeepTutor (``auth.cookie_secure`` nas configurações)."""
    try:
        from deeptutor.services.config import load_auth_settings

        return bool(load_auth_settings()["cookie_secure"])
    except Exception:
        return False


def gravar_cookie(response, token: str) -> None:
    response.set_cookie(
        COOKIE, token, max_age=VALIDADE, httponly=True, samesite="lax", secure=cookie_seguro(), path="/"
    )


def apagar_cookie(response) -> None:
    response.delete_cookie(COOKIE, httponly=True, samesite="lax", secure=cookie_seguro(), path="/")
