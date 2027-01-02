#!/usr/bin/env python3
"""Cria os parceiros do gestor no ambiente LOCAL (sem servidor e sem token) e roda as perguntas-teste neles.

Uso (da raiz):
  .venv/bin/python specs/20261220-1500-parceiros-gestor/rodar_perguntas.py criar
  .venv/bin/python specs/20261220-1500-parceiros-gestor/rodar_perguntas.py atualizar [--chaves murici,maceio] [--so-alma]
  .venv/bin/python specs/20261220-1500-parceiros-gestor/rodar_perguntas.py modelo --modelo gpt-4.1-mini [--chaves murici,maceio]
  .venv/bin/python specs/20261220-1500-parceiros-gestor/rodar_perguntas.py rodar [--so receita:44,45] [--paralelo 6] [--saida NOME] [--modelo perfil:modelo | nome-do-modelo]  (padrão: gpt-4.1-mini)
`atualizar` serve para toda mudança em conhecimento/gestor/ ou nas almas: monta os arquivos, refaz a base, troca a cópia que cada
parceiro guarda (sem isso ele segue respondendo com a base velha) e grava a alma. As conversas do parceiro não são tocadas. Roda na
máquina onde o DeepTutor guarda os dados (no servidor, dentro do contêiner). Em `rodar`, --modelo vale só para a
rodada; em `modelo`, fica gravado no parceiro.
Não rode duas vezes ao mesmo tempo com o mesmo parceiro: as duas gravam o mesmo config.yaml.
As bases gestor-<chave> e gestor-financiamento precisam existir (deeptutor kb create gestor-<chave> --docs-dir build/gestor/<chave>).
`atualizar --chaves financiamento` refaz só as regras de financiamento e troca a cópia nos quatro parceiros.
`criar` usa a mesma função da tela (rota de parceiros) e pula o que existe. `rodar` faz cada pergunta em conversa nova e não grava histórico no parceiro.
Resultado em build/gestor-testes/<saida>.json: pergunta, esperado, resposta, ferramentas usadas e tempo. O custo é de chamadas ao modelo do parceiro.
"""
import argparse, asyncio, json, re, shutil, subprocess, sys, time, uuid
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path[:0] = [str(RAIZ), str(AQUI)]
from criar_parceiros import BUILTIN, ENABLED, _plano, compartilhadas  # noqa: E402
from numeros_da_rede import alma_completa  # noqa: E402

P = RAIZ / "specs" / "20261219-1100-base-de-achados"
ARQ = {"maceio": P / "perguntas-teste-maceio.md", "redes": P / "perguntas-teste-murici-palmeira-estado.md", "receita": P / "perguntas-teste-receita-desempenho.md", "outras": P / "perguntas-teste-reformuladas.md",
       "ampla": RAIZ / "specs" / "20261222-1313-base-ampla-municipios" / "perguntas-teste-base-ampla.md",
       "plano": AQUI / "perguntas-teste-plano.md",
       "rastro": RAIZ / "specs" / "20261224-1254-receitas-despesas-e-planos" / "perguntas-teste-rastro-do-dinheiro.md",
       "maceio30": RAIZ / "specs" / "20261225-1630-parceiros-leves-roteiro" / "perguntas-teste-maceio.md",
       "pme2015": RAIZ / "specs" / "20270102-0053-pme-maceio-2015-na-base" / "perguntas-teste-pme2015.md"}


LEVES = RAIZ / "specs" / "20261225-1630-parceiros-leves-roteiro" / "perguntas-teste-leves.md"
MODELO_DE_TESTE = "gpt-4.1-mini"  # decisão de 24/12/2026: rodadas de teste no mini (~5x mais barato que o gpt-4.1)


def destino(conj, n, sec):
    if conj in ("maceio", "maceio30", "pme2015"):
        return "maceio"
    if conj == "rastro":
        return {"A": "maceio", "B": "murici", "C": "palmeira", "D": "alagoas"}[sec]
    if conj in ("ampla", "plano"):
        return {"A": "murici", "B": "maceio", "C": "palmeira", "D": "alagoas"}[sec]
    if conj == "outras":
        return {"A": "maceio", "B": "murici", "C": "palmeira", "D": "alagoas"}[sec]
    if conj == "redes":
        return {"A": "murici", "B": "palmeira", "C": "alagoas"}.get(sec) or {42: "alagoas", 45: "alagoas", 51: "palmeira", 52: "murici", 53: "alagoas", 54: "murici"}.get(n, "maceio")
    fixo = {77: "murici", 79: "murici", 80: "alagoas", 81: "palmeira", 24: "palmeira", 25: "murici", 26: "alagoas", 28: "palmeira", 31: "palmeira", 32: "murici", 36: "alagoas", 37: "murici", 40: "palmeira", 41: "murici", 43: "palmeira", 46: "palmeira", 50: "murici", 52: "alagoas", 63: "murici", 64: "palmeira", 66: "alagoas", 71: "murici", 72: "palmeira", 73: "alagoas", 76: "murici"}
    return {"B": "murici", "C": "palmeira", "D": "alagoas"}.get(sec) or fixo.get(n, "maceio")


def perguntas():
    out = []
    for conj, arq in ARQ.items():
        sec = ""
        for ln in arq.read_text(encoding="utf-8").split("\n"):
            if ln.startswith("## "):
                sec = ln[3]
            m = re.match(r"(\d+)\. (.+)", ln)
            if m:
                n, t = int(m[1]), m[2]
                arm = "[armadilha]" in t
                t = t.replace("**[armadilha]**", "").strip()
                k = t.rfind("?") if "?" in t.split(" (")[0] + "?" and "?" in t else -1
                corte = t.find(" (", t.find("?") if 0 <= t.find("?") < (t.find("(esperado") if "(esperado" in t else len(t)) else 0)
                q, esp = (t[:corte], t[corte + 1:]) if corte > 0 else (t, "")
                out.append({"id": f"{conj}:{n}", "parceiro": destino(conj, n, sec), "pergunta": q.strip(), "esperado": esp.strip(), "armadilha": arm})
    return out + perguntas_leves()


def perguntas_leves():
    """As 5 perguntas do roteiro para cada parceiro leve do manifesto: id leves-<chave>:<n> (spec 20261225-1630, R7)."""
    out = []
    for ch, p in _plano().items():
        if not p.get("leve"):
            continue
        for ln in LEVES.read_text(encoding="utf-8").split("\n"):
            m = re.match(r"(\d+)\. (.+?) \(esperado: (.+)\)$", ln)
            if m:
                out.append({"id": f"leves-{ch}:{m[1]}", "parceiro": ch, "pergunta": m[2].replace("{nome}", p["rede"]), "esperado": m[3], "armadilha": False})
    return out


async def criar():
    from deeptutor.api.routers.partners import CreatePartnerRequest, _create_partner
    from deeptutor.services.partners import get_partner_manager
    m = get_partner_manager()
    for chave, p in _plano().items():
        if m.partner_exists(p["id"]):
            print(p["id"], "já existe: pulado"); continue
        r = await _create_partner(CreatePartnerRequest(partner_id=p["id"], name=p["nome"], description=p["descricao"], language="pt", soul={"source": "custom", "content": alma_completa(chave)},
                                                       builtin_tools=BUILTIN, enabled_tools=ENABLED, mcp_tools=[], assets={"knowledge_bases": [f"gestor-{b}" for b in [chave, *compartilhadas(p)]]}, start=False))
        print(p["id"], r.get("provisioning"))


def atualizar(a):
    from criar_parceiros import _publicar
    from deeptutor.services.partners.workspace import ensure_partner_workspace, provision_assets, write_soul
    plano = _plano(); chaves = a.chaves.split(",") if a.chaves else list(plano)
    saida = RAIZ / "build" / "gestor"; cli = str(Path(sys.executable).with_name("deeptutor"))
    if not a.so_alma:
        _publicar(saida)

    def refazer(ch):
        base = f"gestor-{ch}"
        if (RAIZ / "data" / "knowledge_bases" / base).is_dir():
            subprocess.run([cli, "kb", "delete", base, "--force"], check=True, cwd=RAIZ, stdout=subprocess.DEVNULL)
        subprocess.run([cli, "kb", "create", base, "--docs-dir", str(saida / ch)], check=True, cwd=RAIZ, stdout=subprocess.DEVNULL)
        print(base, "indexada", flush=True)
    comuns = sorted({b for ch in plano for b in compartilhadas(plano[ch])}); so_comum = set(chaves) <= set(comuns)
    if not a.so_alma:  # `--chaves financiamento` refaz só a base compartilhada e troca a cópia nos quatro parceiros
        for b in comuns:
            if not a.chaves or b in chaves or not (RAIZ / "data" / "knowledge_bases" / f"gestor-{b}").is_dir():
                refazer(b)
    for ch in plano if so_comum else [c for c in chaves if c not in comuns]:
        pid = plano[ch]["id"]; bases = [f"gestor-{b}" for b in ([] if so_comum else [ch]) + compartilhadas(plano[ch])]
        write_soul(pid, alma_completa(ch))  # alma + números fixos da rede (numeros_da_rede.py)
        if a.so_alma:
            print(pid, "alma gravada"); continue
        if not so_comum:
            refazer(ch)
        for base in bases:
            copia = ensure_partner_workspace(pid) / "knowledge_bases" / base
            if copia.is_dir():  # só depois de a base nova existir: se a indexação falhar, o parceiro segue com a antiga
                shutil.rmtree(copia)
        r = provision_assets(pid, knowledge_bases=bases)
        if r["errors"]:
            raise SystemExit(f"{pid}: {r['errors']}")
        # base do gestor que saiu do manifesto (por exemplo gestor-financiamento, desde 22/12/2026): o parceiro busca em TODAS
        # as bases da pasta dele, e só em até 3; a cópia velha tomaria a vaga de uma base nova
        pasta_kb = ensure_partner_workspace(pid) / "knowledge_bases"
        manter = {f"gestor-{b}" for b in [ch, *compartilhadas(plano[ch])]}  # todas as do manifesto, mesmo as que não foram refeitas agora
        for velha in [d for d in pasta_kb.glob("gestor-*") if d.is_dir() and d.name not in manter]:
            shutil.rmtree(velha)
            cfg_kb = pasta_kb / "kb_config.json"
            if cfg_kb.exists():
                d = json.loads(cfg_kb.read_text(encoding="utf-8")); d.get("knowledge_bases", {}).pop(velha.name, None)
                cfg_kb.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
            print(pid, "tirou a base antiga", velha.name, flush=True)
        print(pid, "bases", ", ".join(bases), "e alma atualizadas", flush=True)


def trocar_modelo(a):
    """Grava o modelo nos quatro parceiros do gestor. Se ele não está no catálogo, cadastra no mesmo perfil (provedor e chave) do padrão. O padrão do administrador não muda."""
    from deeptutor.services.config.model_catalog import ModelCatalogService
    from deeptutor.services.partners import get_partner_manager
    if not a.modelo or ":" in a.modelo:
        raise SystemExit("use: modelo --modelo gpt-4.1-mini")
    mid = "llm-model-" + re.sub(r"[^a-z0-9]+", "-", a.modelo.lower()).strip("-"); ref = {}

    def cadastrar(cat):
        llm = cat["services"]["llm"]
        perfil = next(p for p in llm["profiles"] if p["id"] == llm["active_profile_id"])
        m = next((m for m in perfil["models"] if m["model"] == a.modelo), None)
        if m is None:
            m = {"id": mid, "name": a.modelo, "model": a.modelo}; perfil["models"].append(m)
        ref.update(profile_id=perfil["id"], model_id=m["id"])
    ModelCatalogService.get_instance().update(cadastrar)
    m = get_partner_manager(); plano = _plano()
    for ch in a.chaves.split(",") if a.chaves else list(plano):
        pid = plano[ch]["id"]; cfg = m.load_config(pid)
        if cfg is None:
            raise SystemExit(f"{pid}: parceiro não existe")
        cfg.llm_selection = dict(ref); m.save_config(pid, cfg)
        print(pid, a.modelo, ref)


def _resumo_da_conferencia(qs):
    """Quantas respostas tiveram número sem fonte na primeira passada e quantas ainda tinham no fim."""
    com = [q for q in qs if q.get("conferencia")]
    if not com:
        return
    primeira = [q for q in com if q["conferencia"][0]["sem_fonte"]]
    fim = [q for q in com if q["conferencia"][-1]["sem_fonte"]]
    print(f"conferência: {len(com)} respostas conferidas; com número sem fonte na 1ª passada: {len(primeira)}; no fim: {len(fim)}")
    for q in primeira:
        for c in q["conferencia"]:
            nums = "; ".join(f"{s['numero']} ({s['motivo']}{': ' + ', '.join(s['redes']) if s['redes'] else ''})" for s in c["sem_fonte"])
            print(f"  {q['id']} passada {c['passada']} {c['acao']}: {nums or 'ok'}")


async def rodar(a):
    from deeptutor.partners.bus.events import InboundMessage
    from deeptutor.services.partners import PartnerTurnOptions, get_partner_manager
    m = get_partner_manager(); plano = _plano()
    qs = perguntas(); usados = set()
    from deeptutor.services.model_selection import runtime as sel
    resolver = sel.resolve_llm_runtime_config
    def com_modelo(*x, **k):
        r = resolver(*x, **k)
        if a.modelo and ":" not in a.modelo:
            r = r.model_copy(update={"model": a.modelo}) if hasattr(r, "model_copy") else __import__("dataclasses").replace(r, model=a.modelo)
        usados.add(r.model)
        return r
    sel.resolve_llm_runtime_config = com_modelo  # só neste processo
    if a.so:
        pedidos = {f"{b.split(':')[0]}:{n}" for b in a.so.split(";") for n in b.split(":")[1].split(",")}
        qs = [q for q in qs if q["id"] in pedidos]
    # ligar e desligar o parceiro regrava o config.yaml; guardo e devolvo para o modelo do teste não ficar nele
    cfgs = {f: f.read_bytes() for ch in {q["parceiro"] for q in qs} for f in [RAIZ / "data" / "partners" / plano[ch]["id"] / "config.yaml"]}
    for ch in {q["parceiro"] for q in qs}:
        await m.start_partner(plano[ch]["id"])
        if a.modelo:
            cfg = m._partners[plano[ch]["id"]].config
            if ":" in a.modelo:
                perfil, _, mid = a.modelo.partition(":")
                cfg.llm_selection = {"profile_id": perfil, "model_id": mid}
            else:  # nome solto: provedor e chave do padrão, outro modelo; o campo config.model do parceiro é ignorado pelo DeepTutor
                cat = json.loads((RAIZ / "data" / "user" / "settings" / "model_catalog.json").read_text(encoding="utf-8"))["services"]["llm"]
                cfg.llm_selection = {"profile_id": cat["active_profile_id"], "model_id": cat["active_model_id"]}
    sem = asyncio.Semaphore(a.paralelo); saida = RAIZ / "build" / "gestor-testes" / f"{a.saida}.json"; saida.parent.mkdir(parents=True, exist_ok=True)

    async def uma(q):
        async with sem:
            t = time.time(); ferr = []
            async def ev(e):
                tipo = str(getattr(getattr(e, "type", ""), "value", getattr(e, "type", "")))
                if tipo in ("tool_call", "tool_result", "sources", "error"):
                    md = getattr(e, "metadata", None) or {}
                    item = {"tipo": tipo, "texto": str(getattr(e, "content", ""))[:12000], "dados": str(md)[:4000]}
                    if tipo == "sources":  # a lista inteira de trechos, sem cortar: base e arquivo de cada um
                        item["trechos"] = [f"{x.get('kb_name', '')}:{x.get('title', '')}" for x in (md.get("sources") or []) if isinstance(x, dict)]
                    ferr.append(item)
                elif tipo == "progress" and (getattr(e, "metadata", None) or {}).get("trace_kind") == "conferencia_numeros":
                    q.setdefault("conferencia", []).append(e.metadata["conferencia"])
            pid = plano[q["parceiro"]]["id"]; s = uuid.uuid4().hex[:10]
            try:
                q["resposta"] = await asyncio.wait_for(m._partners[pid].runner.process_message(InboundMessage(channel="web", sender_id="web", chat_id=s, content=q["pergunta"], session_key_override=f"teste-{s}"), on_event=ev, options=PartnerTurnOptions(persist=False, allow_commands=False)), 240)
            except Exception as e:  # noqa: BLE001
                q["resposta"] = ""; q["erro"] = f"{type(e).__name__}: {e}"[:300]
            if q["resposta"].startswith("Sorry, the turn failed"):  # o DeepTutor devolve a falha como texto
                q["erro"], q["resposta"] = q["resposta"][:300], ""
            q["ferramentas"] = ferr; q["segundos"] = round(time.time() - t, 1)
            print(q["id"], q["parceiro"], q["segundos"], "ERRO " + q["erro"] if q.get("erro") else len(q["resposta"]), flush=True)
    await asyncio.gather(*(uma(q) for q in qs))
    saida.write_text(json.dumps(qs, ensure_ascii=False, indent=1, default=str), encoding="utf-8"); print(saida, "| modelo:", ", ".join(sorted(usados)) or "padrão do administrador")
    _resumo_da_conferencia(qs)
    for ch in {q["parceiro"] for q in qs}:
        await m.stop_partner(plano[ch]["id"], preserve_auto_start=True)
    for f, b in cfgs.items():
        f.write_bytes(b)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("acao", choices=["listar", "criar", "atualizar", "modelo", "rodar"]); ap.add_argument("--so"); ap.add_argument("--paralelo", type=int, default=6); ap.add_argument("--saida", default="rodada"); ap.add_argument("--modelo"); ap.add_argument("--chaves"); ap.add_argument("--so-alma", action="store_true")
    a = ap.parse_args()
    if a.acao == "rodar" and not a.modelo:
        a.modelo = MODELO_DE_TESTE  # testes no mini por custo; para outro, passe --modelo
    if a.acao == "listar":
        [print(q["id"], q["parceiro"], "|", q["pergunta"], "|", q["esperado"][:60]) for q in perguntas()]
    elif a.acao == "atualizar":
        atualizar(a)
    elif a.acao == "modelo":
        trocar_modelo(a)
    else:
        asyncio.run(criar() if a.acao == "criar" else rodar(a))
