#!/usr/bin/env python3
"""Gera todos os .md de finanças da educação, de um município ou de todos os de Alagoas, em uma chamada. Só leitura no banco.

Uso (de qualquer pasta):
  gerar_financas.py PASTA IBGE [IBGE ...]     um ou mais municípios, em PASTA/<ibge>-<nome>-<tema>.md
  gerar_financas.py PASTA todos               os 102 municípios de Alagoas
  gerar_financas.py --conferir                refaz os arquivos das redes já publicadas e diz se algo mudou; não grava nada na base
Os dados são lidos uma vez e reaproveitados. Se um arquivo falhar, os outros continuam e a falha aparece no fim (saída 1).
Fora de Alagoas: ver "O que muda em outro Estado" em specs/20261219-1100-base-de-achados/TODO_FINANCAS.md.
"""
import contextlib, functools, io, os, re, sys, tempfile, traceback, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import financiamento_potencial as fp
fp.q = functools.lru_cache(maxsize=None)(fp.q)  # antes dos outros imports: todos usam esta mesma consulta com memória
import financiamento_retro_perspectiva as retro, fnde_repasses as fnde, gastos_educacao as gastos, gestao_desigualdade as gestao, receita_por_desempenho as desemp, vaar_oficial as vaar

TEMAS = {"financiamento-potencial-receita": fp, "receita-por-desempenho": desemp, "repasses-fnde": fnde, "participacao-saeb-vaar": vaar,
         "financiamento-retrospectiva-perspectivas": retro, "gastos-educacao": gastos, "gestao-desigualdade": gestao}
G = Path(__file__).resolve().parents[3] / "conhecimento" / "gestor"


def apelido(nome):
    s = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s.replace("'", "")).strip("-")


def gerar(pasta, codigos, nomes):
    falhas = []
    for c in codigos:
        for tema, mod in TEMAS.items():
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    mod.municipio(c, nomes[c], str(pasta / f"{c}-{fp.ARQ[c]}-{tema}.md"))
            except BaseException as e:  # noqa: BLE001  inclui SystemExit dos geradores
                if isinstance(e, KeyboardInterrupt):
                    raise
                t = traceback.extract_tb(e.__traceback__)[-1]
                falhas.append((tema, c, nomes[c], f"{type(e).__name__}: {e} ({os.path.basename(t.filename)}:{t.lineno})"))
    return falhas


def main():
    a = sys.argv[1:]
    if not a or (a[0] != "--conferir" and len(a) < 2):
        raise SystemExit(__doc__)
    nomes = {int(r["c"]): r["nome"] for r in fp.q("select codigo_ibge c, nome from observatorio.municipios where uf='AL'")}
    pub = list(fp.ARQ); fp.ARQ.update({c: apelido(n) for c, n in nomes.items()})
    for mod in {fp, desemp, fnde, gestao}:  # carregar() monta tudo do zero a cada município
        if hasattr(mod, "carregar"):
            mod.carregar = functools.lru_cache(maxsize=None)(mod.carregar)
    gastos.ler = functools.lru_cache(maxsize=None)(gastos.ler); gestao.financas = fp.carregar
    if a[0] == "--conferir":
        with tempfile.TemporaryDirectory() as d:
            falhas = gerar(Path(d), pub, nomes); dif = 0
            for f in sorted(Path(d).glob("*.md")):
                alvo = next(G.glob(f"*/{f.name}"), None)
                if not alvo or alvo.read_text(encoding="utf-8") != f.read_text(encoding="utf-8"):
                    dif += 1; print("mudou:" if alvo else "não publicado:", f.name)
            print(f"{len(pub)} redes, {dif} arquivos diferentes dos publicados")
            if dif:
                falhas = falhas or [("conferência", 0, "", f"{dif} diferentes")]
    else:
        pasta = Path(a[0]); pasta.mkdir(parents=True, exist_ok=True)
        cods = sorted(nomes) if a[1] == "todos" else [int(x) for x in a[1:]]
        if fora := [c for c in cods if c not in nomes]:
            raise SystemExit(f"código fora de Alagoas ou inexistente: {fora}")
        falhas = gerar(pasta, cods, nomes); print(f"{len(cods)} municípios, {len(cods) * len(TEMAS) - len(falhas)} arquivos em {pasta}")
    for f in falhas:
        print("FALHOU", *f)
    raise SystemExit(1 if falhas else 0)


main()
