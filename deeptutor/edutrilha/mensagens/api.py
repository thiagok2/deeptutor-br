"""Rotas do Fale com a equipe: ``/api/edutrilha/mensagens``. Registradas em ``modules/manifests/server.json``.

Permissão no servidor: professor e gestor escrevem e leem só as próprias; só o administrador lista, responde e arquiva.
Quem escreveu, o perfil, a rede e a escola vêm do servidor. Nada do texto vai para o log.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
import logging
from typing import Any, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from deeptutor.edutrilha import papel as papel_mod
from deeptutor.edutrilha.mensagens import repositorio
from deeptutor.edutrilha.papel import Papel
from deeptutor.multi_user.context import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()

Tipo = Literal["ERRO", "SUGESTAO", "ELOGIO", "OUTRO"]
Situacao = Literal["NOVA", "RESPONDIDA", "ARQUIVADA"]


class NovaMensagem(BaseModel):
    tipo: Tipo
    texto: str = Field(max_length=repositorio.TAMANHO_MAXIMO)
    tela: str = Field(default="", max_length=2000)
    versao: str = Field(default="", max_length=20)


class Lidas(BaseModel):
    ate: datetime


class Resposta(BaseModel):
    texto: str = Field(max_length=repositorio.TAMANHO_MAXIMO)


class Arquivo(BaseModel):
    arquivada: bool


@contextmanager
def _banco() -> Iterator[None]:
    try:
        yield
    except HTTPException:
        raise
    except Exception as exc:
        logger.warning("mensagens: banco indisponível (%s)", type(exc).__name__)
        raise HTTPException(status_code=503, detail="Não foi possível agora. Tente de novo daqui a pouco.") from None


def _pessoa() -> Papel:
    papel = papel_mod.papel_da_tela()
    if not (papel.e_docente or papel.e_gestor):
        raise HTTPException(status_code=403, detail="Só professores e gestores usam esta área.")
    return papel


def _propria(papel: Papel) -> bool:
    """A conta da tela é a de quem entrou (e não a de alguém visto pelo administrador)."""
    return bool(papel.conta) and papel.conta == get_current_user().id


def _admin() -> str:
    user = get_current_user()
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="Só o administrador vê as mensagens.")
    return str(user.id)


def _limpo(texto: str) -> str:
    texto = texto.replace("\x00", "").strip()
    if not texto:
        raise HTTPException(status_code=422, detail="Escreva a mensagem.")
    return texto


def _de_onde(papel: Papel) -> dict[str, str]:
    """Nome, rede e escola de quem escreve. O que não der para saber fica vazio: a mensagem não se perde por isso."""
    from deeptutor.multi_user.identity import get_user_by_id

    feito = {"nome": "", "rede_id": "", "rede_nome": "", "escola_nome": ""}
    try:
        achado = get_user_by_id(str(papel.conta))
        if not achado:
            return feito
        usuario, conta = achado
        feito["nome"] = str(conta.get("full_name") or usuario)
        from deeptutor.edutrilha import catalogo, ficha

        eid = str(conta.get("edutrilha_id") or "")
        escolas = (ficha.escolas_dos_professores([eid]) or {}).get(eid, ()) if eid else ()
        redes = {e.rede_id: e.rede_nome for e in escolas if e.rede_id}
        if not redes and papel.e_gestor:
            redes = {r.rede_id: r.rede_nome for r in catalogo.redes_do_papel(papel) if r.rede_id}
        feito["rede_id"] = next(iter(redes), "")
        feito["rede_nome"] = " e ".join(dict.fromkeys(n for n in redes.values() if n))
        # O gestor da rede responde pela rede, não por uma escola.
        if papel.tipo != papel_mod.GESTOR_REDE:
            feito["escola_nome"] = " e ".join(dict.fromkeys(e.nome for e in escolas if e.nome))
    except Exception:
        logger.warning("mensagens: rede e escola indisponíveis", exc_info=False)
    return feito


def _contagem_mudou() -> None:
    """O quadro do Painel do administrador mostra o número novo na próxima abertura."""
    from deeptutor.edutrilha.painel import numeros

    numeros.limpar_cache()


# --- quem escreve ------------------------------------------------------------------------------------------------


@router.post("", status_code=201)
def enviar(corpo: NovaMensagem) -> dict[str, int]:
    papel = _pessoa()
    if not _propria(papel):
        raise HTTPException(status_code=403, detail="Você está vendo como outra pessoa e não pode escrever por ela.")
    texto = _limpo(corpo.texto)
    with _banco():
        novo = repositorio.enviar(
            conta=str(papel.conta), perfil=papel.perfil or "", tipo=corpo.tipo, texto=texto,
            tela=corpo.tela.split("?")[0].split("#")[0][:200], versao=corpo.versao, **_de_onde(papel),
        )
    if novo is None:
        raise HTTPException(
            status_code=429, detail=f"Você já enviou {repositorio.LIMITE_POR_DIA} mensagens hoje. Tente amanhã."
        )
    _contagem_mudou()
    return {"id": novo}


@router.get("/minhas")
def minhas() -> dict[str, Any]:
    papel = _pessoa()
    lido_em = datetime.now(timezone.utc)
    if not papel.conta:  # o administrador "como gestor da rede": não há pessoa
        return {"mensagens": [], "lido_em": lido_em, "pode_enviar": False}
    with _banco():
        return {"mensagens": repositorio.minhas(papel.conta), "lido_em": lido_em, "pode_enviar": _propria(papel)}


@router.post("/minhas/lidas", status_code=204)
def marcar_lidas(corpo: Lidas) -> None:
    papel = _pessoa()
    if not _propria(papel):
        return  # vendo como outra pessoa: o aviso dela fica
    ate = corpo.ate if corpo.ate.tzinfo else corpo.ate.replace(tzinfo=timezone.utc)
    with _banco():
        repositorio.marcar_lidas(str(papel.conta), ate)


@router.get("/aviso")
def aviso() -> dict[str, int]:
    """O número do botão: respostas não lidas ou, para o administrador, mensagens à espera de resposta."""
    papel = papel_mod.papel_da_tela()
    with _banco():
        if papel.tipo == papel_mod.ADMIN:
            return {"numero": repositorio.contar()["novas"]}
        if (papel.e_docente or papel.e_gestor) and papel.conta:
            return {"numero": repositorio.nao_lidas(papel.conta)}
    return {"numero": 0}


# --- administrador -----------------------------------------------------------------------------------------------


@router.get("")
def listar(situacao: Situacao | None = None, tipo: Tipo | None = None, antes_de: int | None = None) -> dict[str, Any]:
    _admin()
    with _banco():
        linhas = repositorio.listar(situacao, tipo, antes_de)
    return {"mensagens": linhas[: repositorio.POR_PAGINA], "ha_mais": len(linhas) > repositorio.POR_PAGINA}


def _achada(linha: dict[str, Any] | None) -> dict[str, Any]:
    if linha is None:
        raise HTTPException(status_code=404, detail="Mensagem não encontrada.")
    _contagem_mudou()
    return linha


@router.put("/{mensagem_id}/resposta")
def responder(mensagem_id: int, corpo: Resposta) -> dict[str, Any]:
    por = _admin()
    texto = _limpo(corpo.texto)
    with _banco():
        linha = repositorio.responder(mensagem_id, texto, por)
    return _achada(linha)


@router.put("/{mensagem_id}/arquivo")
def arquivar(mensagem_id: int, corpo: Arquivo) -> dict[str, Any]:
    _admin()
    with _banco():
        linha = repositorio.arquivar(mensagem_id, corpo.arquivada)
    return _achada(linha)
