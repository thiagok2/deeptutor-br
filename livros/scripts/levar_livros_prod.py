"""Levar livros prontos do local para a produção, sem IA (spec 20261228-0008-livros-publicados, D1).

Copia a pasta do livro do admin (texto, quizzes, figuras e capa já prontos). Nenhum modelo é chamado. O livro chega
**escondido**: só o admin vê, até ser publicado pela ficha (D3).

Uso (na raiz do deeptutor-br):
    .venv/bin/python livros/scripts/levar_livros_prod.py bk_ccbab3e27e bk_a44ca3d21c          # plano, nada enviado
    .venv/bin/python livros/scripts/levar_livros_prod.py bk_ccbab3e27e --executar             # envia
    .venv/bin/python livros/scripts/levar_livros_prod.py bk_ccbab3e27e --executar --substituir

Regras:
- Sem ``--executar``, só lê a produção (lista o que já existe) e mostra o plano.
- Não leva ``progress.json`` (progresso de leitura do admin local).
- Troca o caminho das bases do Mac pelo da produção; para se sobrar ``/Users/`` no pacote.
- Antes de enviar, guarda a pasta de livros da produção em ``~/backups/livros-<data>.tgz`` no servidor.
- Livro que já existe na produção fica como está, a não ser com ``--substituir``: aí a pasta antiga vai para
  ``/app/data/user/workspace/livros-anteriores/<data>/`` (fora da pasta de livros, para não ser listada).
"""

from __future__ import annotations

import argparse
import io
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
ACERVO_LOCAL = RAIZ / "data" / "user" / "workspace" / "book"

SERVIDOR = "ampere-oracle"
CONTEINER = "deeptutor-8nb4pneqce1qnnabblkskzk3"
DADOS_PROD = "/app/data"
ACERVO_PROD = f"{DADOS_PROD}/user/workspace/book"
ANTERIORES_PROD = f"{DADOS_PROD}/user/workspace/livros-anteriores"
DONO_PROD = "deeptutor:deeptutor"

FORA_DO_PACOTE = {"progress.json"}
ARQUIVOS_COM_CAMINHO = ("pages/*.json", "exploration.json")
# "/Users/<quem>/…/data/knowledge_bases/" → "/app/data/knowledge_bases/"
CAMINHO_DAS_BASES = re.compile(r"/Users/[^\"\\\s]*?/data/knowledge_bases/")
ID_DO_LIVRO = re.compile(r"^bk_[a-z0-9]{6,40}$")


class Parada(RuntimeError):
    """Motivo para não seguir (o script para sem enviar nada)."""


@dataclass
class Pacote:
    book_id: str
    pasta: Path
    tamanho: int = 0
    trocas: int = 0
    arquivos: int = 0
    deixados: list[str] = field(default_factory=list)


def trocar_caminhos(texto: str) -> tuple[str, int]:
    novo, n = CAMINHO_DAS_BASES.subn(f"{DADOS_PROD}/knowledge_bases/", texto)
    return novo, n


def empacotar(book_id: str, destino: Path, acervo: Path | None = None) -> Pacote:
    """Copia a pasta do livro para ``destino`` sem o progresso local e com os caminhos da produção."""
    acervo = acervo or ACERVO_LOCAL
    if not ID_DO_LIVRO.match(book_id):
        raise Parada(f"Id de livro inválido: {book_id}")
    origem = acervo / f"book_{book_id}"
    if not (origem / "manifest.json").is_file():
        raise Parada(f"Livro não encontrado no local: {book_id}")
    pasta = destino / f"book_{book_id}"
    pacote = Pacote(book_id=book_id, pasta=pasta)
    for arquivo in sorted(origem.rglob("*")):
        relativo = arquivo.relative_to(origem)
        if arquivo.is_dir():
            continue
        if relativo.name in FORA_DO_PACOTE or relativo.name.startswith("."):
            pacote.deixados.append(str(relativo))
            continue
        alvo = pasta / relativo
        alvo.parent.mkdir(parents=True, exist_ok=True)
        if any(relativo.match(padrao) for padrao in ARQUIVOS_COM_CAMINHO):
            texto, n = trocar_caminhos(arquivo.read_text(encoding="utf-8"))
            alvo.write_text(texto, encoding="utf-8")
            pacote.trocas += n
        else:
            shutil.copy2(arquivo, alvo)
        pacote.arquivos += 1
        pacote.tamanho += alvo.stat().st_size
    for arquivo in pasta.rglob("*"):
        if arquivo.is_file() and arquivo.suffix in (".json", ".md") and "/Users/" in arquivo.read_text(encoding="utf-8"):
            raise Parada(f"Sobrou caminho do Mac em {arquivo.relative_to(destino)}: não envio.")
    return pacote


def tar_dos_pacotes(pacotes: list[Pacote]) -> bytes:
    saida = io.BytesIO()
    with tarfile.open(fileobj=saida, mode="w:gz") as tar:
        for p in pacotes:
            tar.add(p.pasta, arcname=p.pasta.name)
    return saida.getvalue()


# --- produção (ssh) -----------------------------------------------------------------------------------------------


def ssh(comando: str, *, entrada: bytes | None = None, executar=None) -> str:
    # ``subprocess.run`` é lido na hora da chamada (e não fixado no default), para que os testes sempre o troquem.
    executar = executar or subprocess.run
    r = executar(
        ["ssh", "-o", "ConnectTimeout=15", SERVIDOR, comando],
        input=entrada,
        capture_output=True,
        timeout=300,
    )
    if r.returncode != 0:
        raise Parada(f"ssh falhou ({r.returncode}): {r.stderr.decode(errors='replace').strip()[:400]}")
    return r.stdout.decode(errors="replace")


def no_conteiner(comando: str, *, raiz: bool = False) -> str:
    usuario = "-u 0 " if raiz else ""
    return f"sudo -n docker exec {usuario}{CONTEINER} sh -c {shlex.quote(comando)}"


def livros_na_producao(executar=None) -> set[str]:
    saida = ssh(
        f"sudo -n docker ps --format '{{{{.Names}}}}' | grep -qx {CONTEINER} && "
        + no_conteiner(f"test -d {DADOS_PROD} && ls -1 {ACERVO_PROD}"),
        executar=executar,
    )
    return {linha[len("book_"):] for linha in saida.split() if linha.startswith("book_")}


def enviar(pacotes: list[Pacote], substituir: bool, executar=None) -> str:
    data = time.strftime("%Y%m%d-%H%M%S")
    copia = f"~/backups/livros-{data}.tgz"
    ssh(
        "mkdir -p ~/backups && "
        + no_conteiner(f"tar czf - -C {DADOS_PROD}/user/workspace book")
        + f" > {copia} && test -s {copia}",
        executar=executar,
    )
    if substituir:
        mover = " ".join(
            f"[ -d {ACERVO_PROD}/book_{p.book_id} ] && mv {ACERVO_PROD}/book_{p.book_id} {ANTERIORES_PROD}/{data}/ ;"
            for p in pacotes
        )
        ssh(no_conteiner(f"mkdir -p {ANTERIORES_PROD}/{data} && {mover} true", raiz=True), executar=executar)
    pastas = " ".join(f"book_{p.book_id}" for p in pacotes)
    ssh(
        f"sudo -n docker exec -i -u 0 {CONTEINER} sh -c "
        + shlex.quote(f"tar xzf - -C {ACERVO_PROD} && cd {ACERVO_PROD} && chown -R {DONO_PROD} {pastas}"),
        entrada=tar_dos_pacotes(pacotes),
        executar=executar,
    )
    return copia


# --- linha de comando ---------------------------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("livros", nargs="+", help="ids dos livros (bk_…)")
    ap.add_argument("--executar", action="store_true", help="envia de verdade (sem isto, só o plano)")
    ap.add_argument("--substituir", action="store_true", help="troca o livro que já existe na produção")
    args = ap.parse_args(argv)

    with tempfile.TemporaryDirectory(prefix="levar-livros-") as tmp:
        try:
            pacotes = [empacotar(b, Path(tmp)) for b in args.livros]
            existentes = livros_na_producao()
        except Parada as exc:
            print(f"PARADO: {exc}")
            return 2
        print(f"Produção: {SERVIDOR} · {CONTEINER} · {ACERVO_PROD} ({len(existentes)} livro(s) lá)")
        enviar_agora: list[Pacote] = []
        for p in pacotes:
            ja = p.book_id in existentes
            acao = ("substituir" if args.substituir else "manter o de lá (use --substituir)") if ja else "copiar"
            print(
                f"- {p.book_id}: {p.arquivos} arquivos, {p.tamanho / 1024:.0f} KB, {p.trocas} caminhos trocados, "
                f"fora: {', '.join(p.deixados) or '—'} → {acao}"
            )
            if not ja or args.substituir:
                enviar_agora.append(p)
        if not args.executar:
            print("Plano apenas: nada foi enviado. Rode de novo com --executar para enviar.")
            return 0
        if not enviar_agora:
            print("Nada a enviar.")
            return 0
        try:
            copia = enviar(enviar_agora, args.substituir)
            depois = livros_na_producao()
        except Parada as exc:
            print(f"PARADO: {exc}")
            return 2
        faltam = [p.book_id for p in enviar_agora if p.book_id not in depois]
        print(f"Cópia de segurança no servidor: {copia}")
        print("Enviados: " + ", ".join(p.book_id for p in enviar_agora) + (f" · FALTAM: {faltam}" if faltam else ""))
        return 1 if faltam else 0


if __name__ == "__main__":
    raise SystemExit(main())
