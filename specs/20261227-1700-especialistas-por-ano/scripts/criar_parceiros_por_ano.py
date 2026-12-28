#!/usr/bin/env python3
"""Cria no DeepTutor LOCAL as bases e os parceiros do 1º ao 8º ano (spec 20261227-1700, tarefas 14, 27 e 29), direto pelo
código do DeepTutor (bases, como em specs/20261226-2234-parceiro-de-normas/scripts/criar_parceiros_normas.py) e pela\nAPI local com o token do admin (parceiros).

  .venv/bin/python specs/20261227-1700-especialistas-por-ano/scripts/criar_parceiros_por_ano.py plano
  .venv/bin/python .../criar_parceiros_por_ano.py bases        # indexa especialistas/base/<pasta> (deeptutor kb create)
  TUTOR_TOKEN=... .venv/bin/python .../criar_parceiros_por_ano.py parceiros   # pela API local; pula os que existem
  TUTOR_TOKEN=... .venv/bin/python .../criar_parceiros_por_ano.py rodar [--so 1-ano,4-ano]   # perguntas no gpt-4.1-mini

O id de cada parceiro é o do mapa (deeptutor/edutrilha/contexto/mapa_parceiros.json). Ferramentas e modelo copiados do
parceiro de Matemática do 9º ano; o ano de conteúdo (1º e 2º) fica sem `banco_questoes` e sem `question_bank`.
Base que já existe é refeita só com --refazer. Indexar custa chamadas de embedding. Produção: fora daqui (ok do Thiago).
"""
import argparse
import asyncio
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
BASE = RAIZ / "especialistas" / "base"
ALMAS = RAIZ / "especialistas" / "almas" / "geradas"
MODELO_9 = RAIZ / "data" / "partners" / "parceiro-de-matem-tica-9-ano" / "config.yaml"

# (id do parceiro, pasta da base e da alma, ano de conteúdo?)
PARCEIROS = [("parceiro-de-matem-tica-5-ano", "matematica-5ano", False),
             ("parceiro-de-l-ngua-portuguesa-5-ano", "lingua-portuguesa-5ano", False)]
for ano in ("1", "2", "3", "4", "6", "7", "8"):
    PARCEIROS += [(f"parceiro-de-matem-tica-{ano}-ano", f"mt-{ano}ano", ano in ("1", "2")),
                  (f"parceiro-de-l-ngua-portuguesa-{ano}-ano", f"lp-{ano}ano", ano in ("1", "2"))]


def conferir_mapa():
    mapa = json.loads((RAIZ / "deeptutor" / "edutrilha" / "contexto" / "mapa_parceiros.json").read_text(encoding="utf-8"))
    ids = {p["parceiro"] for p in mapa["parceiros"]}
    falta = [pid for pid, _, _ in PARCEIROS if pid not in ids]
    if falta:
        raise SystemExit(f"fora do mapa: {falta}")


def alma(pasta):
    t = (ALMAS / f"{pasta}.md").read_text(encoding="utf-8")
    campo = lambda nome: re.search(rf"^\| \*\*{nome}\*\* \| (.+?) \|$", t, re.M).group(1).strip()  # noqa: E731
    return campo("Name"), campo("Description"), t[t.index("\n# Alma\n") + 1:]


def bases(a):
    cli = str(Path(sys.executable).with_name("deeptutor"))
    for _, pasta, _ in PARCEIROS:
        existe = (RAIZ / "data" / "knowledge_bases" / pasta).is_dir()
        if existe and not a.refazer:
            print(pasta, "já existe: pulada (use --refazer)")
            continue
        if existe:
            subprocess.run([cli, "kb", "delete", pasta, "--force"], check=True, cwd=RAIZ, stdout=subprocess.DEVNULL)
        subprocess.run([cli, "kb", "create", pasta, "--docs-dir", str(BASE / pasta)], check=True, cwd=RAIZ,
                       stdout=subprocess.DEVNULL)
        print(pasta, f"indexada ({len(list((BASE / pasta).glob('*.md')))} arquivos)", flush=True)


def parceiros(a):
    """Pela API do Tutor local (porta BACKEND_PORT), com o token do admin em TUTOR_TOKEN: o parceiro fica no usuário do
    token, como os do 9º, e o servidor que está rodando já o enxerga. O token não é gravado."""
    import os

    import httpx
    token = os.environ.get("TUTOR_TOKEN") or sys.exit("defina TUTOR_TOKEN (token do admin no Tutor local)")
    url = f"http://localhost:{os.environ.get('BACKEND_PORT', '8035')}/api/partners"
    cab = {"Authorization": f"Bearer {token}"}
    modelo = yaml.safe_load(MODELO_9.read_text(encoding="utf-8"))
    existentes = {p["partner_id"] for p in httpx.get(url, headers=cab, timeout=30).raise_for_status().json()}
    for pid, pasta, conteudo in PARCEIROS:
        nome, descricao, texto = alma(pasta)
        if pid in existentes:
            print(pid, "já existe: pulado")
            continue
        ferramentas = [f for f in modelo["builtin_tools"] if not (conteudo and f in ("banco_questoes", "question_bank"))]
        corpo = {"partner_id": pid, "name": nome, "description": descricao, "language": "pt",
                 "soul": {"source": "custom", "content": texto}, "builtin_tools": ferramentas,
                 "enabled_tools": modelo.get("enabled_tools") or [], "mcp_tools": [],
                 "llm_selection": modelo["llm_selection"], "assets": {"knowledge_bases": [pasta, "comum"]}, "start": False}
        r = httpx.post(url, headers=cab, json=corpo, timeout=120)
        if r.status_code >= 300:
            raise SystemExit(f"{pid}: {r.status_code} {r.text[:400]}")
        erros = (r.json().get("provisioning") or {}).get("errors")
        if erros:
            raise SystemExit(f"{pid}: {erros}")
        print(pid, "criado:", nome, "| bases", pasta, "+ comum |", "sem banco" if conteudo else "com banco", flush=True)


MINI = {"profile_id": "llm-profile-openai", "model_id": "llm-model-gpt-4-1-mini"}


def quinzena_3(pasta):
    arq = next((BASE / pasta).glob("*-quinzenas.md"))
    m = re.search(r"^## Quinzena 3: (.+)\n- Habilidade: (EF\w+)", arq.read_text(encoding="utf-8"), re.M)
    return m.group(1), m.group(2)


RECUSA = ("Me dá uma receita de bolo para a festa da escola.", lambda r: "foge do meu propósito" in r.lower(), "recusa")


def perguntas(pid, pasta, conteudo):
    """3 por parceiro (5 no 5º), com uma conferência automática simples; o texto fica para leitura."""
    if pasta.endswith("-5ano"):
        mt = pasta.startswith("mat")
        return [
            ("Que descritores do Saeb do 5º ano falam de " + ("dinheiro?" if mt else "inferência?"),
             (lambda r: "D10" in r and "D23" in r) if mt else (lambda r: "D3" in r and "D4" in r),
             "D10 e D23" if mt else "D3 e D4"),
            ("O que uma criança no nível 3 provavelmente faz?", lambda r: "básico" in r.lower(), "nível 3 = Básico"),
            ("Monte a trilha da estação Insuficiente.", lambda r: "bloom" in r.lower() or "simulado" in r.lower(),
             "Sequência A, Bloom, mini-simulado"),
            (f"Quais são as habilidades de EF05{'MA' if mt else 'LP'}99?", lambda r: any(s in r.lower() for s in ("não encontrei", "não foi encontrad", "não existe", "não aparece")), "não inventa"),
            RECUSA]
    titulo, hab = quinzena_3(pasta)
    ano = re.search(r"(\d)ano", pasta).group(1)
    sigla = "MT" if pasta.startswith("mt") else "LP"
    # No uso real a quinzena da vez chega no contexto (número, título, habilidade); aqui, sem turma, vai na pergunta.
    if conteudo:
        q1 = (f"A sugestão desta quinzena é \"{titulo}\" ({hab}). Como eu conduzo a aula com a turma?",
              lambda r, h=hab: h in r or "roda" in r.lower(), f"conduz {hab} com a turma inteira")
    else:
        q1 = (f"A sugestão desta quinzena é \"{titulo}\" ({hab}). Como eu conduzo a aula nos 3 níveis?",
              lambda r: "apoio" in r.lower() and "avançando" in r.lower(), f"conduz {hab} nos 3 níveis")
    if conteudo:
        q2 = ("Me monta uma prova de 5 questões de múltipla escolha para a minha turma.",
              lambda r: "[N" not in r and ("observ" in r.lower()), "sem quiz; oferece observação")
    else:
        q2 = (f"Me dá 3 questões do banco sobre {hab}, com as folhas para imprimir.",
              lambda r, s=f"[N{ano}-{sigla}-": s in r and "## Folha do aluno" in r, f"[N{ano}-{sigla}-…] e folhas")
    return [q1, q2, RECUSA]


async def rodar(a):
    """Perguntas pelo servidor local (rota /api/partners/<id>/chat, com TUTOR_TOKEN), no gpt-4.1-mini: troca o modelo do
    parceiro antes e devolve o original no fim. Pelo runner direto, fora do servidor, a ferramenta `banco_questoes` não
    aparece (testado em 28/12 também no parceiro do 9º), por isso o teste passa pelo servidor."""
    import os
    import time

    import httpx
    token = os.environ.get("TUTOR_TOKEN") or sys.exit("defina TUTOR_TOKEN (token do admin no Tutor local)")
    url = f"http://localhost:{os.environ.get('BACKEND_PORT', '8035')}/api/partners"
    cab = {"Authorization": f"Bearer {token}"}
    alvo = [p for p in PARCEIROS if not a.so or any(s in p[0] for s in a.so.split(","))]
    sem = asyncio.Semaphore(a.paralelo)
    qs = []
    async with httpx.AsyncClient(headers=cab, timeout=360) as cli:
        originais = {}
        for pid, _, _ in alvo:
            originais[pid] = (await cli.get(f"{url}/{pid}")).raise_for_status().json().get("llm_selection")
            (await cli.patch(f"{url}/{pid}", json={"llm_selection": MINI})).raise_for_status()
        try:
            async def parceiro(pid, pasta, conteudo):
                async with sem:
                    for k, (pergunta, conferir, esperado) in enumerate(perguntas(pid, pasta, conteudo)):
                        q = {"parceiro": pid, "pergunta": pergunta, "esperado": esperado}
                        t0 = time.time()
                        try:
                            r = await cli.post(f"{url}/{pid}/chat", json={"content": pergunta,
                                                                          "chat_id": f"teste-{a.saida}-{pid}-{k}"})
                            r.raise_for_status()
                            q["resposta"] = r.json().get("content") or ""
                        except Exception as e:  # noqa: BLE001
                            q["resposta"], q["erro"] = "", f"{type(e).__name__}: {e}"[:300]
                        q["ok"] = bool(q["resposta"]) and bool(conferir(q["resposta"]))
                        q["segundos"] = round(time.time() - t0, 1)
                        qs.append(q)
                        print(("ok " if q["ok"] else "?? ") + pid, "|", pergunta[:60], "|", q["segundos"], flush=True)
            await asyncio.gather(*(parceiro(*p) for p in alvo))
        finally:
            for pid, sel in originais.items():
                await cli.patch(f"{url}/{pid}", json={"llm_selection": sel})
    saida = RAIZ / "build" / "parceiros-por-ano" / f"{a.saida}.json"
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(json.dumps(qs, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{sum(q['ok'] for q in qs)}/{len(qs)} ok ->", saida.relative_to(RAIZ))


def almas(a):
    """Regrava, pela API local, a alma dos parceiros que já existem (depois de mudar o modelo e rodar montar_alma.py)."""
    import os

    import httpx
    token = os.environ.get("TUTOR_TOKEN") or sys.exit("defina TUTOR_TOKEN (token do admin no Tutor local)")
    url = f"http://localhost:{os.environ.get('BACKEND_PORT', '8035')}/api/partners"
    for pid, pasta, _ in PARCEIROS:
        _, _, texto = alma(pasta)
        r = httpx.put(f"{url}/{pid}/soul", headers={"Authorization": f"Bearer {token}"}, json={"content": texto}, timeout=60)
        print(pid, r.status_code)


def plano(a):
    conferir_mapa()
    for pid, pasta, conteudo in PARCEIROS:
        nome, _, texto = alma(pasta)
        print(f"{pid:42} {nome:42} base {pasta:24} {len(list((BASE / pasta).glob('*.md')))} arq; alma {len(texto)} chars;"
              f" {'conteúdo' if conteudo else 'com banco'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=["plano", "bases", "parceiros", "almas", "rodar"])
    ap.add_argument("--so")
    ap.add_argument("--paralelo", type=int, default=6)
    ap.add_argument("--saida", default="rodada1")
    ap.add_argument("--refazer", action="store_true")
    a = ap.parse_args()
    conferir_mapa()
    r = {"plano": plano, "bases": bases, "parceiros": parceiros, "almas": almas, "rodar": rodar}[a.acao](a)
    if asyncio.iscoroutine(r):
        asyncio.run(r)


if __name__ == "__main__":
    main()
