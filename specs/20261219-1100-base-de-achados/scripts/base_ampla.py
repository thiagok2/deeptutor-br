#!/usr/bin/env python3
"""Base ampla dos municípios (spec specs/20261222-1313-base-ampla-municipios): uma ficha por rede municipal do estado,
os arquivos do estado e o panorama que vai para a base comum. Tudo gerado do banco, pelas mesmas funções do Observatório.

Uso (só lê o banco):
  PYTHONPATH=<sis2tea-backend> python3 base_ampla.py [--uf AL] [--banco postgresql://localhost/edutrilha] [--so 2705507]

A ficha é escrita para o gestor que pergunta: como estamos, o que aconteceu, com quem nos comparamos, o que fazer e com
quem aprender. Regras do Observatório: só comparação relativa (o total em reais vai ao lado), ano e fonte em cada número,
ausente não é zero, estimativa é faixa e não promessa, resultado fora do comum leva "a conferir".
Arquivo que não mudou não é regravado; a data da ficha é a da última carga do banco, não a da execução.
"""
from __future__ import annotations

import argparse
import math
import os
import statistics
import sys
import unicodedata

from app.observatorio import comparar, contexto, db, plano
from app.observatorio.a_conferir import EDICAO, LIMITES  # a regra do "a conferir" mora no backend
from app.observatorio.db import cursor

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
UFS = {"AL": ("27", "Alagoas")}

# ---------------------------------------------------------------- formato


def br(v: float, casas: int = 1) -> str:
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def reais(v: float) -> str:
    return f"R$ {br(v, 0)}"


def curto(v: float) -> str:
    a = abs(v)
    if a >= 1e9:
        return f"R$ {br(v / 1e9, 1)} bi"
    if a >= 1e6:
        return f"R$ {br(v / 1e6, 1)} mi"
    if a >= 1e3:
        return f"R$ {br(v / 1e3, 0)} mil"
    return reais(v)


def faixa(a: float, b: float) -> str:
    return curto(a) if curto(a) == curto(b) else f"{curto(a)} a {curto(b)}"


def pct(v: float, casas: int = 0) -> str:
    return f"{br(v, casas)}%"


def sinal(v: float, casas: int = 1, unidade: str = "") -> str:
    return ("+" if v > 0 else "−" if v < 0 else "±") + br(abs(v), casas) + unidade


def ordinal(n: int) -> str:
    return f"{n}º"


def minusc(t: str) -> str:
    """Primeira letra minúscula, sem mexer em sigla (Ideb, VAAR, ICMS, Fundeb)."""
    return t if len(t) < 2 or t[1].isupper() or t.split()[0].rstrip(":,") in ("Ideb", "Fundeb", "Saeb") else t[0].lower() + t[1:]


def curto_rot(k: str) -> str:
    return ROTULO[k].split(" (")[0]


def slug(nome: str) -> str:
    s = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()
    return "-".join("".join(ch if ch.isalnum() else " " for ch in s).split())


# ---------------------------------------------------------------- indicadores

# chave, rótulo, formato, direção (+1 maior é melhor, −1 menor é melhor, 0 só contexto), fonte
INDICADORES = [
    ("ideb_ai", "Ideb anos iniciais (2025)", "dec", +1, "Inep"),
    ("ideb_ai_mud", "Mudança do Ideb anos iniciais, 2019 a 2025", "mud", +1, "Inep"),
    ("ideb_af", "Ideb anos finais (2025)", "dec", +1, "Inep"),
    ("ideb_af_mud", "Mudança do Ideb anos finais, 2019 a 2025", "mud", +1, "Inep"),
    ("adequado_5", "Aprendizado adequado no 5º ano (Saeb 2025, média de LP e MT)", "pct", +1, "Saeb/Inep"),
    ("adequado_9", "Aprendizado adequado no 9º ano (Saeb 2025, média de LP e MT)", "pct", +1, "Saeb/Inep"),
    ("alfabetizacao", "Alunos alfabetizados no 2º ano", "pct", +1, "Indicador Criança Alfabetizada/Inep"),
    ("distorcao", "Distorção idade-série no fundamental", "pct1", -1, "Inep"),
    ("creche", "Crianças de 0 a 3 anos na creche", "pct", +1, "Censo Escolar e IBGE"),
    ("pre_escola", "Crianças de 4 e 5 anos na pré-escola", "pct", +1, "Censo Escolar e IBGE"),
    ("tempo_integral", "Tempo integral nos anos iniciais (rede municipal)", "pct", +1, "Censo Escolar"),
    ("formacao_ai", "Aulas com formação adequada, anos iniciais", "pct", +1, "Inep"),
    ("formacao_af", "Aulas com formação adequada, anos finais", "pct", +1, "Inep"),
    ("vaar_aluno", "VAAR por aluno, 2025 e 2026", "reais", +1, "FNDE"),
    ("perda_aluno", "VAAR que deixou de entrar por aluno, 2025 e 2026", "reais", -1, "estimativa EduTrilha pela regra do VAAR"),
    ("gasto_aluno", "Gasto com educação por aluno (2025)", "reais", 0, "Tesouro/Siconfi"),
    ("fundeb_aluno", "Fundeb por aluno (2025)", "reais", 0, "Tesouro Nacional"),
    ("receita_hab", "Receita corrente por habitante (2025)", "reais", 0, "Siconfi"),
    ("alunos_turma", "Alunos por turma", "dec", 0, "Censo Escolar"),
    ("renda", "Renda por habitante, por mês (2022)", "reais", 0, "Censo IBGE"),
    ("cadunico", "Pessoas no CadÚnico", "pct", 0, "MDS"),
]
ROTULO = {k: r for k, r, *_ in INDICADORES}
RESULTADO = {"ideb_ai", "ideb_ai_mud", "ideb_af", "ideb_af_mud", "adequado_5", "adequado_9"}


NOTA_100 = {
    "creche": "Passa de 100% porque a conta divide as matrículas de hoje pela população do Censo 2022, e a escola também recebe crianças de outros municípios.",
    "pre_escola": "Passa de 100% porque a conta divide as matrículas de hoje pela população do Censo 2022, e a escola também recebe crianças de outros municípios.",
    "cadunico": "Passa de 100% porque o cadastro de hoje é dividido pela população do Censo 2022.",
}


def nota_100(k: str, v: float | None) -> str:
    return f" {NOTA_100[k]}" if k in NOTA_100 and v is not None and v > 100 else ""


# Indicadores que o "a conferir" atinge: o Ideb e o Saeb da própria rede.
DO_SAEB = {"ideb_ai", "ideb_af", "ideb_ai_mud", "ideb_af_mud", "adequado_5", "adequado_9"}


def aviso_conferir(t: str | None) -> str | None:
    """O aviso do backend, sem soar como elogio: número fora do comum não é prova de qualidade (teste de 22/12/2026)."""
    if not t:
        return t
    return t.replace("Menos de 2% das redes municipais do país chegaram a esse ponto. O número é o que o Inep publicou; confira com a rede antes de usar.",
                     "É um número fora do padrão (menos de 2% das redes municipais do país chegam a ele) e pode ter erro: não é prova de qualidade, "
                     "não diz se a rede é melhor ou pior que as outras e não entra em ranking. É o que o Inep publicou e precisa ser conferido com o Inep e com a rede antes de usar.")


def marca_conferir(r: dict, k: str) -> str:
    return " Resultado a conferir." if r.get("a_conferir") and k in DO_SAEB else ""


def valor_fmt(chave: str, v: float | None) -> str:
    if v is None:
        return "sem dado"
    f = next(i[2] for i in INDICADORES if i[0] == chave)
    return {"dec": br(v, 1), "mud": sinal(v), "pct": pct(v), "pct1": pct(v, 1), "reais": reais(v)}[f]


def _linha(c: dict, k: str) -> float | None:
    return (c["linhas"].get(k) or {}).get("valor")


def _media(*vs):
    vs = [v for v in vs if v is not None]
    return sum(vs) / len(vs) if len(vs) == 2 else None


def metricas(c: dict, it: dict | None) -> dict[str, float | None]:
    it = it or {}
    alunos = it.get("alunos")
    rec = (it.get("recebido_2025") or 0) + (it.get("recebido_2026") or 0)
    perda = ((it.get("perda_min") or 0) + (it.get("perda_max") or 0)) / 2
    dif = lambda a, b: (a - b) if a is not None and b is not None else None  # noqa: E731
    return {
        "ideb_ai": it.get("ideb_2025"), "ideb_ai_mud": dif(it.get("ideb_2025"), it.get("ideb_2019")),
        "ideb_af": it.get("ideb_af_2025"), "ideb_af_mud": dif(it.get("ideb_af_2025"), it.get("ideb_af_2019")),
        "adequado_5": it.get("adequado_5_2025"), "adequado_9": _media(_linha(c, "saeb_9_lp"), _linha(c, "saeb_9_mt")),
        "alfabetizacao": _linha(c, "alfabetizacao"), "distorcao": _linha(c, "distorcao"),
        "creche": _linha(c, "creche"), "pre_escola": _linha(c, "pre_escola"), "tempo_integral": _linha(c, "tempo_integral"),
        "formacao_ai": _linha(c, "formacao_ai"), "formacao_af": _linha(c, "formacao_af"),
        "vaar_aluno": rec / alunos if alunos else None, "perda_aluno": perda / alunos if alunos and it else None,
        "gasto_aluno": _linha(c, "gasto_por_aluno"), "fundeb_aluno": _linha(c, "fundeb_por_aluno"),
        "receita_hab": _linha(c, "receita_por_habitante"), "alunos_turma": _linha(c, "alunos_por_turma"),
        "renda": _linha(c, "renda"), "cadunico": _linha(c, "cadunico"),
    }


class Estado:
    """As redes do estado, com as métricas de cada uma, para posição, mediana e pares."""

    def __init__(self, redes: list[dict]):
        self.redes = redes  # cada uma: codigo, nome, m (métricas), a_conferir, alunos
        self.por = {r["codigo"]: r for r in redes}
        self.n = len(redes)

    def valores(self, k: str) -> list[float]:
        return [r["m"][k] for r in self.redes if r["m"][k] is not None]

    def mediana(self, k: str) -> float | None:
        v = self.valores(k)
        return statistics.median(v) if v else None

    def posicao(self, k: str, v: float | None) -> tuple[int, int] | None:
        """Posição (1 = melhor; nos de contexto, 1 = maior) entre as redes com dado."""
        if v is None:
            return None
        vs = self.valores(k)
        d = next(i[3] for i in INDICADORES if i[0] == k)
        acima = sum(1 for x in vs if (x < v if d < 0 else x > v))
        return acima + 1, len(vs)

    def pares(self, r: dict, k: str, quantos: int = 2) -> list[dict]:
        """Redes de perfil parecido (renda e tamanho da rede) que estão à frente no indicador. Fora: as "a conferir"."""
        d = next(i[3] for i in INDICADORES if i[0] == k)
        v, renda, alunos = r["m"][k], r["m"]["renda"], r["alunos"]
        if v is None or not d or not renda or not alunos:
            return []
        for folga in (0.25, 0.4):
            cand = [o for o in self.redes if o is not r and not o["a_conferir"] and o["m"][k] is not None and o["m"]["renda"] and o["alunos"]
                    and abs(o["m"]["renda"] / renda - 1) <= folga and 0.4 <= o["alunos"] / alunos <= 2.5 and (o["m"][k] - v) * d > 0]
            if len(cand) >= quantos:
                break
        cand.sort(key=lambda o: (-(o["m"][k] * d), o["nome"]))
        return cand[:quantos]


# ---------------------------------------------------------------- partes da ficha

ALAVANCAS = {
    "estimativa_2027": "VAAR de 2027", "icms_alfabetizacao": "ICMS educacional: alfabetização no 2º ano",
    "icms_ideb": "ICMS educacional: Ideb do 5º e do 9º ano", "fundeb_pre_escola": "Fundeb: vagas de pré-escola",
    "fundeb_creche": "Fundeb: vagas de creche", "fundeb_integral": "Fundeb: alunos em tempo integral",
    "icms_integral": "ICMS educacional: tempo integral", "icms_creche": "ICMS educacional: creche",
    "icms_pre_escola": "ICMS educacional: pré-escola", "adequado_todos": "VAAR: mais alunos no aprendizado adequado",
    "adequado_vulneraveis": "VAAR: aprendizado dos alunos mais vulneráveis", "adequado_media": "VAAR: aprendizado dos demais alunos",
    "abandono": "VAAR: reduzir o abandono", "participacao": "VAAR: todos os alunos no Saeb", "aprovacao": "VAAR: aprovação com aprendizagem",
    "situacao_final": "VAAR: informar a situação final de cada aluno no Censo", "manter": "VAAR: manter o resultado",
}
SITUACAO_2027 = {"habilitada": "habilitada ao VAAR", "sem_vaar": "fora do VAAR (falta cumprir condição)"}


def serie(pontos: list[tuple[int, float]], fmt) -> str:
    return " · ".join(f"{a}: {fmt(v)}" for a, v in pontos)


def retrato(r: dict, est: Estado) -> list[str]:
    nome, m = r["nome"], r["m"]
    fortes, fracos = [], []
    for k, rot, _f, d, _fonte in INDICADORES:
        if not d:
            continue
        p = est.posicao(k, m[k])
        if not p:
            continue
        pos, n = p
        if pos <= math.ceil(n / 4):
            fortes.append((pos / n, k, pos, n))
        elif pos > n - math.ceil(n / 4):
            fracos.append(((n - pos) / n, k, pos, n))
    fortes.sort(), fracos.sort()
    linhas = [f"- **Em uma frase:** {frase(r, est)}"]
    porte = r["alunos"]
    mat = (r.get("series") or {}).get("matriculas_basica_municipal") or {}
    ult = max(mat) if mat else None
    linhas.append(f"- **Rede:** " + (f"{br(mat[ult], 0)} matrículas na rede municipal (Censo Escolar {ult})" if ult else "matrículas da rede municipal não estão no banco")
                  + (f"; {br(porte, 0)} alunos contados no VAAR de 2026 (base do 'por aluno' do VAAR, FNDE)" if porte else "")
                  + (f", em um município de {br(r['populacao'], 0)} habitantes (Censo 2022)" if r.get("populacao") else "") + ".")
    if r["a_conferir"]:  # resultado a conferir não vira destaque nem posição (teste de 22/12/2026: "1º lugar" virou elogio)
        fortes = [x for x in fortes if x[1] not in DO_SAEB]
    if fortes:
        linhas.append(f"- **Onde {nome} se destaca entre as {est.n} redes municipais do estado:** " + "; ".join(
            f"{minusc(curto_rot(k))}, {valor_fmt(k, m[k])} ({ordinal(pos)} de {n})" for _, k, pos, n in fortes[:4]) + ".")
    if fracos:
        linhas.append(f"- **Onde {nome} mais precisa avançar:** " + "; ".join(
            f"{minusc(curto_rot(k))} ({ordinal(pos)} de {n})" for _, k, pos, n in fracos[:3]) + ". Lista completa em 'deficiências'.")
    if not fortes and not fracos:
        linhas.append(f"- **Posição:** {nome} fica no meio do estado em quase todos os indicadores (nenhum entre os 25% de cima ou de baixo).")
    if r["a_conferir"]:
        linhas.append(f"- **Atenção:** {r['a_conferir']}")
    return linhas


def _faixa_pos(est: Estado, k: str, v) -> str | None:
    p = est.posicao(k, v)
    if not p:
        return None
    q = p[0] / p[1]
    return "entre os mais altos" if q <= 0.25 else "acima da mediana" if q <= 0.5 else "abaixo da mediana" if q <= 0.75 else "entre os mais baixos"


def frase(r: dict, est: Estado) -> str:
    """Resumo da rede, montado dos números: resultado, dinheiro que entra e a maior oportunidade."""
    nome, m, it = r["nome"], r["m"], r["item"] or {}
    partes = []
    res = _faixa_pos(est, "ideb_ai", m["ideb_ai"])
    if res and r["a_conferir"]:
        partes.append(f"Ideb dos anos iniciais de {br(m['ideb_ai'], 1)}, resultado a conferir, sem posição no estado até ser conferido")
    elif res:
        partes.append(f"Ideb dos anos iniciais {res} do estado ({br(m['ideb_ai'], 1)})")
    mud = m["ideb_ai_mud"]
    if mud is not None:
        partes.append("subiu desde 2019" if mud > 0.05 else "caiu desde 2019" if mud < -0.05 else "parado desde 2019")
    vaar = _faixa_pos(est, "vaar_aluno", m["vaar_aluno"])
    if vaar:
        partes.append(f"VAAR por aluno {vaar}")
    if it.get("perda_max"):
        partes.append(f"deixou de receber {faixa(it['perda_min'], it['perda_max'])} do VAAR em 2025 e 2026")
    top = r.get("maior_alavanca")
    txt = "; ".join(partes) + "." if partes else "Poucos dados de resultado no banco."
    txt = txt[0].upper() + txt[1:]
    if top:
        txt += f" A maior oportunidade de dinheiro estimada é {minusc(top[0])} ({top[1]} por ano)."
    return txt



POR_ALUNO = {"abandono": "para cada aluno que deixa de abandonar a escola", "situacao_final": "para cada aluno com a situação final informada",
             "participacao": "para cada aluno a mais no Saeb", "aprovacao": "para cada aluno a mais aprovado, com aprendizagem",
             "adequado_todos": "para cada aluno que chega ao adequado", "adequado_vulneraveis": "para cada aluno vulnerável que chega ao adequado",
             "adequado_media": "para cada aluno que chega ao adequado, fora dos mais vulneráveis"}


RECURSO = {
    "permanencia": "Gestão Escolar (frequência, abandono e a situação final de cada aluno no Censo, que contam na permanência)",
    "aprendizagem": "Avaliação e Tutor (achar e treinar as habilidades que faltam, a começar pelos alunos mais atrás)",
}
OBS = "https://edutrilha.com.br/observatorio"  # endereço público do Observatório (rotas em sis2tea-frontend/src/observatorio/Observatorio.tsx)


def obs(cod: str, aba: str = "") -> str:
    """Link da tela do município no Observatório: '' Resultados, '/rede', '/demografia', '/financiamento', '/plano'."""
    return f"{OBS}/municipio/{cod}{aba}"


def telas(nome: str, cod: str) -> str:
    return (f"[Resultados]({obs(cod)}), [Rede e profissionais]({obs(cod, '/rede')}), [Demografia]({obs(cod, '/demografia')}), "
            f"[Financiamento]({obs(cod, '/financiamento')}) e [Plano de ganho]({obs(cod, '/plano')})")


PASSO_ESCOLAS = ("**Próximo passo:** começar por estas escolas, que mudam o indicador mais rápido, sem deixar as 'muito atrás' sem apoio, porque o VAAR mede a desigualdade. "
                 "No EduTrilha Tutor, a Avaliação acha as habilidades que faltam em cada escola e turma, e o Tutor treina cada aluno. "
                 "No Observatório EduTrilha, a tela Plano de ganho mostra as escolas por grupo.")


def passo_vaar(falas: str) -> str:
    """Próximo passo depois do VAAR que deixou de entrar: a parte que não melhorou, o recurso do EduTrilha e a tela do Observatório."""
    recs = ([RECURSO["permanencia"]] if "permanência" in falas else []) + ([RECURSO["aprendizagem"]] if "aprendizagem" in falas else [])
    if not recs:
        return ""
    return (f" **Próximo passo:** agir na parte que não melhorou, para não perder de novo. No EduTrilha Tutor: {' e '.join(recs)}. "
            "No Observatório EduTrilha, a tela Plano de ganho mostra o que entrou, o que deixou de entrar e as alavancas.")


def deficiencias(r: dict, c: dict, p: dict, est: Estado) -> list[str]:
    """Tudo o que põe a rede atrás: indicador na metade de baixo do estado, mínimo legal, VAAR que não entrou, condição de 2027."""
    nome, m, it, out = r["nome"], r["m"], r["item"] or {}, []
    if r["a_conferir"]:
        out.append(f"- **Resultado a conferir:** {r['a_conferir'].removeprefix('A conferir: ')}")
    if it.get("perda_max"):
        out.append(f"- **VAAR que deixou de entrar em 2025 e 2026:** {faixa(it['perda_min'], it['perda_max'])} ({reais(m['perda_aluno'])} por aluno; "
                   f"a {sum(1 for x in est.valores('perda_aluno') if x > m['perda_aluno']) + 1}ª maior perda por aluno entre as {sum(1 for x in est.valores('perda_aluno') if x > 0)} redes do estado que perderam). "
                   + " ".join(a["fala"] for a in p.get("alavancas", []) if a["alavanca"] in ("perda_2025", "perda_2026"))
                   + passo_vaar(" ".join(a["fala"] for a in p.get("alavancas", []) if a["alavanca"] in ("perda_2025", "perda_2026"))))
    partes = [n for n, k in (("aprendizagem", "aprendizagem_2026"), ("permanência", "permanencia_2026")) if it.get(k) is False]
    if it and partes:
        out.append(f"- **Partes do VAAR não recebidas em 2026:** {' e '.join(partes)}. O VAAR paga duas metades, uma pela aprendizagem e outra pela permanência.")
    if it.get("situacao_2027") == "sem_vaar":
        out.append("- **Fora do VAAR em 2027:** falta cumprir condição de habilitação; o valor fica em jogo até cumprir.")
    for e in c.get("extras", []):
        if e["chave"] in MINIMOS and e["valor"] is not None:
            lim, texto, d = MINIMOS[e["chave"]]
            if not (e["valor"] >= lim if d > 0 else e["valor"] <= lim):
                out.append(f"- **{e['rotulo']} fora da lei ({e['ano']}):** {pct(e['valor'], 1)}; {texto}.")
    if m["pre_escola"] is not None and m["pre_escola"] < 100:
        out.append(f"- **Pré-escola, que é obrigatória:** {pct(m['pre_escola'])} das crianças de 4 e 5 anos matriculadas (todas as redes, 2025).")
    atras = []
    for k, rot, _f, d, _fonte in INDICADORES:
        pp = est.posicao(k, m[k]) if d else None
        if pp and pp[0] > pp[1] / 2 and k != "perda_aluno":
            atras.append((-(pp[0] / pp[1]), k, pp))
    atras.sort()
    if atras:
        out.append(f"- **Indicadores na metade de baixo das {est.n} redes do estado** (do mais atrás para o menos):")
        out += [f"  - {curto_rot(k)}: {valor_fmt(k, m[k])}, {ordinal(pp[0])} de {pp[1]}; mediana {valor_fmt(k, est.mediana(k))}." for _, k, pp in atras]
    return out or [f"- Nenhuma deficiência pelos critérios desta ficha: {nome} fica na metade de cima do estado em todos os indicadores com dado."]


def ja_ganhou(r: dict, c: dict, p: dict) -> list[str]:
    it, out = r["item"] or {}, []
    hist = {x["ano"]: x for x in p.get("historico", [])}
    rec = {a: hist[a]["recebido"] for a in (2023, 2024, 2025, 2026) if a in hist and hist[a]["recebido"] is not None}
    if not rec:
        return []
    tot, dois = sum(rec.values()), rec.get(2025, 0) + rec.get(2026, 0)
    out.append(f"- **Recebeu do VAAR de 2023 a 2026:** {curto(tot)} (valores do FNDE; 2026 é o previsto).")
    out.append(f"- **Recebeu em 2025 e 2026:** {curto(dois) if dois else 'nada'}" + (f"; por aluno, {reais(r['m']['vaar_aluno'])}" if r["m"]["vaar_aluno"] else "") + ".")
    gasto = (c["linhas"].get("gasto_por_aluno") or {}).get("total")
    if dois and gasto:
        out.append(f"- **Por ano, isso é {pct(100 * dois / 2 / gasto, 1)} do gasto com educação de 2025.**")
    if it:
        partes = ", ".join(f"{n} {'recebida' if it.get(k) else 'não recebida'}" for n, k in (("aprendizagem", "aprendizagem_2026"), ("permanência", "permanencia_2026")) if it.get(k) is not None)
        if partes:
            out.append(f"- **Partes do VAAR em 2026:** {partes}.")
    return out


def vaar_ano(p: dict) -> list[str]:
    h = p.get("historico") or []
    if not h:
        return []
    lin = []
    for x in h:
        partes = []
        if x["recebido"] is not None:
            partes.append(f"entrou {curto(x['recebido'])}" + (" (previsto pelo FNDE)" if x["previsto"] else " (FNDE)"))
        if x.get("perdido_max"):
            partes.append(f"deixou de entrar {faixa(x['perdido_min'], x['perdido_max'])} (estimativa)")
        if x.get("estimado_max"):
            partes.append(f"deve entrar {faixa(x['estimado_min'], x['estimado_max'])} (estimativa)")
        if x.get("em_jogo_max"):
            partes.append(f"em jogo {faixa(x['em_jogo_min'], x['em_jogo_max'])}, se cumprir a condição")
        if partes:
            lin.append(f"- **VAAR em {x['ano']}:** {'; '.join(partes)}.")
    return lin


def esforco(p: dict) -> list[str]:
    ls = []
    for a in p.get("alavancas", []):
        if a["alavanca"] in POR_ALUNO and a["alunos"] and a["valor_min"] is not None and a["valor_max"] is not None:
            ls.append(((a["valor_min"] + a["valor_max"]) / 2 / a["alunos"], a))
    ls.sort(key=lambda t: -t[0])
    return [f"{i}. **{ALAVANCAS.get(a['alavanca'], a['alavanca'])}:** {reais(v)} por ano {POR_ALUNO[a['alavanca']]}; {br(a['alunos'], 0)} alunos a alcançar; "
            f"todos: {faixa(a['valor_min'], a['valor_max'])} por ano." for i, (v, a) in enumerate(ls, 1)]

def passado(r: dict, c: dict, p: dict, est: Estado) -> list[str]:
    nome, out = r["nome"], []
    for etapa, rot, k in (("ANOS_INICIAIS", "anos iniciais", "ideb_ai_mud"), ("ANOS_FINAIS", "anos finais", "ideb_af_mud")):
        pts = [(l["edicao"], l["ideb"]) for l in c["ideb"] if l["etapa"] == etapa and l["ideb"] is not None]
        if pts:
            frase = f"- **Ideb dos {rot}:** {serie(pts, lambda v: br(v, 1))}."
            mud, med = r["m"][k], est.mediana(k)
            if mud is not None and med is not None:
                frase += f" De 2019 a 2025, {sinal(mud)} ponto; a mediana das redes do estado mudou {sinal(med)}."
            out.append(frase)
    for s, rot in (("saeb_5", "5º ano"), ("saeb_9", "9º ano")):
        lp, mt = c["series"].get(f"{s}_lp") or [], c["series"].get(f"{s}_mt") or []
        anos = sorted({x["ano"] for x in lp} & {x["ano"] for x in mt})
        if anos:
            dl, dm = {x["ano"]: x["valor"] for x in lp}, {x["ano"]: x["valor"] for x in mt}
            out.append(f"- **Aprendizado adequado no {rot} (Saeb, % dos alunos, português / matemática):** "
                       + " · ".join(f"{a}: {pct(dl[a])} / {pct(dm[a])}" for a in anos) + ".")
    h = [x for x in p.get("historico", []) if x["ano"] <= 2026 and x["recebido"] is not None]
    if h:
        txt = serie([(x["ano"], x["recebido"]) for x in h], curto)
        out.append(f"- **VAAR recebido (FNDE; 2026 é o previsto):** {txt}.")
        perdas = [x for x in p["historico"] if x.get("perdido_max")]
        if perdas:
            out.append("- **VAAR que deixou de entrar (estimativa pela regra):** " + " · ".join(f"{x['ano']}: {faixa(x['perdido_min'], x['perdido_max'])}" for x in perdas) + ".")
    g = c["series"].get("gasto_por_aluno") or []
    if len(g) >= 2:
        a, b = g[0], g[-1]
        out.append(f"- **Gasto com educação por aluno, em reais de 2025:** {reais(a['valor'])} em {a['ano']} e {reais(b['valor'])} em {b['ano']} "
                   f"({sinal(100 * (b['valor'] / a['valor'] - 1), 0, '%')} acima da inflação). Fonte: Tesouro/Siconfi.")
    rh = c["series"].get("receita_por_habitante") or []
    if len(rh) >= 2:
        a, b = rh[0], rh[-1]
        out.append(f"- **Receita corrente da prefeitura por habitante, em reais de 2025:** {reais(a['valor'])} em {a['ano']} e {reais(b['valor'])} em {b['ano']} "
                   f"({sinal(100 * (b['valor'] / a['valor'] - 1), 0, '%')}). Fonte: Siconfi.")
    if not out:
        out.append(f"- Não há série histórica no banco para {nome}.")
    return out


MINIMOS = {"aplicacao_mde_percentual": (25, "mínimo de 25% em MDE (manutenção e desenvolvimento do ensino) exigido pela Constituição", +1),
           "fundeb_remuneracao_percentual": (70, "mínimo de 70% do Fundeb no salário dos profissionais da educação, exigido pela lei do Fundeb", +1),
           "fundeb_sobra_percentual": (10, "a lei permite deixar até 10% para o ano seguinte", -1)}


def dinheiro(r: dict, c: dict, p: dict, est: Estado) -> list[str]:
    m, out = r["m"], []
    linhas = c["linhas"]
    for k, rot in (("gasto_aluno", "gasto_por_aluno"), ("fundeb_aluno", "fundeb_por_aluno"), ("receita_hab", "receita_por_habitante")):
        v = m[k]
        if v is None:
            continue
        t = (linhas.get(rot) or {}).get("total")
        med = est.mediana(k)
        out.append(f"- **{ROTULO[k]}:** {reais(v)}" + (f" (total {curto(t)})" if t else "") + (f"; mediana do estado {reais(med)}" if med else "") + ".")
    if m["vaar_aluno"] is not None:
        out.append(f"- **{ROTULO['vaar_aluno']}:** {reais(m['vaar_aluno'])}; mediana do estado {reais(est.mediana('vaar_aluno'))}.")
    fr = (linhas.get("fundeb_da_receita") or {}).get("valor")
    if fr is not None:
        out.append(f"- **Fundeb como parte da receita corrente da prefeitura (2025):** {pct(fr)}. É quanto a educação pesa no caixa do município.")
    fnde = linhas.get("fnde_por_aluno") or {}
    if fnde.get("valor") is not None:
        out.append(f"- **Repasses do FNDE por aluno ({fnde['ano']}):** {reais(fnde['valor'])} (merenda, transporte, salário-educação).")
    for e in c.get("extras", []):
        if e["chave"] in MINIMOS and e["valor"] is not None:
            lim, texto, d = MINIMOS[e["chave"]]
            ok = e["valor"] >= lim if d > 0 else e["valor"] <= lim
            out.append(f"- **{e['rotulo']} ({e['ano']}):** {pct(e['valor'], 1)}; {texto}: {'cumpre' if ok else '**não cumpre**'}. Fonte: Siope.")
    return out


def oportunidades(p: dict) -> list[str]:
    out = []
    for a in sorted(p.get("alavancas", []), key=lambda a: a["ordem"]):
        if a["alavanca"].startswith("perda_"):
            continue
        nome = ALAVANCAS.get(a["alavanca"], a["alavanca"])
        valor = f" ({faixa(a['valor_min'], a['valor_max'])} por ano)" if a["valor_min"] is not None and a["valor_max"] is not None and a["alavanca"] != "estimativa_2027" else ""
        rec = f" Recurso do EduTrilha que ajuda: {a['recurso']}." if a.get("recurso") else ""
        out.append(f"- **{nome}{valor}.** {a['fala']}{rec}")
    return out


def aprender(r: dict, est: Estado, fracos_primeiro: bool = True) -> list[str]:
    nome, out, vistos = r["nome"], [], set()
    alvo = []
    for k, _rot, _f, d, _fonte in INDICADORES:
        if d and r["m"][k] is not None:
            pos = est.posicao(k, r["m"][k])
            if pos:
                alvo.append((-(pos[0] / pos[1]), k))
    alvo.sort()
    for _, k in alvo:
        pares = est.pares(r, k)
        if not pares or k in vistos:
            continue
        vistos.add(k)
        nota = " Acima de 100%: a rede atende crianças de fora ou a população do Censo 2022 ficou para trás." if k in ("creche", "pre_escola") and any(o["m"][k] > 100 for o in pares) else ""
        rot = minusc(curto_rot(k))
        out.append((f"- **{nome}, com quem aprender em {rot}** ({nome}: {valor_fmt(k, r['m'][k])}): " + "; ".join(
            f"{o['nome']} está à frente, com {valor_fmt(k, o['m'][k])} ({br(o['alunos'], 0)} alunos no VAAR, renda {reais(o['m']['renda'])})" for o in pares) + "." + nota,
            rot, " e ".join(f"{o['nome']} ({valor_fmt(k, o['m'][k])})" for o in pares) + f", contra {valor_fmt(k, r['m'][k])} de {nome}"))
        if len(out) == 4:
            break
    return out


def comparacao(r: dict, parecidos: list[dict], est: Estado) -> list[str]:
    cols = ["ideb_ai", "ideb_af", "adequado_5", "alfabetizacao", "gasto_aluno", "vaar_aluno", "perda_aluno"]
    lin = []
    for o in [est.por[x["codigo"]] for x in parecidos if x["codigo"] in est.por]:
        marca = " (resultado a conferir)" if o["a_conferir"] else ""
        lin.append(f"- **{o['nome']}{marca}, comparada com {r['nome']}** ({br(o['alunos'], 0) if o['alunos'] else 'sem dado de'} alunos contados no VAAR; {r['nome']} tem {br(r['alunos'], 0) if r['alunos'] else 'sem dado'}): "
                   + "; ".join(f"{minusc(curto_rot(k))} {valor_fmt(k, o['m'][k])} ({r['nome']}: {valor_fmt(k, r['m'][k])})" for k in cols)
                   + f". Lado a lado no Observatório: [{r['nome']} e {o['nome']}]({OBS}/comparar/{r['codigo']}/{o['codigo']}).")
    lin.append(f"- **Mediana das redes municipais do estado, para comparar com {r['nome']}:** " + "; ".join(f"{minusc(curto_rot(k))} {valor_fmt(k, est.mediana(k))}" for k in cols) + ".")
    return lin


def perguntas(r: dict, c: dict, p: dict, est: Estado, pares_txt: list[str]) -> list[str]:
    nome, m, it = r["nome"], r["m"], r["item"] or {}
    q = []

    def add(pergunta, resposta):
        q.append(f"**{pergunta}**\n{resposta}\n")

    hist = {x["ano"]: x for x in p.get("historico", [])}
    rec = [(a, hist[a]["recebido"]) for a in (2023, 2024, 2025, 2026) if a in hist and hist[a]["recebido"] is not None]
    if rec:
        tot = sum(v for _, v in rec)
        add(f"Quanto {nome} recebeu do VAAR?", f"{curto(tot)} de 2023 a 2026 ({serie(rec, curto)}; 2026 é o previsto pelo FNDE). "
            + (f"Em 2025 e 2026 não recebeu nada: é uma das {sum(1 for x in est.valores('vaar_aluno') if x == 0)} redes do estado, entre {est.n}, que não receberam (mediana {reais(est.mediana('vaar_aluno'))})." if m["vaar_aluno"] == 0 else
               f"Em 2025 e 2026, {reais(m['vaar_aluno'])} por aluno: {ordinal(est.posicao('vaar_aluno', m['vaar_aluno'])[0])} lugar entre as {est.n} redes do estado (mediana {reais(est.mediana('vaar_aluno'))})." if m["vaar_aluno"] is not None else ""))
    if it.get("perda_max"):
        add(f"{nome} deixou de receber dinheiro do VAAR? Por quê?", f"Sim, pela estimativa da regra: {faixa(it['perda_min'], it['perda_max'])} em 2025 e 2026, "
            f"{reais(m['perda_aluno'])} por aluno. " + " ".join(a["fala"] for a in p.get("alavancas", []) if a["alavanca"] in ("perda_2025", "perda_2026"))
            + passo_vaar(" ".join(a["fala"] for a in p.get("alavancas", []) if a["alavanca"] in ("perda_2025", "perda_2026"))))
    elif it:
        add(f"{nome} deixou de receber dinheiro do VAAR?", "Pela estimativa da regra, não: a rede recebeu o que a regra permitia em 2025 e 2026.")
    e27 = next((a for a in p.get("alavancas", []) if a["alavanca"] == "estimativa_2027"), None)
    if e27:
        add(f"Quanto {nome} deve receber do VAAR em 2027?", e27["fala"].replace("As alavancas abaixo mostram", f"A seção 'oportunidades' desta ficha mostra") + f" Situação para 2027: {SITUACAO_2027.get(e27['situacao'], e27['situacao'])}.")
    melhores = sorted((a for a in p.get("alavancas", []) if a["valor_max"] and not a["alavanca"].startswith("perda_") and a["alavanca"] != "estimativa_2027"),
                      key=lambda a: -a["valor_max"])[:3]
    if melhores:
        add(f"O que {nome} pode fazer para ganhar mais dinheiro para a educação?", "As alavancas de maior valor: " + "; ".join(
            f"{minusc(ALAVANCAS.get(a['alavanca'], a['alavanca']))} ({faixa(a['valor_min'], a['valor_max'])} por ano)" for a in melhores)
            + ". São estimativas, não promessa." + (" Vaga nova e tempo integral também têm custo." if any(a["alavanca"].startswith(("fundeb_", "icms_integral", "icms_creche")) for a in melhores) else ""))
    if m["gasto_aluno"] is not None:
        pos = est.posicao("gasto_aluno", m["gasto_aluno"])
        add(f"{nome} gasta muito ou pouco por aluno?", f"{reais(m['gasto_aluno'])} por aluno em 2025: {ordinal(pos[0])} lugar entre {pos[1]} redes do estado, do maior gasto para o menor "
            f"(mediana {reais(est.mediana('gasto_aluno'))}). Gastar mais não é, sozinho, melhor nem pior: o que importa é o que o gasto compra.")
    ideb = [l for l in c["ideb"] if l["edicao"] == EDICAO]
    if ideb:
        txt = "; ".join(f"{'anos iniciais' if l['etapa'] == 'ANOS_INICIAIS' else 'anos finais'} {br(l['ideb'], 1)}" for l in sorted(ideb, key=lambda l: l['etapa'] != 'ANOS_INICIAIS'))
        resp = f"Ideb de 2025: {txt}."
        if m["ideb_ai_mud"] is not None:
            resp += f" Nos anos iniciais, {sinal(m['ideb_ai_mud'])} desde 2019 (mediana do estado {sinal(est.mediana('ideb_ai_mud'))})."
        if r["a_conferir"]:
            resp += " " + r["a_conferir"]
        add(f"Como está o Ideb de {nome}?", resp)
    if pares_txt:
        add(f"Com quem {nome} pode aprender?", f"Com redes de Alagoas de renda e número de alunos parecidos que estão à frente de {nome}, indicador por indicador: "
            + "; ".join(f"em {rot}, {detalhe}" for detalhe, rot in pares_txt)
            + f". Cada rede está à frente só no indicador citado. As redes de população parecida (seção 'com quem comparar') não estão necessariamente à frente de {nome}.")
    cmp = [x["nome"] for x in r["parecidos"]]
    if cmp:
        add(f"Com quais municípios comparar {nome}?", f"Pelo tamanho da população (Censo 2022), os mais parecidos no estado são {', '.join(cmp)}. "
            f"Parecido em tamanho não quer dizer melhor: para saber quem está à frente de {nome}, ver 'com quem aprender'. "
            "A seção 'com quem comparar' desta ficha põe os números lado a lado.")
    add(f"Onde vejo os dados de {nome} no Observatório EduTrilha?", f"Nas telas de {nome}: {telas(nome, r['codigo'])}.")
    return q


ETAPA_DO_IND = {"ideb_ai": "anos_iniciais", "ideb_ai_mud": "anos_iniciais", "adequado_5": "anos_iniciais",
                "ideb_af": "anos_finais", "ideb_af_mud": "anos_finais", "adequado_9": "anos_finais"}


def nao_se_sabe(r: dict) -> list[str]:
    """Ausente tem três sentidos, e a ficha diz qual: não se aplica (a rede não tem a etapa), não divulgado, ou não está no banco."""
    nao_aplica, faltam = [], []
    for k, *_ in INDICADORES:
        if r["m"][k] is not None:
            continue
        et = ETAPA_DO_IND.get(k)
        mat = (r.get("series") or {}).get(f"matriculas_{et}_municipal", {}).get(ULTIMO_CENSO) if et else None
        (nao_aplica if et and mat == 0 else faltam).append(ROTULO[k])
    out = []
    if nao_aplica:
        out.append(f"- **Não se aplica** (a rede municipal não tem alunos nessa etapa no Censo de {ULTIMO_CENSO}): {'; '.join(minusc(f) for f in nao_aplica)}.")
    if faltam:
        out.append(f"- **Não se sabe** (o dado não foi divulgado ou não está no banco; não quer dizer zero nem ruim): {'; '.join(minusc(f) for f in faltam)}. "
                   "Quando falta o Ideb, o motivo comum é participação baixa no Saeb ou poucos alunos na série avaliada.")
    return out or ["- Todos os indicadores desta ficha têm dado."]


# séries do Censo e de outras fontes, lidas direto do banco (sem conta: o valor publicado, ano a ano)
SERIES_CTX = [
    ("matriculas_basica_municipal", "Matrículas na rede municipal", "int"),
    ("matriculas_anos_iniciais_municipal", "Matrículas nos anos iniciais (rede municipal)", "int"),
    ("matriculas_anos_finais_municipal", "Matrículas nos anos finais (rede municipal)", "int"),
    ("matriculas_creche_municipal", "Matrículas de creche na rede municipal", "int"),
    ("matriculas_pre_escola_municipal", "Matrículas de pré-escola na rede municipal", "int"),
    ("matriculas_especial_classes_comuns_municipal", "Alunos da educação especial em classe comum", "int"),
    ("atendimento_creche_matriculas_percentual", "Crianças de 0 a 3 anos na creche (todas as redes)", "pct"),
    ("atendimento_pre_escola_matriculas_percentual", "Crianças de 4 e 5 anos na pré-escola (todas as redes)", "pct"),
    ("matriculas_tempo_integral_anos_iniciais_municipal_percentual", "Tempo integral, anos iniciais", "pct"),
    ("matriculas_tempo_integral_anos_finais_municipal_percentual", "Tempo integral, anos finais", "pct"),
    ("distorcao_idade_serie_fundamental_municipal_percentual", "Distorção idade-série no fundamental", "pct1"),
    ("alfabetizacao_alunos_percentual", "Alunos alfabetizados no 2º ano", "pct"),
    ("docentes_basica_municipal", "Professores da rede municipal", "int"),
    ("estabelecimentos_basica_municipal", "Escolas da rede municipal", "int"),
    ("turmas_basica_municipal", "Turmas da rede municipal", "int"),
]
ANOS = list(range(2019, 2026))


def ano_a_ano(series: dict) -> list[str]:
    linhas = []
    for ind, rot, f in SERIES_CTX:
        d = series.get(ind) or {}
        if not d:
            continue
        fmt = (lambda v: br(v, 0)) if f == "int" else (lambda v: pct(v, 1 if f == "pct1" else 0))
        linhas.append(f"- **{rot}:** " + serie(sorted(d.items()), fmt) + ".")
    return (["Fonte: Censo Escolar, IBGE e Inep. Ano que falta: sem dado."] + linhas) if linhas else []


GRUPOS = [("pouco_corte", "Por pouco do adequado", "até 5 pontos abaixo do corte de adequado do Saeb: são as que mais rápido mudam o indicador"),
          ("pouco_nivel", "Por pouco do próximo nível", "até 5 pontos abaixo do próximo nível do Saeb"),
          ("caminho", "No caminho", "entre 5 e 25 pontos abaixo do adequado"),
          ("muito_atras", "Muito atrás, com muito espaço para subir", "mais de 25 pontos abaixo do adequado: é onde o VAAR mede a desigualdade"),
          ("adequado", "Já no adequado", "média no adequado ou acima")]
ETAPA = {"ANOS_INICIAIS": "5º ano", "ANOS_FINAIS": "9º ano"}
DISC = {"LP": "português", "MT": "matemática"}


def r_nome(p: dict) -> str:
    return p.get("nome") or "a rede"


def escolas_txt(p: dict, linhas_c: dict) -> list[str]:
    out = []
    for et, rot, lim in (("ai", "anos iniciais", "6"), ("af", "anos finais", "5,5")):
        e, s_ = linhas_c.get(f"escolas_ideb_{et}") or {}, linhas_c.get(f"escolas_subiram_{et}") or {}
        if e.get("de"):
            frase = f"- **Escolas com Ideb {lim} ou mais nos {rot} ({e['ano']}):** {e['quantas']} de {e['de']} ({pct(e['valor'])})."
            if s_.get("de"):
                frase += f" Subiram desde {s_['desde']}: {s_['quantas']} de {s_['de']}."
            out.append(frase)
    esc = p.get("escolas") or []
    if esc:
        out += ["", f"Escolas de {r_nome(p)} pelo Saeb de 2025, em grupos pela distância do aprendizado adequado:"]
        for g, titulo, expl in GRUPOS:
            do_g = sorted((x for x in esc if x["grupo"] == g), key=lambda x: (x["falta"], x["nome"]))
            if not do_g:
                continue
            nomes = {x["codigo_inep"] for x in do_g}
            por_escola: dict[str, list] = {}
            for x in do_g:
                por_escola.setdefault(x["nome"], []).append(f"{ETAPA.get(x['etapa'], x['etapa'])} {DISC.get(x['disciplina'], x['disciplina'])}"
                                                           + (f", faltam {br(x['falta'], 1)}" if x["falta"] and x["falta"] > 0 else ""))
            corte = 12 if len(por_escola) > 14 else len(por_escola)
            itens = [f"{nome_escola(n)} ({'; '.join(v)})" for n, v in list(por_escola.items())[:corte]]
            mais = f"; e mais {len(por_escola) - corte}" if len(por_escola) > corte else ""
            out.append(f"- **{titulo}** ({expl}): {len(nomes)} {'escola' if len(nomes) == 1 else 'escolas'}. " + "; ".join(itens) + mais + "."
                       + (" " + PASSO_ESCOLAS if g == "pouco_corte" else ""))
        abaixo = {x["grupo"] for x in esc} - {"adequado"}
        if abaixo:
            comeco = ("começar pelas 'por pouco do adequado', que mudam o indicador mais rápido, sem deixar as 'muito atrás' sem apoio, porque o VAAR mede a desigualdade"
                      if "pouco_corte" in abaixo else "levar as que estão abaixo do adequado, a começar pelas mais perto, sem deixar as 'muito atrás' sem apoio, porque o VAAR mede a desigualdade")
            out.append(f"- **Próximo passo com essas escolas:** {comeco}. No EduTrilha Tutor, a Avaliação acha as habilidades que faltam em cada escola e turma, "
                       "e o Tutor treina cada aluno. No Observatório EduTrilha, a tela Plano de ganho mostra as escolas por grupo.")
        else:
            out.append("- **Próximo passo com essas escolas:** todas as que têm Saeb de 2025 já estão no adequado; o caminho é manter, conferir o resultado "
                       "quando ele estiver muito acima do comum e acompanhar as escolas sem Saeb. No Observatório EduTrilha, a tela Plano de ganho mostra as escolas por grupo.")
        out += ["", "O detalhe de cada escola (perfil, infraestrutura, Ideb ano a ano, Saeb e o que fazer) está na seção 'cada escola da rede', no fim desta ficha."]
    return out


ULTIMO_CENSO = 2025
ETAPAS = {"CRE": "creche", "PRE": "pré-escola", "AI": "anos iniciais", "AF": "anos finais", "EM": "ensino médio", "EJA": "EJA"}
FALTA = [("sem_agua_potavel", "água potável", True), ("sem_esgoto", "esgoto", True), ("sem_banheiro", "banheiro", True), ("sem_cozinha", "cozinha", True),
         ("tem_biblioteca_ou_leitura", "biblioteca ou sala de leitura", False), ("tem_quadra_esportes", "quadra de esportes", False),
         ("tem_internet_alunos", "internet para os alunos", False), ("tem_banheiro_acessivel", "banheiro acessível", False),
         ("tem_rampa", "rampa", False), ("tem_sala_atendimento_especial", "sala de atendimento especializado", False)]


def plural(n: float, um: str, varios: str) -> str:
    return f"{br(n, 0)} {um if round(n) == 1 else varios}"


def perfil_escola(c: dict | None) -> list[str]:
    if not c:
        return []
    out = []
    etapas = ", ".join(ETAPAS.get(e, e) for e in (c["etapas"] or "").split("+") if e)
    base = [x for x in [etapas, (c["localizacao"] or "").lower() or None,
                        plural(c["alunos"], "aluno", "alunos") if c["alunos"] else None,
                        f"{plural(c['turmas'], 'turma', 'turmas')} ({br(c['alunos_por_turma'], 1)} alunos por turma)" if c["turmas"] and c["alunos_por_turma"] else None,
                        plural(c["professores"], "professor", "professores") if c["professores"] else None,
                        f"nível socioeconômico (Inse) {c['inse_nivel']} de 8" if c["inse_nivel"] else None] if x]
    por_etapa = [f"{n} {br(c[k], 0)}" for k, n in (("matriculas_creche", "creche"), ("matriculas_pre_escola", "pré-escola"), ("matriculas_anos_iniciais", "anos iniciais"),
                                                    ("matriculas_anos_finais", "anos finais"), ("matriculas_eja", "EJA")) if c.get(k)]
    if por_etapa:
        base.append("matrículas por etapa: " + ", ".join(por_etapa))
    integ = sum(c.get(k) or 0 for k in ("matriculas_integral_creche", "matriculas_integral_pre_escola", "matriculas_integral_anos_iniciais", "matriculas_integral_anos_finais"))
    if integ:
        base.append(f"{br(integ, 0)} alunos em tempo integral")
    if base:
        out.append(f"- **Perfil (Censo {c['edicao']}):** {'; '.join(base)}.")

    infra = [f"{n} {br(c[k], 1)}" for k, n in (("infra_basico", "básica"), ("infra_pedagogico", "pedagógica"), ("infra_tecnologia", "tecnologia"),
                                                ("infra_esporte", "esporte"), ("infra_acessibilidade", "acessibilidade")) if c.get(k) is not None]
    falta = [n for k, n, ruim in FALTA if (c.get(k) is True if ruim else c.get(k) is False)]
    if infra or falta:
        out.append("- **Infraestrutura" + (f" (nota de 0 a 10):** {', '.join(infra)}." if infra else ":**") + (f" **Falta:** {', '.join(falta)}." if falta else " Não falta nenhum dos itens básicos olhados."))
    def duas(rot: str, ki: str, kf: str, casas: int) -> str | None:
        vi, vf = c.get(ki), c.get(kf)
        if vi is not None and vf is not None:
            return f"{rot} nos anos iniciais {pct(vi, casas)}; nos anos finais {pct(vf, casas)}"
        if vi is not None:
            return f"{rot} nos anos iniciais {pct(vi, casas)}"
        return f"{rot} nos anos finais {pct(vf, casas)}" if vf is not None else None
    prof = [x for x in [duas("aulas com formação adequada", "formacao_adequada_anos_iniciais", "formacao_adequada_anos_finais", 0),
                        f"regularidade dos professores {br(c['regularidade_docente'], 1)} de 5" if c.get("regularidade_docente") is not None else None,
                        duas("distorção idade-série", "distorcao_anos_iniciais", "distorcao_anos_finais", 1)] if x]
    if prof:
        out.append(f"- **Professores e trajetória:** {'; '.join(prof)}.")
    return out


def sem_avaliacao(cz: dict) -> str:
    """Por que a escola não tem Ideb nem Saeb, quando o Censo diz; senão, 'não se sabe'."""
    ai, af, eja, a5, a9 = (cz.get(k) for k in ("matriculas_anos_iniciais", "matriculas_anos_finais", "matriculas_eja", "matriculas_ano_5", "matriculas_ano_9"))
    ed = cz.get("edicao")
    if ai == 0 and af == 0 and eja:
        return f"- **Sem Ideb nem Saeb:** pelo Censo {ed}, a escola só tem EJA, que não faz essas avaliações. Não se aplica."
    if a5 == 0 and a9 == 0 and (ai or af):
        return (f"- **Sem Ideb nem Saeb:** pelo Censo {ed}, a escola não tem turma de 5º nem de 9º ano, as séries avaliadas "
                f"(os alunos fazem o Saeb na escola para onde vão). Não se aplica.")
    if a5 is not None and a9 is not None and max(a5, a9) < 10:
        return (f"- **Sem Ideb nem Saeb:** pelo Censo {ed}, a escola tem menos de 10 alunos no 5º e no 9º ano "
                f"({br(a5, 0)} e {br(a9, 0)}), e o Inep não divulga resultado de escola com tão poucos alunos avaliados. Não se aplica.")
    if a5 is None or a9 is None:
        return "- **Sem Ideb nem Saeb no banco.** Não se sabe o motivo: o Censo não traz as matrículas por série desta escola."
    return f"- **Sem Ideb nem Saeb no banco.** Não se sabe o motivo: pelo Censo {ed}, a escola tem {br(a5, 0)} alunos no 5º ano e {br(a9, 0)} no 9º, o bastante para ser avaliada."


PARTICULAS = {"de", "da", "do", "das", "dos", "e", "em", "na", "no"}
ROMANOS = {"Ii", "Iii", "Iv", "Vi", "Vii", "Viii", "Ix", "Xi", "Xii"}


def nome_escola(n: str) -> str:
    """Nome do Censo (maiúsculas) em forma de leitura: 'Escola Luiz Pedro da Silva II'."""
    ps = n.title().split()
    return " ".join(p.upper() if p in ROMANOS else (p.lower() if i and p.lower() in PARTICULAS else p) for i, p in enumerate(ps))


def escolas_secao(r: dict, p: dict, escolas: dict, censo: dict) -> list[str]:
    """Uma seção por escola municipal: Ideb ano a ano e, quando fez o Saeb de 2025, cada etapa e disciplina com grupo, falta e fala."""
    nome = r["nome"]
    plano_por = {}
    for x in p.get("escolas") or []:
        plano_por.setdefault(x["codigo_inep"], []).append(x)
    todas = dict(escolas)  # inep -> {nome, ideb: {etapa: [(ano, v)]}}
    for inep, xs in plano_por.items():
        todas.setdefault(inep, {"nome": xs[0]["nome"], "ideb": {}})
    if not todas and not censo:
        return []
    for inep, cz in censo.items():
        todas.setdefault(inep, {"nome": cz["nome"], "ideb": {}})
    titulo_g = {g: t for g, t, _ in GRUPOS}
    ativas = {i: e for i, e in todas.items() if i in plano_por or (censo.get(i) and censo[i]["edicao"] >= ULTIMO_CENSO - 1)}
    antigas = sorted(nome_escola(e["nome"]) for i, e in todas.items() if i not in ativas)
    l = [f"{len(ativas)} escolas da rede municipal de {nome} no Censo recente, em ordem de nome.", ""]
    ordem = sorted(ativas.items(), key=lambda kv: kv[1]["nome"])
    for inep, e in ordem:
        l.append(f"### {nome_escola(e['nome'])} ({nome}, Inep {inep})")
        l.append(f"- **No Observatório:** [página da escola]({OBS}/escola/{inep}).")
        l += perfil_escola(censo.get(inep))
        cz = censo.get(inep)
        oferece = set((cz["etapas"] or "").split("+")) if cz and cz.get("etapas") else None
        for et, sigla, rot in (("ANOS_INICIAIS", "AI", "anos iniciais"), ("ANOS_FINAIS", "AF", "anos finais")):
            pts = e["ideb"].get(et)
            motivo = (e.get("motivo") or {}).get(et)
            if pts:
                ult = pts[-1][0]
                nota = ""
                if oferece is not None and sigla not in oferece:
                    nota = f" Só histórico: no Censo de {cz['edicao']} a escola não oferece mais os {rot}."
                elif ult < EDICAO - 2:
                    nota = f" Só histórico: a escola não tem Ideb dos {rot} desde {ult}" + (f" ({motivo.lower()})" if motivo else "") + "."
                elif ult < EDICAO:
                    nota = f" Sem Ideb em {EDICAO}" + (f": {motivo.lower()}" if motivo else "") + "."
                l.append(f"- **Ideb dos {rot}:** {serie(pts, lambda v: br(v, 1))}.{nota}")
            elif motivo and (oferece is None or sigla in oferece):
                l.append(f"- **Ideb dos {rot} em {EDICAO}:** não divulgado ({motivo.lower()}).")
        for x in sorted(plano_por.get(inep, []), key=lambda x: (x["etapa"], x["disciplina"])):
            det = [f"média {br(x['media'], 0)}", titulo_g.get(x["grupo"], x["grupo"]).lower()]
            if x["falta"] and x["falta"] > 0:
                det.append(f"faltam {br(x['falta'], 1)} pontos para o {x['alvo']}")
            if x["rendimento"] is not None:
                det.append(f"aprovação {pct(100 * x['rendimento'])}")
            if x["ideb"] is not None:
                det.append(f"Ideb {br(x['ideb'], 1)}")
            if x["alunos"]:
                det.append(f"{br(x['alunos'], 0)} matrículas na etapa")
            l.append(f"- **Saeb 2025, {ETAPA.get(x['etapa'], x['etapa'])}, {DISC.get(x['disciplina'], x['disciplina'])}:** {'; '.join(det)}. {x['fala']}")
        cz = censo.get(inep) or {}
        so_infantil = cz.get("matriculas_anos_iniciais") == 0 and cz.get("matriculas_anos_finais") == 0 and (cz.get("matriculas_creche") or cz.get("matriculas_pre_escola"))
        if inep not in plano_por and not e["ideb"] and so_infantil:
            l.append(f"- **Sem Ideb nem Saeb:** a escola só tem educação infantil, que não faz essas avaliações. Não se aplica.")
        elif inep not in plano_por and not e["ideb"]:
            l.append(sem_avaliacao(cz))
        elif inep not in plano_por:
            l.append("- Sem resultado do Saeb de 2025 por disciplina no banco.")
        l.append("")
    if antigas:
        l.append(f"Escolas que já foram da rede municipal de {nome} e não aparecem no Censo de {ULTIMO_CENSO - 1} nem no de {ULTIMO_CENSO} "
                 f"(fecharam, mudaram de rede ou pararam de informar): {', '.join(antigas)}.")
    return l


def outros_txt(c: dict, med_extras: dict) -> list[str]:
    out, grupo = [], None
    for e in c.get("extras", []):
        if e["chave"] in MINIMOS or e["valor"] is None:
            continue
        if e["grupo"] != grupo:
            grupo = e["grupo"]
            out.append(f"- **{grupo}**")
        fmt = (lambda v: reais(v)) if e["formato"] == "reais" else (lambda v: pct(v, 1)) if e["formato"] == "pct" else (lambda v: br(v, 1))
        med = med_extras.get(e["chave"])
        out.append(f"  - {e['rotulo']} ({e['ano']}): {fmt(e['valor'])}" + (f"; mediana do estado {fmt(med)}" if med is not None else "") + f". {e['explica']}")
    faltam = [e["rotulo"] for e in c.get("extras", []) if e["valor"] is None]
    if faltam:
        out.append(f"- Sem dado: {'; '.join(minusc(f) for f in faltam)}.")
    return out


def oferta_txt(o: dict | None) -> list[str]:
    if not o or not o.get("itens"):
        return []
    out = []
    for i in o["itens"]:
        t = i["territorio"]
        total = t["publica"] + t["privada"]
        if not total:
            continue
        out.append(f"- **{i['rotulo']} ({i['ano']}):** {br(total, 0)} no município; rede municipal {pct(100 * t['municipal'] / total)}, "
                   f"estadual {pct(100 * t['estadual'] / total)}, federal {pct(100 * t['federal'] / total)}, privada {pct(100 * t['privada'] / total)}.")
    return out


def ficha(r: dict, c: dict, p: dict, o: dict | None, est: Estado, data: str, uf_nome: str, series: dict | None = None, med_extras: dict | None = None,
          escolas: dict | None = None, censo: dict | None = None) -> str:
    nome = r["nome"]
    pares = aprender(r, est)
    pares_txt = [f"Redes de {uf_nome} com renda e número de alunos parecidos com {nome} que estão à frente de {nome} em cada indicador abaixo. "
                 "Uma rede pode estar à frente num indicador e atrás em outro: vale só o indicador da linha.", ""] + [t[0] for t in pares] if pares else []
    partes = [f"# {nome} ({r['uf']}): ficha da rede municipal",
              f"Dados do banco do Observatório EduTrilha de {data}. Gerado automaticamente para comparação entre as {est.n} redes municipais de {uf_nome}; "
              "não editar à mão. Valores em reais de 2025 quando corrigidos pela inflação. Estimativa é faixa, não promessa.", ""]
    def com_nome(l: str) -> str:
        """O pedaço que a busca devolve chega sozinho: cada item leva o nome do município."""
        if l.startswith("- **") and nome not in l.split(":**")[0]:
            return f"- **{nome}, {minusc(l[4:])}"
        if l[:1].isdigit() and ". **" in l and nome not in l.split(":**")[0]:
            n, resto = l.split(". **", 1)
            return f"{n}. **{nome}, {minusc(resto)}"
        return l

    def sec(t, linhas, nomear=True):
        if linhas:
            partes.extend([f"## {nome}: {t}", *([com_nome(l) for l in linhas] if nomear else linhas), ""])
    sec("como está a rede, em poucas linhas", retrato(r, est))
    sec("onde ver no Observatório EduTrilha", [f"- **Telas de {nome} no Observatório EduTrilha:** {telas(nome, r['codigo'])}. "
                                               "Quando indicar uma tela ao gestor, use estes links."])
    sec("deficiências: onde a rede está atrás", deficiencias(r, c, p, est))
    sec("o que a rede já ganhou com o resultado", ja_ganhou(r, c, p))
    sec("o VAAR ano a ano", vaar_ano(p))
    sec("o que aconteceu de 2019 a 2025", passado(r, c, p, est))
    sec("a rede ano a ano, 2019 a 2025", ano_a_ano(series or {}))
    sec("dinheiro da educação", dinheiro(r, c, p, est))
    sec("oportunidades: o que faz entrar mais dinheiro", oportunidades(p))
    sec("onde o esforço rende mais (reais por ano para cada aluno alcançado)", esforco(p))
    sec("escolas da rede: por onde começar", escolas_txt(p, c["linhas"]))
    sec("com quem aprender (perfil parecido, resultado melhor)",
        pares_txt)
    cmp_l = comparacao(r, r["parecidos"], est)
    sec(f"com quem comparar (população parecida em {uf_nome}; não quer dizer resultado melhor)",
        [f"Redes de {uf_nome} com população parecida com a de {nome}, lado a lado. Parecida em tamanho não quer dizer melhor: "
         f"para saber quem está à frente de {nome}, ver 'com quem aprender'. No Observatório EduTrilha, a tela Comparar põe as redes lado a lado.", ""] + cmp_l if cmp_l else [])
    pos = []
    for k, rot, _f, d, fonte in INDICADORES:
        v = r["m"][k]
        pp = est.posicao(k, v)
        med = est.mediana(k)
        if pp:
            lugar = ("sem posição no estado até ser conferido" if r["a_conferir"] and k in DO_SAEB
                     else f"{ordinal(pp[0])} de {pp[1]}{'' if d else ', do maior para o menor'}")
            pos.append(f"- **{rot}:** {valor_fmt(k, v)}; {lugar}; mediana {valor_fmt(k, med)}. Fonte: {fonte}.{nota_100(k, v)}{marca_conferir(r, k)}")
    sec(f"posição entre as redes municipais de {uf_nome}", pos)
    sec("quem oferece a educação no município", oferta_txt(o))
    sec("outros indicadores (professores, trajetória dos alunos, o município)", outros_txt(c, med_extras or {}))
    sec("perguntas que o gestor faz", perguntas(r, c, p, est, [(t[2], t[1]) for t in pares]), nomear=False)
    sec("o que não se sabe", nao_se_sabe(r))
    sec("cada escola da rede", escolas_secao(r, p, escolas or {}, censo or {}), nomear=False)
    texto = "\n".join(partes).rstrip() + "\n"
    # cada menção a uma tela vira link para a tela deste município (pedido do Thiago, 22/12/2026)
    texto = texto.replace("a tela Plano de ganho", f"a tela [Plano de ganho]({obs(r['codigo'], '/plano')})")
    if r["parecidos"]:
        texto = texto.replace("a tela Comparar põe", f"a tela [Comparar]({OBS}/comparar/{r['codigo']}/{r['parecidos'][0]['codigo']}) põe")
    return texto


# ---------------------------------------------------------------- arquivos do estado

def chave_nome(n: str) -> str:
    """Ordem alfabética sem acento: 'Água Branca' antes de 'Anadia'."""
    return unicodedata.normalize("NFD", n).encode("ascii", "ignore").decode().lower()


def ranking_estado(est: Estado, uf: str, uf_nome: str, data: str) -> str:
    l = [f"# {uf_nome}: ranking das redes municipais pelo ganho com o resultado",
         f"Dados de {data}. As {est.n} redes municipais de {uf_nome}, cada critério ordenado sozinho (sem nota única). "
         "Nos critérios do Ideb e do Saeb, rede com resultado a conferir fica fora da ordem, listada à parte, até ser conferida. Gerado do banco do Observatório. "
         f"No Observatório EduTrilha: [redes municipais de {uf_nome}]({OBS}/uf/{est.redes[0]['codigo'][:2]}/plano-municipal).", ""]
    crit = ["vaar_aluno", "ideb_ai_mud", "ideb_af_mud", "adequado_5", "alfabetizacao", "perda_aluno", "creche", "tempo_integral"]
    for k in crit:
        d = next(i[3] for i in INDICADORES if i[0] == k)
        fora = sorted([r for r in est.redes if r["m"][k] is not None and r["a_conferir"] and k in DO_SAEB], key=lambda r: chave_nome(r["nome"]))
        com = sorted([r for r in est.redes if r["m"][k] is not None and r not in fora], key=lambda r: (-(r["m"][k] * (d or 1)), r["nome"]))
        l += [f"## {uf_nome}: {minusc(ROTULO[k])}, as 10 primeiras e as 5 últimas", f"Mediana: {valor_fmt(k, est.mediana(k))}. Redes com dado: {len(com)}.{nota_100(k, max(r['m'][k] for r in com) if com else None)}", ""]
        grupos: list = []  # (posição, valor, redes empatadas)
        for i, r in enumerate(com, 1):
            if grupos and grupos[-1][1] == r["m"][k]:
                grupos[-1][2].append(r)
            else:
                grupos.append((i, r["m"][k], [r]))
        topo, n = [], 0
        while n < 10 and len(topo) < len(grupos):
            topo.append(grupos[len(topo)]); n += len(topo[-1][2])
        fundo, n = [], 0
        while n < 5 and len(topo) + len(fundo) < len(grupos):
            fundo.insert(0, grupos[len(grupos) - 1 - len(fundo)]); n += len(fundo[0][2])
        def linha(g):
            pos, v, rs = g
            nomes = ", ".join(f"{x['nome']}{' (a conferir)' if x['a_conferir'] else ''}" for x in sorted(rs, key=lambda x: chave_nome(x["nome"])))
            return f"{pos}. {nomes}: {valor_fmt(k, v)}" if len(rs) == 1 else f"{pos}. Empatadas, {len(rs)} redes, todas com {valor_fmt(k, v)}: {nomes}."
        l += [linha(g) for g in topo] + (["…"] if fundo and fundo[0][0] > topo[-1][0] + len(topo[-1][2]) else []) + [linha(g) for g in fundo] + [""]
        if fora:
            l += [f"Fora da ordem, resultado a conferir ({len(fora)} redes): " + ", ".join(f"{x['nome']} ({valor_fmt(k, x['m'][k])})" for x in fora) + ".", ""]
    l += [f"## {uf_nome}: todas as redes municipais, uma por linha"]
    for r in sorted(est.redes, key=lambda r: chave_nome(r["nome"])):
        m = r["m"]
        l.append(f"- **{r['nome']}{' (resultado a conferir)' if r['a_conferir'] else ''}:** {br(r['alunos'], 0) if r['alunos'] else 'sem dado de'} alunos no VAAR; "
                 + "; ".join(f"{minusc(curto_rot(k))} {valor_fmt(k, m[k])}" for k in ("vaar_aluno", "ideb_ai", "ideb_ai_mud", "ideb_af", "adequado_5", "perda_aluno")) + ".")
    return "\n".join(l) + "\n"


def perdas_estado(est: Estado, resumo: dict, uf_nome: str, data: str) -> str:
    perderam = sorted([r for r in est.redes if (r["item"] or {}).get("perda_max")], key=lambda r: (-(r["m"]["perda_aluno"] or 0), r["nome"]))
    tot = (sum(r["item"]["perda_min"] for r in perderam), sum(r["item"]["perda_max"] for r in perderam))
    l = [f"# {uf_nome}: VAAR que deixou de entrar nas redes municipais e o que vem em 2027",
         f"Dados de {data}. Estimativa pela regra do VAAR; é faixa, não promessa.", "",
         f"## {uf_nome}: quais redes municipais mais perderam VAAR por aluno em 2025 e 2026 (deixaram de receber)",
         f"{len(perderam)} de {est.n} redes municipais deixaram de receber {faixa(*tot)} do VAAR em 2025 e 2026, por condição não cumprida ou resultado que não melhorou. "
         "Cada Saeb perdido é mais dois anos sem esse valor. Ranking das redes que perderam VAAR, da maior perda por aluno para a menor:", ""]
    for i, r in enumerate(perderam, 1):
        l.append(f"{i}. **{r['nome']}** deixou de receber {reais(r['m']['perda_aluno'])} por aluno ({faixa(r['item']['perda_min'], r['item']['perda_max'])} no total) em 2025 e 2026.")
    fora = sorted((r["nome"] for r in est.redes if (r["item"] or {}).get("situacao_2027") == "sem_vaar"), key=chave_nome)
    l += ["", f"## {uf_nome}: situação para 2027",
          f"{resumo.get('redes', est.n) - len(fora)} redes estão habilitadas ao VAAR de 2027."
          + (f" Fora do VAAR (falta cumprir condição): {', '.join(fora)}." if fora else ""), ""]
    return "\n".join(l) + "\n"


def a_conferir_estado(est: Estado, uf_nome: str, data: str) -> str:
    marc = sorted((r for r in est.redes if r["a_conferir"]), key=lambda r: chave_nome(r["nome"]))
    l = [f"# {uf_nome}: redes municipais com resultado a conferir",
         f"Dados de {data}. Regra (a mesma do Observatório): Ideb de {EDICAO} de {br(LIMITES['ANOS_INICIAIS'], 0)} ou mais nos anos iniciais, "
         f"ou de {br(LIMITES['ANOS_FINAIS'], 0)} ou mais nos anos finais. Menos de 2% das redes municipais do país chegaram a esse ponto. "
         "O número é o que o Inep publicou; não é acusação. Antes de usar como exemplo, confira com a rede (participação no Saeb, "
         "situação final dos alunos, mudança na rede).", "",
         f"## {uf_nome}: {len(marc)} de {est.n} redes municipais a conferir"]
    for r in marc:
        it = r["item"] or {}
        f = lambda a, b: f"{br(a, 1) if a is not None else 'sem dado'} em 2019 e {br(b, 1) if b is not None else 'sem dado'} em 2025"  # noqa: E731
        l.append(f"- **{r['nome']}, resultado a conferir:** Ideb dos anos iniciais {f(it.get('ideb_2019'), it.get('ideb_2025'))}; "
                 f"anos finais {f(it.get('ideb_af_2019'), it.get('ideb_af_2025'))}; aprendizado adequado no 5º ano {valor_fmt('adequado_5', r['m']['adequado_5'])} em 2025.")
    return "\n".join(l) + "\n"


def panorama(est: Estado, resumo: dict, uf_nome: str, uf: str, data: str) -> str:
    tot_rec = sum(((r["item"] or {}).get("recebido_2025") or 0) + ((r["item"] or {}).get("recebido_2026") or 0) for r in est.redes)
    alunos = sum(r["alunos"] or 0 for r in est.redes)
    l = [f"# {uf_nome}: panorama das redes municipais",
         f"Dados de {data}. Números do conjunto das {est.n} redes municipais de {uf_nome}, sem olhar uma rede em particular. "
         f"Para cada rede, ver a ficha dela na base dos municípios de {uf_nome}.", "",
         f"## {uf_nome}: tamanho e dinheiro",
         f"- {br(alunos, 0)} alunos nas redes municipais que contam no VAAR.",
         f"- VAAR recebido em 2025 e 2026 (2026 previsto): {curto(tot_rec)}; {resumo.get('receberam', 0)} de {est.n} redes receberam alguma parte.",
         f"- {resumo.get('perderam', 0)} redes deixaram de receber parte do VAAR em 2025 e 2026; {resumo.get('fora_2027', 0)} estão fora do VAAR em 2027.", "",
         f"## {uf_nome}: a rede municipal típica (mediana)"]
    for k, rot, _f, _d, fonte in INDICADORES:
        med = est.mediana(k)
        if med is not None:
            vs = est.valores(k)
            l.append(f"- **{rot}:** mediana {valor_fmt(k, med)}; de {valor_fmt(k, min(vs))} a {valor_fmt(k, max(vs))} entre as redes ({fonte}).{nota_100(k, max(vs))}")
    l += ["", f"## {uf_nome}: resultado a conferir",
          f"- {sum(1 for r in est.redes if r['a_conferir'])} redes têm Ideb de 2025 fora do comum (8 ou mais nos anos iniciais, 7 ou mais nos finais). "
          "Usar com cuidado como exemplo; ver o arquivo das redes a conferir."]
    return "\n".join(l) + "\n"


# ---------------------------------------------------------------- principal

def gravar(caminho: str, texto: str, conta: dict):
    antes = open(caminho, encoding="utf-8").read() if os.path.exists(caminho) else None
    if antes == texto:
        conta["mantidos"] += 1
        return
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(texto)
    conta["criados" if antes is None else "mudados"] += 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--uf", default="AL")
    ap.add_argument("--banco", default="postgresql://localhost/edutrilha")
    ap.add_argument("--so", type=int, help="só a ficha deste código IBGE (os arquivos do estado não são gravados)")
    ap.add_argument("--saida", default=os.path.join(RAIZ, "conhecimento", "gestor"))
    a = ap.parse_args()
    cod_uf, uf_nome = UFS[a.uf]
    db.configurar(a.banco)
    with cursor() as cur:
        cur.execute("SELECT to_char(max(carregado_em), 'DD/MM/YYYY') AS d FROM observatorio.contexto_municipio")
        data = cur.fetchone()["d"]
        cur.execute("SELECT codigo_ibge, nome, uf FROM observatorio.municipios WHERE uf = %s ORDER BY codigo_ibge", [a.uf])
        municipios = cur.fetchall()
    est_api = plano.municipais_do_estado({"codigo_ibge": cod_uf, "sigla": a.uf, "nome": uf_nome})
    itens = {i["codigo"]: i for i in est_api.get("itens", [])}
    redes, extra = [], {}
    for m in municipios:
        c = comparar.do_municipio(m)
        cod = str(m["codigo_ibge"])
        it = itens.get(cod)
        redes.append({"codigo": cod, "nome": m["nome"], "uf": m["uf"], "item": it, "m": metricas(c, it),
                      "alunos": (it or {}).get("alunos") or c["porte"].get("alunos"), "populacao": c["porte"].get("populacao"),
                      "a_conferir": aviso_conferir(c.get("a_conferir")), "parecidos": comparar.parecidos(m, 3)})
        extra[cod] = c
    est = Estado(redes)
    med_extras = {}
    for e0 in (next(iter(extra.values())) or {}).get("extras", []):
        vs = [e["valor"] for c in extra.values() for e in c.get("extras", []) if e["chave"] == e0["chave"] and e["valor"] is not None]
        med_extras[e0["chave"]] = statistics.median(vs) if vs else None
    series: dict[str, dict] = {}
    with cursor() as cur:
        cur.execute("""SELECT codigo_ibge::text AS cod, indicador, ano_referencia AS ano, valor::float8 AS valor FROM observatorio.contexto_municipio
                       WHERE codigo_ibge BETWEEN %s AND %s AND indicador = ANY(%s) AND ano_referencia BETWEEN 2019 AND 2025""",
                    [int(cod_uf) * 100000, int(cod_uf) * 100000 + 99999, [s_[0] for s_ in SERIES_CTX]])
        for l in cur.fetchall():
            if l["valor"] is not None:
                series.setdefault(l["cod"], {}).setdefault(l["indicador"], {})[l["ano"]] = l["valor"]
        cur.execute("""SELECT DISTINCT ON (ce.codigo_inep) ce.codigo_ibge::text AS cod, ce.codigo_inep::text AS inep, ins.nome, ce.edicao, ce.etapas,
                              ce.alunos, ce.turmas, ce.professores, ce.alunos_por_turma::float8 AS alunos_por_turma, ce.inse_nivel,
                              ce.infra_basico::float8 AS infra_basico, ce.infra_pedagogico::float8 AS infra_pedagogico, ce.infra_tecnologia::float8 AS infra_tecnologia,
                              ce.infra_esporte::float8 AS infra_esporte, ce.infra_acessibilidade::float8 AS infra_acessibilidade,
                              ce.sem_agua_potavel, ce.sem_esgoto, ce.sem_banheiro, ce.sem_cozinha,
                              ce.formacao_adequada_anos_iniciais::float8 AS formacao_adequada_anos_iniciais, ce.formacao_adequada_anos_finais::float8 AS formacao_adequada_anos_finais,
                              ce.regularidade_docente::float8 AS regularidade_docente, ce.distorcao_anos_iniciais::float8 AS distorcao_anos_iniciais,
                              ce.distorcao_anos_finais::float8 AS distorcao_anos_finais, ci.localizacao,
                              ci.matriculas_integral_creche, ci.matriculas_integral_pre_escola, ci.matriculas_integral_anos_iniciais, ci.matriculas_integral_anos_finais,
                              ci.matriculas_creche, ci.matriculas_pre_escola, ci.matriculas_anos_iniciais, ci.matriculas_anos_finais, ci.matriculas_eja,
                              ci.matriculas_ano_5, ci.matriculas_ano_9,
                              (ci.tem_biblioteca OR ci.tem_sala_leitura) AS tem_biblioteca_ou_leitura, ci.tem_quadra_esportes, ci.tem_internet_alunos,
                              ci.tem_banheiro_acessivel, ci.tem_rampa, ci.tem_sala_atendimento_especial
                       FROM observatorio.comparacao_escola ce JOIN observatorio.instituicoes ins ON ins.codigo_inep = ce.codigo_inep
                       LEFT JOIN observatorio.censo_da_instituicao ci ON ci.codigo_inep = ce.codigo_inep AND ci.edicao = ce.edicao
                       WHERE ce.rede = 'MUNICIPAL' AND ce.codigo_ibge BETWEEN %s AND %s
                       ORDER BY ce.codigo_inep, ce.edicao DESC""", [int(cod_uf) * 100000, int(cod_uf) * 100000 + 99999])
        censo_esc: dict[str, dict] = {}
        for l in cur.fetchall():
            censo_esc.setdefault(l["cod"], {})[l["inep"]] = l
        cur.execute("""WITH e AS (SELECT DISTINCT codigo_inep, codigo_ibge FROM observatorio.comparacao_escola
                                  WHERE rede = 'MUNICIPAL' AND codigo_ibge BETWEEN %s AND %s)
                       SELECT e.codigo_ibge::text AS cod, e.codigo_inep::text AS inep, ins.nome, i.etapa, i.edicao, i.ideb::float8 AS ideb, i.motivo_sem_divulgacao AS motivo
                       FROM e JOIN observatorio.instituicoes ins ON ins.codigo_inep = e.codigo_inep
                       LEFT JOIN observatorio.ideb_da_instituicao i ON i.codigo_inep = e.codigo_inep AND i.edicao >= 2019
                         AND (i.ideb IS NOT NULL OR (i.edicao = 2025 AND i.motivo_sem_divulgacao IS NOT NULL))
                         AND i.etapa IN ('ANOS_INICIAIS', 'ANOS_FINAIS')
                       ORDER BY 1, 2, i.etapa, i.edicao""", [int(cod_uf) * 100000, int(cod_uf) * 100000 + 99999])
        escolas: dict[str, dict] = {}
        for l in cur.fetchall():
            e = escolas.setdefault(l["cod"], {}).setdefault(l["inep"], {"nome": l["nome"], "ideb": {}})
            if l["etapa"] and l["ideb"] is not None:
                e["ideb"].setdefault(l["etapa"], []).append((l["edicao"], l["ideb"]))
            elif l["etapa"] and l["motivo"]:
                e.setdefault("motivo", {})[l["etapa"]] = l["motivo"]
    conta = {"criados": 0, "mudados": 0, "mantidos": 0}
    pasta = os.path.join(a.saida, f"municipios-{a.uf.lower()}")
    for r in redes:
        if a.so and int(r["codigo"]) != a.so:
            continue
        p = plano.da_rede(int(r["codigo"]), r["nome"], r["uf"])
        top = max((x for x in p.get("alavancas", []) if x["valor_max"] and not x["alavanca"].startswith("perda_") and x["alavanca"] != "estimativa_2027"),
                  key=lambda x: x["valor_max"], default=None)
        r["maior_alavanca"] = (ALAVANCAS.get(top["alavanca"], top["alavanca"]), faixa(top["valor_min"], top["valor_max"])) if top else None
        o = contexto.oferta({"nivel": "MUNICIPIO", "codigo": int(r["codigo"]), "nome": r["nome"], "uf": r["uf"]}, int(r["codigo"]), r["uf"])
        r["series"] = series.get(r["codigo"], {})
        texto = ficha(r, extra[r["codigo"]], p if p.get("disponivel") else {}, o, est, data, uf_nome, series.get(r["codigo"]), med_extras,
                      escolas.get(r["codigo"], {}), censo_esc.get(r["codigo"], {}))
        gravar(os.path.join(pasta, f"{r['codigo']}-{slug(r['nome'])}-ficha.md"), texto, conta)
    if not a.so:
        resumo = est_api.get("resumo", {})
        gravar(os.path.join(pasta, f"{a.uf}-municipios-ranking-do-ganho.md"), ranking_estado(est, a.uf, uf_nome, data), conta)
        gravar(os.path.join(pasta, f"{a.uf}-municipios-perdas-e-2027.md"), perdas_estado(est, resumo, uf_nome, data), conta)
        gravar(os.path.join(pasta, f"{a.uf}-municipios-a-conferir.md"), a_conferir_estado(est, uf_nome, data), conta)
        gravar(os.path.join(a.saida, "comum", f"{a.uf}-panorama-municipios.md"), panorama(est, resumo, uf_nome, a.uf, data), conta)
    print(f"{a.uf}: {len(redes)} redes; arquivos criados {conta['criados']}, mudados {conta['mudados']}, mantidos {conta['mantidos']}.", file=sys.stderr)


if __name__ == "__main__":
    main()
