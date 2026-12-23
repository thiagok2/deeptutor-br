"""Rotas da Ficha: ``/api/edutrilha``. Registradas em ``modules/manifests/server.json``.

* ``GET /ficha``              a ficha da própria conta;
* ``GET /ficha/{user_id}``    a de um professor (administrador ou gestor de rede);
* ``GET /usuarios``           lista paginada, com busca por nome, escola e rede.

Só leitura e sem dado de estudante. Banco fora do ar não é erro: a ficha vem ``null`` e a tela se vira.
"""

from __future__ import annotations

import logging
import unicodedata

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
    """``None`` = todas (administrador). Gestor de rede: só as redes da própria ficha (vazio se não der para saber)."""
    if user.is_admin:
        return None
    from deeptutor.multi_user.identity import get_user_by_id

    found = get_user_by_id(user.id)
    eid = found[1].get("edutrilha_id") if found else None
    ficha = ficha_mod.ficha_do_professor(eid, raiz=_raiz(user.id)) if eid else None
    return {e.rede_id for e in (ficha.escolas if ficha else ()) if e.rede_id}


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
    from deeptutor.multi_user.identity import get_user_by_id

    user, perfil = _quem()
    found = get_user_by_id(user.id)
    rec = found[1] if found else {}
    nome = str(rec.get("full_name") or user.username)
    return _resposta(user.id, nome, perfil, rec.get("edutrilha_id"))


@router.get("/ficha/{user_id}")
async def ficha_do_professor(user_id: str):
    ator = _exige_equipe()
    redes = _redes_permitidas(ator)
    for nome, rec in _contas():
        if rec.get("id") == user_id:
            if redes is not None:
                alvo = ficha_mod.escolas_dos_professores([rec["edutrilha_id"]]) or {}
                if not any(e.rede_id in redes for e in alvo.get(rec["edutrilha_id"], ())):
                    raise HTTPException(status_code=404, detail="Professor não encontrado.")
            return _resposta(user_id, str(rec.get("full_name") or nome), str(rec.get("edutrilha_role") or "DOCENTE"), rec["edutrilha_id"])
    raise HTTPException(status_code=404, detail="Professor não encontrado.")


@router.get("/usuarios")
async def usuarios(
    q: str = "",
    escola: str = "",
    rede: str = "",
    pagina: int = Query(1, ge=1),
    por_pagina: int = Query(20, ge=1, le=POR_PAGINA_MAXIMO),
):
    ator = _exige_equipe()
    redes = _redes_permitidas(ator)
    contas = _contas()
    escolas = ficha_mod.escolas_dos_professores([rec["edutrilha_id"] for _, rec in contas])
    integrada = escolas is not None
    nq, ne, nr = _normal(q), _normal(escola), _normal(rede)

    linhas = []
    for nome, rec in contas:
        lista = (escolas or {}).get(rec["edutrilha_id"], ())
        if redes is not None and not any(e.rede_id in redes for e in lista):
            continue  # gestor de rede só vê professores da própria rede
        nome_conta = str(rec.get("full_name") or nome)
        if integrada:
            if ne and not any(ne in _normal(e.nome) for e in lista):
                continue
            if nr and not any(nr in _normal(e.rede_nome) for e in lista):
                continue
        if nq:
            alvo = " ".join([nome_conta, nome, *(e.nome for e in lista), *(e.rede_nome for e in lista)])
            if nq not in _normal(alvo):
                continue
        principal = lista[0] if lista else None
        linhas.append(
            {
                "id": rec["id"],
                "nome": nome_conta,
                "perfil": str(rec.get("edutrilha_role") or "DOCENTE"),
                "escola": principal.nome if principal else "",
                "rede": principal.rede_nome if principal else "",
                "outras_escolas": max(len(lista) - 1, 0),
            }
        )
    linhas.sort(key=lambda l: _normal(l["nome"]))
    total = len(linhas)
    inicio = (pagina - 1) * por_pagina
    return {
        "integracao": integrada,
        "total": total,
        "pagina": pagina,
        "por_pagina": por_pagina,
        "itens": linhas[inicio : inicio + por_pagina],
    }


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
