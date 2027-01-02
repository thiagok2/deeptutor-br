"""Semeador: do pacote às contas, sem IA (spec 20270101-0050, D3).

::

    python -m deeptutor.edutrilha.exemplos.semear pme_maceio            # só mostra o que faria
    python -m deeptutor.edutrilha.exemplos.semear pme_maceio --aplicar  # cria
    python -m deeptutor.edutrilha.exemplos.semear pme_maceio --aplicar --conta u_... [--sem-conversas]
    python -m deeptutor.edutrilha.exemplos.semear pme_maceio --admin [--aplicar]     # só a pasta do administrador

Contas: as de gestor da rede cuja rede é a do cenário (código IBGE e esfera), pelo mesmo ``papel_da_conta`` e
``redes_do_papel`` do painel. O administrador fica de fora, a não ser com
``--admin``: no "como gestor da rede" ele usa a própria pasta (uma só para todos os administradores). Cada conta recebe a própria cópia, pelos mesmos serviços
das rotas: materiais e coleção da Leitura imersiva, páginas da Escrita com IA e conversas.

Registro por conta em ``user/edutrilha/exemplos.json``. O que está no registro nunca é tocado de novo: se a pessoa
editou ou apagou, fica como ela deixou. O que falta é criado. Rodar de novo não duplica.

Troca de versão (spec 20270101-1638, D5): quando o cenário sobe de versão, o exemplo antigo da conta sai antes de o
novo entrar, mas só o que o semeador criou. Conversas e materiais do gestor ficam; a minuta só é trocada se nenhuma
página foi editada depois da semeadura.
"""

from __future__ import annotations

import argparse
import asyncio
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
import json
from pathlib import Path
import sys
import tempfile
import time
from typing import Any

from deeptutor.edutrilha.exemplos import conversas as conversas_mod
from deeptutor.edutrilha.exemplos import pacote

REGISTRO = "exemplos.json"


# --- contas ------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Conta:
    id: str
    papel: str


def _usuario(conta_id: str):
    from deeptutor.multi_user.models import CurrentUser
    from deeptutor.multi_user.paths import LOCAL_ADMIN_ID, local_admin_user, scope_for_user

    if conta_id == LOCAL_ADMIN_ID:
        return local_admin_user()
    return CurrentUser(id=conta_id, username=conta_id, role="user", scope=scope_for_user(conta_id, is_admin=False))


def contas_do_cenario(
    cen: pacote.Cenario,
    *,
    registros: Iterable[dict[str, Any]] | None = None,
    papel_de: Callable[[str], Any] | None = None,
    redes_de: Callable[[Any], list[Any]] | None = None,
) -> list[Conta]:
    """Gestores da rede do cenário. Falha ao ler a rede de uma conta: a conta fica de fora."""
    from deeptutor.edutrilha.papel import GESTOR_REDE

    if registros is None:
        from deeptutor.multi_user.identity import list_user_info

        registros = list_user_info()
    if papel_de is None:
        from deeptutor.edutrilha.papel import papel_da_conta as papel_de
    if redes_de is None:
        from deeptutor.edutrilha.catalogo import redes_do_papel as redes_de

    contas: list[Conta] = []
    for registro in registros:
        conta_id = str(registro.get("id") or "").strip()
        if not conta_id or str(registro.get("role") or "user") == "admin":
            continue
        papel = papel_de(conta_id)
        if papel.tipo != GESTOR_REDE:
            continue
        try:
            redes = redes_de(papel)
        except Exception:
            continue
        if any(
            str(rede.codigo_ibge) == cen.rede_ibge and str(rede.esfera).upper() == cen.esfera.upper()
            for rede in redes
        ):
            contas.append(Conta(conta_id, papel.tipo))
    return contas


# --- registro por conta ------------------------------------------------------------------------------------------


def _caminho_registro() -> Path:
    from deeptutor.services.path_service import get_path_service

    pasta = get_path_service().get_user_root() / "edutrilha"
    return pasta / REGISTRO


def ler_registro() -> dict[str, Any]:
    caminho = _caminho_registro()
    if not caminho.exists():
        return {}
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return dados if isinstance(dados, dict) else {}


def gravar_registro(dados: dict[str, Any]) -> None:
    caminho = _caminho_registro()
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=caminho.parent, delete=False, suffix=".tmp") as tmp:
        json.dump(dados, tmp, ensure_ascii=False, indent=2)
    Path(tmp.name).replace(caminho)


def _vazio(cen: pacote.Cenario) -> dict[str, Any]:
    return {"versao": cen.versao, "colecao": "", "materiais": {}, "paginas": {}, "conversas": {}}


# --- plano e aplicação ---------------------------------------------------------------------------------------------


@dataclass
class Resultado:
    conta: str
    colecao: str = ""  # "criar", "existe", "apagada pela pessoa", "criada"
    materiais: list[str] = field(default_factory=list)
    paginas: list[str] = field(default_factory=list)
    conversas: list[str] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)
    troca: list[str] = field(default_factory=list)  # o que sai e o que fica na troca de versão

    def linhas(self) -> list[str]:
        saida = [f"conta {self.conta}: coleção {self.colecao or '—'}"]
        saida += [f"  {linha}" for linha in self.troca]
        if self.materiais:
            saida.append(f"  materiais: {', '.join(self.materiais)}")
        if self.paginas:
            saida.append(f"  páginas: {', '.join(self.paginas)}")
        if self.conversas:
            saida.append(f"  conversas: {', '.join(self.conversas)}")
        saida += [f"  aviso: {a}" for a in self.avisos]
        return saida


def _lojas():
    from deeptutor.co_writer.storage import get_co_writer_storage
    from deeptutor.reading.catalog_store import ReadingCatalogStore
    from deeptutor.reading.store import ReadingStore

    catalogo = ReadingCatalogStore()
    return catalogo, ReadingStore(catalogo.root), get_co_writer_storage()


def _registrar_material(catalogo, loja, cen: pacote.Cenario, material: pacote.Material) -> str:
    """Ingere o arquivo como o envio pela tela e registra com o título do cenário (não o do arquivo).

    O nome do arquivo não leva "/": a ingestão lê o nome como caminho ("Lei 15.388/2026" viraria "2026").
    """
    from deeptutor.reading.catalog_models import IngestionStatus, SourceKind

    caminho = cen.caminho_material(material)
    nome = material.titulo.replace("/", "-") + caminho.suffix
    manifesto = loja.ingest(str(caminho), filename=nome)
    catalogo.upsert_material(
        content_id=manifesto.material_id,
        material_id=manifesto.material_id,
        filename=nome,
        title=material.titulo,
        source_kind=SourceKind.FILE,
        mime=manifesto.mime,
        render_mode=manifesto.render_mode,
        status=IngestionStatus.READY,
    )
    return manifesto.material_id


# --- troca de versão (spec 20270101-1638, D5) ---------------------------------------------------------------------

FOLGA_DE_EDICAO = 60.0  # segundos depois da semeadura em que uma mudança na página ainda é do próprio semeador


def paginas_editadas(escrita, registro: dict[str, Any]) -> list[str]:
    """Páginas do exemplo mudadas pela pessoa depois da semeadura (apagada não conta)."""
    limite = float(registro.get("atualizado_em") or 0) + FOLGA_DE_EDICAO
    editadas = []
    for chave, doc_id in (registro.get("paginas") or {}).items():
        doc = escrita.load_document(doc_id)
        if doc is not None and doc.updated_at > limite:
            editadas.append(chave)
    return editadas


def _apagar_material(catalogo, loja, material_id: str) -> bool:
    """Como a rota de apagar material; fica se a pessoa o pôs noutra coleção."""
    registro = catalogo.get_material(material_id)
    if registro is None or catalogo.collections_for_material(material_id):
        return False
    if catalogo.count_materials_for_content(registro.content_id) > 1:
        loja.delete_material_state(material_id, content_id=registro.content_id)
        return catalogo.delete_material(material_id)
    with loja.staged_delete(material_id) as staged:
        if staged:
            catalogo.delete_material(material_id)
    return bool(staged) or catalogo.delete_material(material_id)


async def _trocar_versao(
    cen: pacote.Cenario, registro: dict[str, Any], resultado: Resultado, *, aplicar: bool, catalogo, loja, escrita
) -> dict[str, Any]:
    """Tira da conta o exemplo da versão anterior. Sem ``aplicar`` só descreve e devolve o registro como ficaria."""
    from deeptutor.notes.threads import list_threads
    from deeptutor.services.session import get_session_store

    novo = json.loads(json.dumps(registro))
    nossas = {sessao: chave for chave, sessao in (registro.get("conversas") or {}).items()}
    de_pagina = {p.chave for p in cen.perguntas if p.lugar == "pagina"}
    resultado.troca.append(f"trocar versão {registro.get('versao') or 1} → {cen.versao}")
    sessoes = get_session_store()

    # 1. Coleção: as conversas do exemplo saem; as da pessoa só perdem o vínculo e ficam na barra lateral.
    colecao_id = str(registro.get("colecao") or "")
    if colecao_id and catalogo.get_workspace(colecao_id) is not None:
        ligadas = [s.session_id for s in catalogo.list_sessions(colecao_id)]
        do_gestor = [s for s in ligadas if s not in nossas]
        materiais = list((registro.get("materiais") or {}).values())
        resultado.troca.append(
            f"sai a coleção com {len(materiais)} materiais e {len(ligadas) - len(do_gestor)} conversas do exemplo; "
            f"ficam {len(do_gestor)} conversas da pessoa"
        )
        if aplicar:
            for sessao in catalogo.begin_workspace_deletion(colecao_id) or []:
                if sessao in nossas:
                    await sessoes.delete_session(sessao)
                catalogo.finish_session_deletion(colecao_id, sessao)
            mantidos = [m for m in materiais if not _apagar_material(catalogo, loja, m)]
            if mantidos:
                resultado.avisos.append(f"{len(mantidos)} materiais do exemplo ficaram (estão noutra coleção)")
        for chave in [c for c in novo["conversas"] if c not in de_pagina]:
            del novo["conversas"][chave]
        novo["colecao"], novo["materiais"] = "", {}
    elif colecao_id:
        resultado.troca.append("coleção apagada pela pessoa: fica assim")

    # 2. Minuta: troca inteira, só se nenhuma página foi editada.
    editadas = paginas_editadas(escrita, registro)
    if editadas:
        resultado.avisos.append(f"minuta editada pela pessoa: mantida ({', '.join(editadas)})")
    elif registro.get("paginas"):
        resultado.troca.append(f"sai a minuta com {len(registro['paginas'])} páginas e as conversas presas a ela")
        if aplicar:
            for chave in de_pagina & set(registro.get("conversas") or {}):
                await sessoes.delete_session(registro["conversas"][chave])
            ordem = [p.chave for p in cen.paginas if p.chave in registro["paginas"]]
            ordem += [c for c in registro["paginas"] if c not in ordem]
            for chave in reversed(ordem):  # filhas antes das mães; páginas da pessoa sobem para a raiz
                doc_id = registro["paginas"][chave]
                if escrita.load_document(doc_id) is not None:
                    for fio in list_threads(escrita, doc_id):
                        if fio.get("session_id") in nossas:
                            await sessoes.delete_session(fio["session_id"])
                    escrita.delete_document(doc_id)
        novo["paginas"] = {}
        for chave in [c for c in novo["conversas"] if c in de_pagina]:
            del novo["conversas"][chave]
    return novo


async def semear_conta(
    cen: pacote.Cenario, conta_id: str, *, aplicar: bool, com_conversas: bool = True
) -> Resultado:
    """Plano (sem ``aplicar``) ou criação de tudo o que falta numa conta."""
    from deeptutor.multi_user.paths import user_context

    with user_context(_usuario(conta_id), prepare_paths=True):
        return await _semear_no_contexto(cen, conta_id, aplicar=aplicar, com_conversas=com_conversas)


async def _semear_no_contexto(
    cen: pacote.Cenario, conta_id: str, *, aplicar: bool, com_conversas: bool
) -> Resultado:
    resultado = Resultado(conta_id)
    registro_todo = ler_registro()
    registro = registro_todo.get(cen.nome) or _vazio(cen)
    catalogo, loja, escrita = _lojas()

    # 0. Troca de versão ------------------------------------------------------------------------------------------
    if cen.nome in registro_todo and int(registro.get("versao") or 1) < cen.versao:
        registro = await _trocar_versao(
            cen, registro, resultado, aplicar=aplicar, catalogo=catalogo, loja=loja, escrita=escrita
        )
        if aplicar:
            registro["versao"] = cen.versao
            gravar_registro({**registro_todo, cen.nome: registro})

    # 1. Materiais e coleção --------------------------------------------------------------------------------------
    colecao_id = str(registro.get("colecao") or "")
    if colecao_id and catalogo.get_workspace(colecao_id) is None:
        resultado.colecao = "apagada pela pessoa"
    elif colecao_id:
        resultado.colecao = "existe"
    else:
        resultado.colecao = "criar"
    faltam = [m for m in cen.materiais if m.chave not in registro["materiais"]]
    if resultado.colecao != "apagada pela pessoa":
        resultado.materiais = [m.chave for m in faltam]
    if aplicar and resultado.colecao != "apagada pela pessoa" and faltam:
        novos: list[str] = []
        for material in faltam:
            manifesto_id = _registrar_material(catalogo, loja, cen, material)
            registro["materiais"][material.chave] = manifesto_id
            novos.append(manifesto_id)
        if colecao_id:
            for material_id in novos:
                catalogo.add_material(colecao_id, material_id)
        else:
            ordem = [registro["materiais"][m.chave] for m in cen.materiais if m.chave in registro["materiais"]]
            colecao = catalogo.create_workspace(
                cen.colecao_titulo, ordem, description=cen.colecao_descricao, color=cen.colecao_cor
            )
            registro["colecao"] = colecao.workspace_id
            resultado.colecao = "criada"
        gravar_registro({**registro_todo, cen.nome: registro})

    # 2. Páginas da Escrita com IA --------------------------------------------------------------------------------
    blocos = cen.blocos()
    for pagina in cen.paginas:
        if pagina.chave in registro["paginas"]:
            continue
        resultado.paginas.append(pagina.chave)
        if not aplicar:
            continue
        pai = registro["paginas"].get(pagina.pai) if pagina.pai else None
        if pai and escrita.load_document(pai) is None:
            pai = None  # a pessoa apagou a página mãe: a filha vai para a raiz
        if pagina.chave in blocos:
            doc = escrita.create_document(title=pagina.titulo, blocks=blocos[pagina.chave], parent_id=pai)
        else:
            texto = cen.caminho_pagina(pagina).read_text(encoding="utf-8")
            doc = escrita.create_document(title=pagina.titulo, content=texto, parent_id=pai)
        if pagina.fixar:
            escrita.update_document(doc.id, pinned=True)
        registro["paginas"][pagina.chave] = doc.id
        gravar_registro({**registro_todo, cen.nome: registro})

    # 3. Conversas ------------------------------------------------------------------------------------------------
    if com_conversas:
        for conversa in cen.conversas():
            chave = conversa["chave"]
            if chave in registro["conversas"]:
                continue
            resultado.conversas.append(chave)
            if not aplicar:
                continue
            try:
                sessao = await conversas_mod.importar(conversa, registro, catalogo=catalogo, escrita=escrita)
            except conversas_mod.LugarAusente as exc:
                resultado.avisos.append(f"conversa {chave}: {exc}")
                continue
            registro["conversas"][chave] = sessao
            gravar_registro({**registro_todo, cen.nome: registro})

    if aplicar:
        registro["versao"] = cen.versao
        registro["atualizado_em"] = time.time()
        gravar_registro({**registro_todo, cen.nome: registro})
    return resultado


async def semear(
    nome: str, *, aplicar: bool, conta: str | None = None, com_conversas: bool = True, admin: bool = False
) -> tuple[list[Conta], list[Resultado]]:
    cen = pacote.carregar(nome)
    if admin:
        from deeptutor.multi_user.paths import LOCAL_ADMIN_ID

        contas = [Conta(LOCAL_ADMIN_ID, "admin")]
    else:
        contas = contas_do_cenario(cen)
    if conta:
        contas = [c for c in contas if c.id == conta]
    resultados = [
        await semear_conta(cen, c.id, aplicar=aplicar, com_conversas=com_conversas) for c in contas
    ]
    return contas, resultados


def _carregar_env() -> None:
    """Fora do app (script), as variáveis do banco do EduTrilha vêm do ``.env``, como no ``subir_local.sh``."""
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    env = Path.cwd() / ".env"
    if env.exists():
        load_dotenv(env, override=False)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Copia um cenário de exemplo para as contas (sem IA).")
    parser.add_argument("cenario")
    parser.add_argument("--aplicar", action="store_true", help="cria de verdade; sem isto, só mostra")
    quem = parser.add_mutually_exclusive_group()
    quem.add_argument("--conta", help="só esta conta (id)")
    quem.add_argument("--admin", action="store_true", help="só a pasta do administrador (comum a todos eles)")
    parser.add_argument("--sem-conversas", action="store_true", help="não importa as conversas")
    args = parser.parse_args(argv)
    _carregar_env()
    contas, resultados = asyncio.run(
        semear(
            args.cenario,
            aplicar=args.aplicar,
            conta=args.conta,
            com_conversas=not args.sem_conversas,
            admin=args.admin,
        )
    )
    print(f"{'APLICADO' if args.aplicar else 'SÓ MOSTRANDO (use --aplicar para criar)'}: {len(contas)} conta(s)")
    for conta, resultado in zip(contas, resultados, strict=True):
        print(f"- {conta.id} ({conta.papel})")
        for linha in resultado.linhas():
            print(f"    {linha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
