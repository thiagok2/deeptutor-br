"""O pacote de um cenário: ``cenario.yaml`` e os arquivos ao lado (spec 20270101-0050, D1)."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any

import yaml

RAIZ = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Material:
    chave: str
    titulo: str
    origem: str = ""  # caminho em ``conhecimento/``; vazio para arquivo baixado (ex.: a lei)
    arquivo: str = ""  # nome do arquivo em ``materiais/``
    trocar: tuple[tuple[str, str], ...] = ()
    remover: tuple[str, ...] = ()  # começo do título de seções ``## `` que saem (ex.: instruções ao modelo)
    # PDF oficial (spec 20270101-1638, D2): de onde veio, quando foi baixado e o que vale anotar sobre a cópia
    fonte: str = ""
    baixado_em: str = ""
    nota: str = ""
    original: str = ""  # nome do arquivo na pasta de origem que o montador recebe (``--pdfs``)
    paginas: str = ""  # recorte do original, ex. "1-48" (a edição do Diário Oficial traz outros atos depois)
    ocultar: str = ""  # páginas (do recorte) apagadas com aviso, ex. "4-6" (expediente com nomes); a numeração fica


@dataclass(frozen=True)
class Pagina:
    chave: str  # nome do arquivo em ``minuta/``, sem ``.md``
    titulo: str
    pai: str = ""  # chave da página mãe
    fixar: bool = False


@dataclass(frozen=True)
class Pergunta:
    chave: str
    pergunta: str
    lugar: str  # "colecao" ou "pagina"
    material: str = ""  # na coleção: material aberto
    pagina: str = ""  # na página: chave da página
    trecho: str = ""  # na página: começo do bloco onde a conversa fica


@dataclass(frozen=True)
class Cenario:
    nome: str
    versao: int
    rede_ibge: str
    esfera: str
    colecao_titulo: str
    colecao_descricao: str
    colecao_cor: str
    materiais: tuple[Material, ...]
    paginas: tuple[Pagina, ...]
    perguntas: tuple[Pergunta, ...]
    nomes_bloqueados: tuple[str, ...] = ()
    pasta: Path = field(default=RAIZ)

    # --- arquivos do pacote --------------------------------------------------------------------------------------

    def caminho_material(self, material: Material) -> Path:
        return self.pasta / "materiais" / (material.arquivo or f"{material.chave}.md")

    def caminho_pagina(self, pagina: Pagina) -> Path:
        return self.pasta / "minuta" / f"{pagina.chave}.md"

    @property
    def caminho_blocos(self) -> Path:
        return self.pasta / "minuta-blocos.json"

    @property
    def caminho_conversas(self) -> Path:
        return self.pasta / "conversas.json"

    def blocos(self) -> dict[str, list[dict[str, Any]]]:
        """Blocos das páginas, exportados do ensaio (a página convertida pelo editor); vazio antes do ensaio."""
        if not self.caminho_blocos.exists():
            return {}
        return json.loads(self.caminho_blocos.read_text(encoding="utf-8"))

    def conversas(self) -> list[dict[str, Any]]:
        if not self.caminho_conversas.exists():
            return []
        return json.loads(self.caminho_conversas.read_text(encoding="utf-8"))

    def material(self, chave: str) -> Material:
        return next(m for m in self.materiais if m.chave == chave)

    def pagina(self, chave: str) -> Pagina:
        return next(p for p in self.paginas if p.chave == chave)


def carregar(nome: str, pasta: Path | None = None) -> Cenario:
    """Lê ``<pasta ou exemplos>/<nome>/cenario.yaml``."""
    base = (pasta or RAIZ) / nome
    dados = yaml.safe_load((base / "cenario.yaml").read_text(encoding="utf-8"))
    colecao = dados.get("colecao") or {}
    return Cenario(
        nome=str(dados["cenario"]),
        versao=int(dados.get("versao") or 1),
        rede_ibge=str(dados["rede_ibge"]),
        esfera=str(dados.get("esfera") or "MUNICIPAL"),
        colecao_titulo=str(colecao.get("titulo") or ""),
        colecao_descricao=str(colecao.get("descricao") or "").strip(),
        colecao_cor=str(colecao.get("cor") or ""),
        materiais=tuple(
            Material(
                chave=str(m["chave"]),
                titulo=str(m["titulo"]),
                origem=str(m.get("origem") or ""),
                arquivo=str(m.get("arquivo") or ""),
                trocar=tuple((str(t["de"]), str(t["para"])) for t in (m.get("trocar") or [])),
                remover=tuple(str(r) for r in (m.get("remover") or [])),
                fonte=str(m.get("fonte") or ""),
                baixado_em=str(m.get("baixado_em") or ""),
                nota=str(m.get("nota") or ""),
                original=str(m.get("original") or ""),
                paginas=str(m.get("paginas") or ""),
                ocultar=str(m.get("ocultar") or ""),
            )
            for m in dados.get("materiais") or []
        ),
        paginas=tuple(
            Pagina(
                chave=str(p["chave"]),
                titulo=str(p["titulo"]),
                pai=str(p.get("pai") or ""),
                fixar=bool(p.get("fixar")),
            )
            for p in dados.get("paginas") or []
        ),
        perguntas=tuple(
            Pergunta(
                chave=str(q["chave"]),
                pergunta=str(q["pergunta"]).strip(),
                lugar=str(q["lugar"]),
                material=str(q.get("material") or ""),
                pagina=str(q.get("pagina") or ""),
                trecho=str(q.get("trecho") or ""),
            )
            for q in dados.get("perguntas") or []
        ),
        nomes_bloqueados=tuple(str(n) for n in dados.get("nomes_bloqueados") or []),
        pasta=base,
    )
