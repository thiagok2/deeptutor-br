#!/usr/bin/env python3
"""Cria (ou confere) os parceiros do gestor no DeepTutor, pelas mesmas rotas da tela.

Por padrão NÃO faz nada no servidor: mostra o plano e confere arquivos, almas e ids.
Com --executar, para cada parceiro de conhecimento/gestor/bases.yaml:
  1. monta a pasta da base (publicar_bases.py) e cria a base de conhecimento "gestor-<chave>" (POST /api/knowledge-bases),
     mais as bases compartilhadas do manifesto (gestor-comum e gestor-municipios-al), uma vez só;
  2. espera a indexação terminar (GET /api/knowledge-bases/<base>/progress);
  3. cria o parceiro com a alma (almas/<chave>.md), a base copiada e as ferramentas sem internet (POST /api/partners).
Parceiro ou base que já existe é pulado (nunca sobrescreve); --atualizar-alma troca só a alma do parceiro existente.

Uso (da raiz do repositório):
  .venv/bin/python specs/20261220-1500-parceiros-gestor/criar_parceiros.py                       # plano
  DEEPTUTOR_TOKEN=... .venv/bin/python .../criar_parceiros.py --executar --url http://localhost:8001 [--so murici]
O token de administrador vem SÓ da variável de ambiente DEEPTUTOR_TOKEN (cookie dt_token da sessão); nunca é
gravado nem mostrado. Indexar custa chamadas de embedding: confirme o servidor (local ou produção) antes.
Caminho manual (sem script): criar a base com os arquivos de build/gestor/<chave>/ e, em Parceiros > Novo, colar a alma,
escolher a base e deixar só as ferramentas de BUILTIN abaixo, sem busca na web.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import httpx
import yaml

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from numeros_da_rede import alma_completa  # noqa: E402
from manifesto import carregar  # noqa: E402
RAIZ = AQUI.parents[1]
MANIFESTO = RAIZ / "conhecimento" / "gestor" / "bases.yaml"
MAPA = RAIZ / "deeptutor" / "edutrilha" / "gestor" / "mapa_parceiros_gestor.json"
# Sem internet por ora (spec, decisão de 20/12/2026): nada de web_search/web_fetch, nem ferramentas MCP.
BUILTIN = ["rag", "kb_files", "read_source", "read_skill", "ask_user"]
ENABLED: list[str] = []
PRAZO_INDEXACAO = 60 * 40


def _publicar(saida: Path) -> None:
    # uma conta só para cada número: divergência entre a ficha e os arquivos da rede barra a publicação
    conf = RAIZ / "specs" / "20261219-1100-base-de-achados" / "scripts" / "conferir_numeros.py"
    if subprocess.run([sys.executable, str(conf)]).returncode != 0:
        raise SystemExit("conferir_numeros.py achou números divergentes; corrija antes de publicar")
    spec = importlib.util.spec_from_file_location("publicar_bases", AQUI / "publicar_bases.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    antes, sys.argv = sys.argv, ["publicar_bases", str(saida)]
    try:
        falhou = mod.main() != 0
    finally:
        sys.argv = antes
    if falhou:
        raise SystemExit("publicar_bases.py falhou; corrija antes de criar os parceiros")


def _plano() -> dict[str, dict]:
    parceiros = carregar()["parceiros"]
    mapa = json.loads(MAPA.read_text(encoding="utf-8"))
    ids_do_mapa = set(mapa["municipal"].values()) | set(mapa["estadual"].values())
    problemas = []
    for chave, p in parceiros.items():
        if p["id"] not in ids_do_mapa:
            problemas.append(f"{chave}: id {p['id']} não está em mapa_parceiros_gestor.json")
        alma = AQUI / "almas" / ("modelo-leve.md" if p.get("leve") else f"{chave}.md")
        if not alma.exists() or not alma.read_text(encoding="utf-8").strip():
            problemas.append(f"{chave}: alma ausente ou vazia ({alma.name})")
    if set(parceiros_ids := {p["id"] for p in parceiros.values()}) != ids_do_mapa:
        problemas.append(f"ids do manifesto {sorted(parceiros_ids)} diferem do mapa {sorted(ids_do_mapa)}")
    if problemas:
        raise SystemExit("Problemas:\n- " + "\n- ".join(problemas))
    return parceiros


def compartilhadas(p: dict) -> list[str]:
    """Chaves das bases compartilhadas (comum e municípios de Alagoas) ligadas ao parceiro."""
    bases = carregar()["bases"]
    return [b for b in p["bases"] if bases[b].get("compartilhada")]


def _cliente(url: str) -> httpx.Client:
    token = os.environ.get("DEEPTUTOR_TOKEN", "").strip()
    if not token:
        raise SystemExit("Defina DEEPTUTOR_TOKEN (cookie dt_token do administrador) no ambiente.")
    return httpx.Client(base_url=url.rstrip("/"), cookies={"dt_token": token}, timeout=120)


def _existe(c: httpx.Client, caminho: str) -> bool:
    r = c.get(caminho)
    if r.status_code == 404:
        return False
    r.raise_for_status()
    return True


def _criar_base(c: httpx.Client, nome: str, pasta: Path) -> None:
    arquivos = sorted(pasta.glob("*.md"))
    partes = [("files", (a.name, a.read_bytes(), "text/markdown")) for a in arquivos]
    r = c.post("/api/knowledge-bases", data={"name": nome}, files=partes)
    r.raise_for_status()
    print(f"  base {nome}: {len(arquivos)} arquivos enviados; indexando…")
    limite = time.time() + PRAZO_INDEXACAO
    while time.time() < limite:
        prog = c.get(f"/api/knowledge-bases/{nome}/progress").json()
        estagio = str(prog.get("stage") or prog.get("status") or "")
        if estagio == "completed":
            print("  indexação concluída")
            return
        if estagio == "error":
            raise SystemExit(f"Indexação da base {nome} falhou: {str(prog.get('message') or '')[:200]}")
        time.sleep(10)
    raise SystemExit(f"Indexação da base {nome} passou de {PRAZO_INDEXACAO // 60} min; confira na tela e rode de novo.")


def _criar_parceiro(c: httpx.Client, p: dict, bases: list[str], alma: str, modelo: dict | None) -> None:
    corpo = {
        "partner_id": p["id"],
        "name": p["nome"],
        "description": p["descricao"],
        "language": "pt",
        "soul": {"source": "custom", "content": alma},
        "builtin_tools": BUILTIN,
        "enabled_tools": ENABLED,
        "mcp_tools": [],
        "assets": {"knowledge_bases": bases},
        "start": True,
    }
    if modelo:
        corpo["llm_selection"] = modelo
    r = c.post("/api/partners", json=corpo)
    r.raise_for_status()
    resp = r.json()
    erros = (resp.get("provisioning") or {}).get("errors") or []
    if erros:
        raise SystemExit(f"Parceiro {p['id']} criado, mas a base não foi copiada: {erros}")
    print(f"  parceiro {p['id']} criado com as bases {', '.join(bases)}")


def main() -> int:
    programa = Path(sys.argv[0]).name
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--executar", action="store_true", help="age no servidor (sem isto, só mostra o plano)")
    ap.add_argument("--url", default="http://localhost:8001")
    ap.add_argument("--so", help="só este parceiro (chave do manifesto: maceio, murici, palmeira, alagoas)")
    ap.add_argument("--modelo", help="perfil:modelo do LLM do parceiro (padrão: o do administrador)")
    ap.add_argument("--atualizar-alma", action="store_true", help="troca a alma dos parceiros que já existem")
    args = ap.parse_args()

    plano = _plano()
    if args.so:
        if args.so not in plano:
            raise SystemExit(f"--so {args.so}: use um de {sorted(plano)}")
        plano = {args.so: plano[args.so]}
    saida = RAIZ / "build" / "gestor"
    _publicar(saida)
    modelo = None
    if args.modelo:
        perfil, _, mid = args.modelo.partition(":")
        modelo = {"profile_id": perfil, "model_id": mid}

    print("\nPlano:")
    for chave, p in plano.items():
        n = len(list((saida / chave).glob("*.md")))
        print(f"- {p['nome']} ({p['id']}): base gestor-{chave} com {n} arquivos, mais {', '.join('gestor-' + b for b in compartilhadas(p))}; ferramentas {BUILTIN}; sem internet")
        if p.get("modelo"):  # modelo do parceiro no manifesto (Maceió, spec 20261225-1630): gravar depois de criar
            print(f"  modelo do manifesto: {p['modelo']} (rodar_perguntas.py modelo --modelo {p['modelo']} --chaves {chave})")
    if not args.executar:
        print(f"\nNada foi enviado. Para criar: DEEPTUTOR_TOKEN=... {programa} --executar --url <servidor>")
        return 0

    with _cliente(args.url) as c:
        for chave, p in plano.items():
            base = f"gestor-{chave}"
            alma = alma_completa(chave)  # alma + números fixos da rede (numeros_da_rede.py)
            print(f"\n{p['nome']}")
            for ch in [chave, *compartilhadas(p)]:
                if _existe(c, f"/api/knowledge-bases/gestor-{ch}"):
                    print(f"  base gestor-{ch} já existe: pulada")
                else:
                    _criar_base(c, f"gestor-{ch}", saida / ch)
            if _existe(c, f"/api/partners/{p['id']}"):
                if args.atualizar_alma:
                    c.put(f"/api/partners/{p['id']}/soul", json={"content": alma}).raise_for_status()
                    print("  alma atualizada")
                else:
                    print(f"  parceiro {p['id']} já existe: pulado")
            else:
                _criar_parceiro(c, p, [base, *(f'gestor-{b}' for b in compartilhadas(p))], alma, modelo)
    print("\nPronto. Confira na tela e rode a primeira pergunta de cada parceiro.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
