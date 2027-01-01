"""Rotas da Ficha: ``/api/edutrilha``. Registradas em ``modules/manifests/server.json``.

* ``GET /ficha``              a ficha da própria conta;
* ``GET /ficha/{user_id}``    a de um professor (administrador ou gestor de rede);
* ``GET /usuarios``           a equipe: todas as pessoas do EduTrilha no alcance (com ou sem conta), paginada,
                               com busca por nome, escola e rede e filtro de acesso (spec 20261231-1710).

Só leitura e sem dado de estudante. Banco fora do ar não é erro: a ficha vem ``null`` e a tela se vira.
"""

from __future__ import annotations

import logging
import time
import unicodedata
from typing import Any

from fastapi import APIRouter, HTTPException, Query

from deeptutor.edutrilha import ficha as ficha_mod
from deeptutor.multi_user.context import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter()

GESTORES = {"GESTOR_REDE"}
POR_PAGINA_MAXIMO = 100


def _normal(texto: str) -> str:
    sem = unicodedata.normalize("NFD", texto or "")
    return "".join(c for c in sem if not unicodedata.combining(c)).casefold().strip()


def _raiz(user_id: str):
    from deeptutor.multi_user.paths import get_path_service_for_scope, scope_for_user

    return get_path_service_for_scope(scope_for_user(user_id, is_admin=False)).get_user_root()


def _quem():
    from deeptutor.edutrilha.politica_docente import perfil_da_conta

    user = get_current_user()
    return user, perfil_da_conta(user.id)


def _exige_equipe():
    user, funcao = _quem()
    if not (user.is_admin or funcao in GESTORES):
        raise HTTPException(status_code=403, detail="Sem permissão para ver a equipe.")
    return user


def _redes_permitidas(user) -> set[str] | None:
    """``None`` = todas (administrador). Gestor de rede: as redes do vínculo dele, pela mesma fonte do painel do gestor
    (``catalogo.redes_do_papel``); na falta, as redes das escolas da própria ficha (vazio se não der para saber).

    Spec 20261231-1710: o gestor da rede não tem escola na ficha (o vínculo dele é com a rede), e por isso via a
    equipe vazia.
    """
    if user.is_admin:
        return None
    try:
        from deeptutor.edutrilha.catalogo import redes_do_papel
        from deeptutor.edutrilha.papel import papel_da_conta

        do_vinculo = {r.rede_id for r in redes_do_papel(papel_da_conta(user.id)) if getattr(r, "rede_id", "")}
    except Exception:
        logger.warning("equipe: não consegui ler as redes do vínculo", exc_info=False)
        do_vinculo = set()
    if do_vinculo:
        return do_vinculo
    from deeptutor.multi_user.identity import get_user_by_id

    found = get_user_by_id(user.id)
    eid = found[1].get("edutrilha_id") if found else None
    ficha = ficha_mod.ficha_do_professor(eid, raiz=_raiz(user.id)) if eid else None
    return {e.rede_id for e in (ficha.escolas if ficha else ()) if e.rede_id}


def na_rede_do_ator(ator, edutrilha_id: str) -> bool:
    """O administrador alcança todos; o gestor de rede, só professores de uma escola da própria rede.

    Vale para ver a Ficha e para zerar a cota (``cota/api.py``).
    """
    redes = _redes_permitidas(ator)
    if redes is None:
        return True
    escolas = (ficha_mod.escolas_dos_professores([edutrilha_id]) or {}).get(edutrilha_id, ())
    return any(e.rede_id in redes for e in escolas)


def _contas() -> list[tuple[str, dict]]:
    from deeptutor.multi_user.identity import load_users

    return [
        (nome, rec)
        for nome, rec in load_users().items()
        if rec.get("edutrilha_id") and rec.get("role") != "admin" and not rec.get("disabled")
    ]


def _escola_dict(e) -> dict:
    return {"id": e.escola_id, "nome": e.nome, "funcao": e.funcao, "rede": e.rede_nome}


def _ficha_dict(ficha) -> dict | None:
    from deeptutor.edutrilha.pratica.anos import ano_tem_pratica, tipo_do_ano

    if ficha is None:
        return None
    return {
        "nome": ficha.nome_exibicao,
        "cargo": ficha.cargo,
        "especialidade": ficha.especialidade,
        "demonstracao": ficha.demonstracao,
        "atual": ficha.atual,
        "escolas": [_escola_dict(e) for e in ficha.escolas],
        "turmas": [
            {
                "id": t.turma_id,
                "nome": t.nome,
                "etapa": t.etapa,
                "ano": t.ano_escolar,
                "pratica": ano_tem_pratica(t.ano_escolar),  # spec 20261227-1608 (D1): a Home não testa o ano
                "tipo": tipo_do_ano(t.ano_escolar),  # spec 20261227-1700 (D1): prova | leve | conteudo | None
                "escola_id": t.escola_id,
                "vinculo": t.tipo_vinculo,
                "faixas": [
                    {
                        "componente": f.componente,
                        "faixa": f.faixa,
                        "nome": f.nome,
                        "nivel": f.nivel_complexidade,
                        "quantidade": f.quantidade,
                    }
                    for f in t.faixas
                ],
            }
            for t in ficha.turmas
        ],
    }


def _resposta(user_id: str, nome: str, perfil: str | None, edutrilha_id: str | None) -> dict:
    ficha = None
    if edutrilha_id:
        ficha = ficha_mod.ficha_do_professor(edutrilha_id, raiz=_raiz(user_id))
    return {
        "conta": {"id": user_id, "nome": nome, "perfil": perfil},
        "integracao": bool(edutrilha_id),
        "ficha": _ficha_dict(ficha),
    }


@router.get("/ficha")
async def minha_ficha():
    """A Ficha da tela: a própria, ou a da pessoa que o administrador está vendo (``ver_como``)."""
    from deeptutor.edutrilha.politica_docente import perfil_da_conta
    from deeptutor.edutrilha.ver_como import conta_da_tela
    from deeptutor.multi_user.identity import get_user_by_id

    user = get_current_user()
    conta = conta_da_tela() or user.id
    found = get_user_by_id(conta)
    rec = found[1] if found else {}
    nome = str(rec.get("full_name") or (found[0] if found else user.username))
    return _resposta(conta, nome, perfil_da_conta(conta), rec.get("edutrilha_id"))


@router.get("/ficha/{user_id}")
async def ficha_do_professor(user_id: str):
    ator = _exige_equipe()
    for nome, rec in _contas():
        if rec.get("id") == user_id:
            if not na_rede_do_ator(ator, rec["edutrilha_id"]):
                raise HTTPException(status_code=404, detail="Professor não encontrado.")
            return _resposta(user_id, str(rec.get("full_name") or nome), str(rec.get("edutrilha_role") or "DOCENTE"), rec["edutrilha_id"])
    raise HTTPException(status_code=404, detail="Professor não encontrado.")


DIA = 86400.0
ACESSOS = ("todos", "acessaram", "nao_entraram")


def _ultimo_uso(conta_id: str) -> float | None:
    from deeptutor.edutrilha.painel.numeros import _ultimo_uso as ultimo

    try:
        return ultimo(conta_id)
    except Exception:
        return None


def _instante(texto: Any) -> float | None:
    from datetime import datetime

    try:
        return datetime.fromisoformat(str(texto).replace("Z", "+00:00")).timestamp() if texto else None
    except ValueError:
        return None


def _iso(instante: float | None) -> str | None:
    from datetime import datetime, timezone

    return datetime.fromtimestamp(instante, timezone.utc).isoformat() if instante else None


def _ordem(linha: dict) -> tuple:
    """Usou (do uso mais recente) → entrou (da entrada mais recente) → não entrou (alfabética)."""
    grupo = {"usou": 0, "entrou": 1}.get(linha["situacao"], 2)
    quando = -(linha["_ultimo"] or 0.0) if grupo == 0 else -(linha["_entrou"] or 0.0) if grupo == 1 else 0.0
    return (grupo, quando, _normal(linha["nome"]))


@router.get("/usuarios")
async def usuarios(
    q: str = "",
    escola: str = "",
    rede: str = "",
    acesso: str = "todos",
    pagina: int = Query(1, ge=1),
    por_pagina: int = Query(20, ge=1, le=POR_PAGINA_MAXIMO),
):
    """A equipe do alcance (spec 20261231-1710): todas as pessoas do EduTrilha (docentes e gestores escolares), com
    ou sem conta no Tutor, mais as contas fora da view; quem acessou vem primeiro. Sem o EduTrilha, só as contas."""
    from deeptutor.edutrilha.ficha import equipe

    if acesso not in ACESSOS:
        raise HTTPException(status_code=422, detail="acesso: todos, acessaram ou nao_entraram.")
    ator = _exige_equipe()
    redes = _redes_permitidas(ator)
    contas = _contas()
    por_eid = {str(rec["edutrilha_id"]): (nome, rec) for nome, rec in contas}
    pessoas = equipe.pessoas_da_equipe(redes)

    # (nome, perfil, escolas, conta ou None, id do EduTrilha)
    candidatos: list[tuple[str, str, tuple, tuple[str, dict] | None, str]] = []
    usadas: set[str] = set()
    for p in pessoas or ():
        conta = por_eid.get(p.professor_id)
        if conta:
            usadas.add(p.professor_id)
            nome = str(conta[1].get("full_name") or conta[0])
            perfil = str(conta[1].get("edutrilha_role") or p.funcao or "DOCENTE")
        else:
            nome, perfil = p.nome, p.funcao or "DOCENTE"
        candidatos.append((nome, perfil, p.escolas, conta, p.professor_id))

    # Contas fora da view (gestor da rede, vínculo encerrado…), ou todas, se o EduTrilha não respondeu: como antes.
    restantes = [(nome, rec) for nome, rec in contas if str(rec["edutrilha_id"]) not in usadas]
    escolas = ficha_mod.escolas_dos_professores([rec["edutrilha_id"] for _, rec in restantes]) if restantes else {}
    for nome, rec in restantes:
        lista = (escolas or {}).get(rec["edutrilha_id"], ())
        if redes is not None and not any(e.rede_id in redes for e in lista):
            continue  # gestor de rede só vê professores da própria rede
        perfil = str(rec.get("edutrilha_role") or "DOCENTE")
        candidatos.append((str(rec.get("full_name") or nome), perfil, lista, (nome, rec), str(rec["edutrilha_id"])))
    integrada = pessoas is not None or (bool(restantes) and escolas is not None)

    nq, ne, nr = _normal(q), _normal(escola), _normal(rede)
    agora = time.time()
    linhas = []
    for nome, perfil, lista, conta, eid in candidatos:
        if integrada:
            if ne and not any(ne in _normal(e.nome) for e in lista):
                continue
            if nr and not any(nr in _normal(e.rede_nome) for e in lista):
                continue
        if nq:
            login = conta[0] if conta else ""
            alvo = " ".join([nome, login, *(e.nome for e in lista), *(e.rede_nome for e in lista)])
            if nq not in _normal(alvo):
                continue
        principal = lista[0] if lista else None
        ultimo = _ultimo_uso(str(conta[1]["id"])) if conta else None
        entrou = _instante(conta[1].get("created_at")) if conta else None
        linhas.append(
            {
                "id": str(conta[1]["id"]) if conta else f"et:{eid}",
                "nome": nome,
                "perfil": perfil,
                "escola": principal.nome if principal else "",
                "rede": principal.rede_nome if principal else "",
                "outras_escolas": max(len(lista) - 1, 0),
                "conta": bool(conta),
                "situacao": ("usou" if ultimo else "entrou") if conta else "nao_entrou",
                "ultimo_uso": _iso(ultimo),
                "entrou_em": _iso(entrou),
                "_ultimo": ultimo,
                "_entrou": entrou,
            }
        )
    linhas.sort(key=_ordem)
    resumo = {
        "pessoas": len(linhas),
        "acessaram": sum(1 for l in linhas if l["conta"]),
        "usaram_7_dias": sum(1 for l in linhas if l["_ultimo"] and agora - l["_ultimo"] <= 7 * DIA),
    }
    if acesso == "acessaram":
        linhas = [l for l in linhas if l["conta"]]
    elif acesso == "nao_entraram":
        linhas = [l for l in linhas if not l["conta"]]
    total = len(linhas)
    inicio = (pagina - 1) * por_pagina
    itens = linhas[inicio : inicio + por_pagina]
    # specs/20261223-1130-tela-de-professores: uma tela só. O uso só é lido para a página que aparece,
    # e o CPF só vai para o administrador (fica no cadastro; nunca vai para a IA). Sem conta: nada disso.
    cpfs = {str(rec["id"]): str(rec.get("cpf") or "") for _, rec in contas} if ator.is_admin else {}
    for item in itens:
        item.pop("_ultimo")
        item.pop("_entrou")
        item["uso"] = _uso(item["id"], item["perfil"]) if item["conta"] else None
        if ator.is_admin and item["conta"]:
            item["cpf"] = cpfs.get(item["id"], "")
    return {
        "integracao": integrada,
        "administrador": bool(ator.is_admin),
        "total": total,
        "pagina": pagina,
        "por_pagina": por_pagina,
        "resumo": resumo,
        "itens": itens,
    }


def _uso(user_id: str, perfil: str) -> dict[str, Any] | None:
    """O mesmo uso da cota que o professor vê (janela, semana e se está no limite); ``None`` se não der para ler."""
    from deeptutor.edutrilha.cota.verificacao import estado_da_conta

    try:
        est = estado_da_conta(user_id, perfil, raiz=_raiz(user_id))
    except Exception:
        logger.warning("professores: uso da cota indisponível", exc_info=True)
        return None
    return {k: est.get(k) for k in ("janela_pct", "semana_pct", "bloqueado")}


@router.post("/entrada")
def entrada_no_edutrilha() -> dict[str, str]:
    """O endereço do link "EduTrilha" do rodapé: já logado, com bilhete de 60 s, para conta vinculada.

    specs/20261223-0815-rodape-e-sobre, requisito 2. O bilhete nunca vai para log.
    """
    from deeptutor.edutrilha.entrada import url_de_entrada
    from deeptutor.multi_user.identity import get_user_by_id

    user = get_current_user()
    found = get_user_by_id(user.id)
    eid = str(found[1].get("edutrilha_id") or "") if found else ""
    return {"url": url_de_entrada(eid or None)}


@router.get("/meu-parceiro")
def meu_parceiro() -> dict[str, Any]:
    """Como a home se apresenta a quem está na tela (specs 20261223-0859-acesso-por-perfil e 20261226-1810).

    ``papel``: o papel da tela (``edutrilha/papel.py``): tipo, se é o administrador como gestor da rede, se pode o
    modo professor e se há parceiro de normas da rede. ``parceiro``: o parceiro do gestor (nome, rede, página no
    Observatório), ou ``None``. ``padrao``: o gestor não tem parceiro próprio e quem atende é o padrão (Alagoas).
    ``da_aula`` e ``alcanca_turmas``: o mesmo que ``papel.pode_modo_professor``, mantidos para a tela de antes
    (``ChatWorkspace`` lê ``da_aula``). ``conta``: a chave do modo guardado no navegador (a rede, no "como rede").
    """
    from deeptutor.edutrilha import catalogo
    from deeptutor.edutrilha.gestor import acesso
    from deeptutor.edutrilha.papel import ADMIN, OUTRO, papel_da_tela, para_a_tela

    papel = papel_da_tela()
    vazio: dict[str, Any] = {
        "perfil": None, "parceiro": None, "padrao": False, "da_aula": False, "alcanca_turmas": False, "conta": None,
        "papel": None,
    }
    if papel.tipo in (ADMIN, OUTRO):
        return vazio
    tela = para_a_tela(papel)
    resposta = {**vazio, "perfil": papel.perfil, "conta": papel.chave, "papel": tela}
    if not papel.e_gestor:
        return resposta
    pid = catalogo.parceiro_do_gestor(papel)
    proprios = [] if papel.como_rede else acesso.parceiros_proprios(str(papel.conta))
    padrao = bool(pid) and pid == acesso.parceiro_padrao() and pid not in proprios and not papel.como_rede
    pode = tela["pode_modo_professor"]
    return {
        **resposta,
        "parceiro": acesso.apresentacao(pid) if pid else None,
        "padrao": padrao,
        "da_aula": pode,
        "alcanca_turmas": pode,
    }


# --- O administrador vê o Tutor como uma pessoa (specs/20261223-1021-ver-como-pessoa) ----------------------------


def _administrador():
    user = get_current_user()
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="Só o administrador vê como outra pessoa.")
    return user


@router.get("/ver-como")
def ver_como_atual() -> dict[str, Any]:
    """Quem o administrador está vendo agora (``pessoa`` = ``None`` quando é a própria tela)."""
    from deeptutor.edutrilha import ver_como

    user = get_current_user()
    if not user.is_admin:
        return {"pessoa": None, "rede": None}
    rede = ver_como.rede_vista(user.id)
    return {
        "pessoa": ver_como.resumo(ver_como.pessoa_vista(user.id)),
        "rede": ver_como.resumo_da_rede(rede) if rede else None,
    }


@router.post("/ver-como")
def ver_como_iniciar(corpo: dict[str, Any]) -> dict[str, Any]:
    from deeptutor.edutrilha import ver_como

    admin = _administrador()
    try:
        return {"pessoa": ver_como.iniciar(admin.id, str(corpo.get("conta_id") or ""))}
    except ver_como.VerComoRecusado as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/ver-como/sortear")
def ver_como_sortear(corpo: dict[str, Any]) -> dict[str, Any]:
    """Sorteia um professor com turmas (``grupo=professor``) ou um gestor (``grupo=gestor``)."""
    from deeptutor.edutrilha import ver_como

    admin = _administrador()
    try:
        pessoa = ver_como.sortear(admin.id, str(corpo.get("grupo") or ""))
    except ver_como.VerComoRecusado as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if pessoa is None:
        raise HTTPException(status_code=404, detail="Não há ninguém deste grupo para sortear.")
    return {"pessoa": pessoa}


@router.get("/ver-como/redes")
def ver_como_redes() -> dict[str, Any]:
    """Redes com turma, para o administrador usar como gestor de uma delas (spec 20261226-1810, D9)."""
    from deeptutor.edutrilha import ver_como

    _administrador()
    redes = ver_como.redes_com_turma()
    return {"redes": redes or [], "disponivel": redes is not None}


@router.post("/ver-como/rede")
def ver_como_rede(corpo: dict[str, Any]) -> dict[str, Any]:
    """Começa a usar o papel de gestor da rede escolhida; encerra o "ver como pessoa", se houver."""
    from deeptutor.edutrilha import ver_como

    admin = _administrador()
    try:
        return {"rede": ver_como.iniciar_rede(admin.id, str(corpo.get("rede_id") or ""))}
    except ver_como.VerComoRecusado as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.delete("/ver-como")
def ver_como_encerrar() -> dict[str, Any]:
    """Encerra o "ver como" (pessoa ou rede)."""
    from deeptutor.edutrilha import ver_como

    ver_como.encerrar(_administrador().id)
    return {"pessoa": None, "rede": None}
