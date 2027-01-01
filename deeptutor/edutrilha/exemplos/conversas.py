"""Conversas de exemplo: exportar do ensaio local e importar nas contas (spec 20270101-0050, D3 e D5).

O ensaio faz as perguntas pela tela, com o modelo de verdade, na conta do secretário demo. ``exportar`` lê essas
sessões e grava ``conversas.json`` (e ``minuta-blocos.json``, as páginas já convertidas pelo editor, com os ids dos
blocos onde as conversas ficam presas). Os ids da conta do ensaio viram marcadores (``{{colecao}}``,
``{{material:<chave>}}``, ``{{pagina:<chave>}}``, ``{{sessao}}``); ``importar`` troca os marcadores pelos ids da conta
que recebe. Nenhuma das duas chama IA.

    python -m deeptutor.edutrilha.exemplos.conversas exportar pme_maceio --conta u_...
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from typing import Any

from deeptutor.edutrilha.exemplos import pacote


_NOME_MD = re.compile(r"(?:\b[Aa]rquivo\s+)?`?([\w./…-]+\.md)\b`?")


def fontes_legiveis(texto: str, cen: pacote.Cenario) -> str:
    """Troca nome de arquivo da base pelo título do material da coleção (ou "outro material do Tutor"), como o montador.

    Vale para a resposta inteira: a linha "Fonte:" e citações no meio do texto ("arquivo 2704302-…md").
    """
    from deeptutor.edutrilha.exemplos.montar import titulo_do_arquivo

    titulos = {m.origem.rsplit("/", 1)[-1]: m.titulo for m in cen.materiais if m.origem}
    return _NOME_MD.sub(lambda m: titulo_do_arquivo(m.group(1), titulos), texto)


class LugarAusente(Exception):
    """A coleção ou a página onde a conversa mora não existe mais na conta (a pessoa apagou)."""


_CAMPOS_DA_MENSAGEM = ("role", "content", "capability", "events", "attachments", "metadata")


# --- marcadores ----------------------------------------------------------------------------------------------------


def _para_marcadores(valor: Any, trocas: dict[str, str]) -> Any:
    texto = json.dumps(valor, ensure_ascii=False)
    for real, marcador in sorted(trocas.items(), key=lambda par: -len(par[0])):
        if real:
            texto = texto.replace(real, marcador)
    return json.loads(texto)


def _dos_marcadores(valor: Any, trocas: dict[str, str]) -> Any:
    texto = json.dumps(valor, ensure_ascii=False)
    for marcador, real in trocas.items():
        texto = texto.replace(marcador, real)
    return json.loads(texto)


def _marcadores_da_conta(registro: dict[str, Any], sessao: str = "") -> dict[str, str]:
    """``{marcador: id real}`` para a conta que recebe."""
    trocas = {"{{colecao}}": str(registro.get("colecao") or "")}
    trocas |= {f"{{{{material:{k}}}}}": v for k, v in (registro.get("materiais") or {}).items()}
    trocas |= {f"{{{{pagina:{k}}}}}": v for k, v in (registro.get("paginas") or {}).items()}
    if sessao:
        trocas["{{sessao}}"] = sessao
    return trocas


# --- importar ------------------------------------------------------------------------------------------------------


def _bloco_existe(escrita, doc_id: str, bloco: str) -> str:
    """O bloco da âncora, ou o primeiro bloco da página se a pessoa apagou aquele."""
    from deeptutor.notes.blocks import walk_blocks

    doc = escrita.load_document(doc_id)
    if doc is None:
        raise LugarAusente("página apagada")
    ids = [b.get("id") for b in walk_blocks(doc.blocks or [])]
    if bloco in ids:
        return bloco
    if ids:
        return str(ids[0])
    raise LugarAusente("página sem blocos (abra a página no editor uma vez)")


async def importar(conversa: dict[str, Any], registro: dict[str, Any], *, catalogo, escrita) -> str:
    """Cria a sessão, as mensagens e o vínculo com a coleção ou com o bloco da página. Devolve o id da sessão."""
    from deeptutor.notes.threads import anchor_thread
    from deeptutor.services.session import get_session_store

    lugar = conversa["lugar"]
    if lugar["tipo"] == "colecao":
        colecao = str(registro.get("colecao") or "")
        if not colecao or catalogo.get_workspace(colecao) is None:
            raise LugarAusente("coleção apagada")
        material = (registro.get("materiais") or {}).get(lugar.get("material") or "")
        doc_id = bloco = ""
    else:
        doc_id = (registro.get("paginas") or {}).get(lugar["pagina"], "")
        if not doc_id:
            raise LugarAusente("página não criada")
        bloco = _bloco_existe(escrita, doc_id, lugar.get("bloco") or "")
        material = None

    loja = get_session_store()
    sessao = await loja.create_session(title=conversa.get("titulo") or "")
    trocas = _marcadores_da_conta(registro, sessao["id"])
    preferencias = _dos_marcadores(conversa.get("preferencias") or {}, trocas)
    if preferencias:
        await loja.update_session_preferences(sessao["id"], preferencias)
    for mensagem in _dos_marcadores(conversa.get("mensagens") or [], trocas):
        await loja.add_message(
            sessao["id"],
            mensagem["role"],
            mensagem.get("content") or "",
            capability=mensagem.get("capability") or "",
            events=mensagem.get("events") or None,
            attachments=mensagem.get("attachments") or None,
            metadata=mensagem.get("metadata") or None,
        )
    if lugar["tipo"] == "colecao":
        catalogo.attach_session(
            str(registro["colecao"]), sessao["id"], title=conversa.get("titulo") or "", active_material_id=material
        )
    else:
        anchor_thread(escrita, doc_id, session_id=sessao["id"], block_id=bloco, quote=lugar.get("trecho") or "")
    return str(sessao["id"])


# --- exportar ------------------------------------------------------------------------------------------------------


def _primeira_pergunta(mensagens: list[dict[str, Any]]) -> str:
    """Texto da primeira mensagem da pessoa, sem o trecho citado (``> …``) que a Escrita com IA põe na frente."""
    texto = next((str(m.get("content") or "") for m in mensagens if m.get("role") == "user"), "")
    linhas = texto.strip().split("\n")
    while linhas and (linhas[0].startswith(">") or not linhas[0].strip()):
        linhas.pop(0)
    return "\n".join(linhas).strip()


_METADADOS_FORA = frozenset({"model_turn"})


def _mensagem_exportada(mensagem: dict[str, Any], cen: pacote.Cenario) -> dict[str, Any]:
    saida = {c: mensagem.get(c) for c in _CAMPOS_DA_MENSAGEM}
    # Sem a cópia da chamada ao modelo (instruções internas, ferramentas): o Tutor continua a conversa pelo histórico
    # exibido quando ela falta (services/session/model_history.py).
    if isinstance(saida.get("metadata"), dict):
        saida["metadata"] = {k: v for k, v in saida["metadata"].items() if k not in _METADADOS_FORA}
    if saida.get("role") == "assistant" and isinstance(saida.get("content"), str):
        saida["content"] = fontes_legiveis(saida["content"], cen)
    return saida


async def exportar(nome: str, conta_id: str, *, pasta=None) -> tuple[int, list[str]]:
    """Grava ``conversas.json`` e ``minuta-blocos.json`` a partir da conta do ensaio. Devolve (conversas, avisos)."""
    from deeptutor.edutrilha.exemplos.semear import _lojas, _usuario, ler_registro
    from deeptutor.multi_user.paths import user_context
    from deeptutor.notes.threads import list_threads
    from deeptutor.services.session import get_session_store

    cen = pacote.carregar(nome, pasta)
    avisos: list[str] = []
    saida: list[dict[str, Any]] = []
    blocos: dict[str, Any] = {}
    with user_context(_usuario(conta_id), prepare_paths=True):
        registro = ler_registro().get(cen.nome) or {}
        catalogo, _, escrita = _lojas()
        loja = get_session_store()
        paginas = registro.get("paginas") or {}
        trocas = {v: k for k, v in _marcadores_da_conta(registro).items()}
        por_pergunta = {p.pergunta.strip(): p for p in cen.perguntas}

        candidatas: list[tuple[str, dict[str, Any]]] = []
        colecao = str(registro.get("colecao") or "")
        if colecao:
            for linha in catalogo.list_sessions(colecao):
                candidatas.append((linha.session_id, {"tipo": "colecao"}))
        for chave, doc_id in paginas.items():
            doc = escrita.load_document(doc_id)
            if doc is None:
                continue
            if doc.blocks:
                blocos[chave] = doc.blocks
            else:
                avisos.append(f"página {chave} ainda sem blocos: abra no editor antes de exportar")
            for fio in list_threads(escrita, doc_id):
                candidatas.append(
                    (fio["session_id"], {"tipo": "pagina", "pagina": chave, "bloco": fio["block_id"], "trecho": fio.get("quote") or ""})
                )

        for sessao_id, lugar in candidatas:
            sessao = await loja.get_session(sessao_id)
            mensagens = await loja.get_messages(sessao_id)
            pergunta = por_pergunta.get(_primeira_pergunta(mensagens))
            if sessao is None or pergunta is None:
                avisos.append(f"sessão {sessao_id}: não é uma pergunta do cenário; fica de fora")
                continue
            if lugar["tipo"] == "colecao":
                lugar["material"] = pergunta.material
            trocas_sessao = {**trocas, sessao_id: "{{sessao}}"}
            saida.append(
                {
                    "chave": pergunta.chave,
                    "titulo": sessao.get("title") or pergunta.pergunta[:60],
                    "lugar": lugar,
                    "preferencias": _para_marcadores(sessao.get("preferences") or {}, trocas_sessao),
                    "mensagens": _para_marcadores(
                        [_mensagem_exportada(m, cen) for m in mensagens], trocas_sessao
                    ),
                }
            )

    ordem = {p.chave: i for i, p in enumerate(cen.perguntas)}
    saida.sort(key=lambda c: ordem.get(c["chave"], 999))
    faltando = [p.chave for p in cen.perguntas if p.chave not in {c["chave"] for c in saida}]
    avisos += [f"pergunta sem conversa no ensaio: {chave}" for chave in faltando]
    cen.caminho_conversas.write_text(json.dumps(saida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if blocos:
        cen.caminho_blocos.write_text(json.dumps(blocos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(saida), avisos


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Exporta as conversas do ensaio local para o pacote.")
    parser.add_argument("acao", choices=["exportar"])
    parser.add_argument("cenario")
    parser.add_argument("--conta", required=True, help="id da conta do ensaio")
    args = parser.parse_args(argv)
    total, avisos = asyncio.run(exportar(args.cenario, args.conta))
    print(f"{total} conversa(s) exportada(s)")
    for aviso in avisos:
        print(f"aviso: {aviso}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
