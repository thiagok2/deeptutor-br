#!/usr/bin/env python3
"""Plano de ganho da rede: o que aumenta a receita ligada ao resultado, em quais escolas agir e a fala do parceiro do gestor.

Reaproveita vaar_oficial (alavancas do VAAR) e receita_por_desempenho (ICMS educacional); não refaz conta.
Escola: média de LP e MT no Saeb 2025 (observatorio.ideb_da_instituicao), níveis de 25 pontos e corte de adequado do VAAR.
Falas: modelos de texto preenchidos aqui, sem IA. Nunca prometem valor; o valor só aparece na fala da rede.

Uso: plano_de_ganho.py md     -> escreve conhecimento/gestor/<rede>/...-plano-de-ganho.md
     plano_de_ganho.py banco  -> recria observatorio.plano_da_rede e observatorio.plano_da_escola no banco local
     plano_de_ganho.py conferir
"""
import csv, io, math, os, subprocess, sys
from collections import Counter, defaultdict

import receita_por_desempenho as rp
import vaar_oficial as vo
from adequado_vaar import CORTE
from financiamento_potencial import fmt, milhao, q

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
REDES = [  # código, nome, rede no Inep, pasta, arquivo
    (2704302, "Maceió", "MUNICIPAL", "maceio", "2704302-maceio-plano-de-ganho.md"),
    (2705507, "Murici", "MUNICIPAL", "murici", "2705507-murici-plano-de-ganho.md"),
    (2706307, "Palmeira dos Índios", "MUNICIPAL", "palmeira", "2706307-palmeira-dos-indios-plano-de-ganho.md"),
    (27, "Alagoas, rede estadual", "ESTADUAL", "alagoas", "AL-seduc-plano-de-ganho.md"),
]
ETAPAS = {"ANOS_INICIAIS": (5, 125, "5º ano"), "ANOS_FINAIS": (9, 200, "9º ano"), "ENSINO_MEDIO": (12, 225, "3ª série do ensino médio")}
DISC = {"LP": "Língua Portuguesa", "MT": "Matemática"}
POUCO, LONGE = 5, 25
GRUPOS = [("pouco_corte", "Por pouco do adequado"), ("pouco_nivel", "Por pouco do próximo nível"), ("muito_atras", "Muito atrás, com muito espaço para subir"),
          ("caminho", "No caminho"), ("adequado", "Já no adequado")]
ROTULO = {"estimativa_2027": "Estimativa de 2027", "participacao": "Levar todos os alunos ao Saeb", "aprovacao": "Aprovar mais, com aprendizagem",
          "adequado_media": "5 em cada 100 alunos a mais no adequado, sem chegar aos mais vulneráveis", "adequado_vulneraveis": "5 em cada 100 alunos a mais no adequado, entre os mais vulneráveis",
          "adequado_todos": "5 em cada 100 alunos a mais no adequado, em todos os grupos", "abandono": "Reduzir o abandono", "situacao_final": "Informar a situação final de cada aluno",
          "manter": "Manter", "perda_2_anos": "Perda em 2025 e 2026", "perda_2025": "Perda em 2025", "perda_2026": "Perda em 2026",
          "icms_alfabetizacao": "Alfabetização (IQA)", "icms_ideb": "Ideb (IQF)", "icms_creche": "Creche: próximo degrau", "icms_pre_escola": "Pré-escola: próximo degrau", "icms_integral": "Tempo integral: próximo degrau",
          "fundeb_creche": "Vagas de creche", "fundeb_pre_escola": "Vagas de pré-escola", "fundeb_integral": "Alunos em tempo integral"}
AVISO = "É estimativa, não promessa."
COMO_AJUDA = ["- **Avaliação de todos os alunos:** mostra quem está em cada nível e em qual habilidade, inclusive quem está a poucos pontos do adequado.",
              "- **Grupos na turma:** do que mais precisa ao que já domina tudo.",
              "- **Tutor para todos os grupos:** orienta o professor com atividades para cada grupo, inclusive para aprofundar quem já está no adequado.",
              "- **Gestão Escolar:** ajuda a melhorar a frequência e o acompanhamento de cada aluno, o que pesa no abandono, na situação final e na participação no Saeb."]
FLUXO = "A avaliação do EduTrilha avalia todos os alunos e separa a turma em grupos; o Tutor orienta o professor para cada grupo, do que mais precisa ao que já domina tudo."
GESTAO = "O EduTrilha Gestão Escolar ajuda a melhorar a frequência e o acompanhamento de cada aluno"


def reais(v):
    if v >= 1e6:
        t = fmt(v / 1e6, 1)
        return f"R$ {t} {'milhão' if round(v / 1e6, 1) < 2 else 'milhões'}"
    if v >= 1e4:
        return f"R$ {fmt(round(v / 1e4) * 10, 0)} mil"
    return f"R$ {fmt(round(v / 1e3), 0)} mil" if v >= 1e3 else "menos de R$ 1 mil"


def reais_inteiros(v):
    return f"R$ {fmt(v, 0)}"


def faixa(a, b):
    a, b = sorted((a, b))
    return reais(a) if reais(a) == reais(b) else f"entre {reais(a)} e {reais(b)}"


def cerca(a, b):
    """Valor dentro da frase: "cerca de R$ X" ou "entre R$ X e R$ Y"."""
    f = faixa(a, b)
    return f if f.startswith("entre") else "cerca de " + f


# ---------- VAAR: cálculo rápido e perdas ----------

def acelerar():
    """Troca vo.simular por uma versão que muda um ente só sem refazer as 5.600 redes. Mesmo resultado (ver `conferir_rapido`)."""
    orig = vo.simular
    base, cheio = {}, {}

    def partes(D, ano):
        k = (id(D), ano)
        if k not in base:
            P = []
            for rec, ind in (("recebe_atend", "atend_fim"), ("recebe_aprend", "ind_aprend")):
                I, G = {}, set()
                for (c, a), x in D["V"].items():
                    if a == ano and x[ind] is not None:
                        I[c] = x[ind]
                        if vo.sim(x[rec]) and D["n"].get(c):
                            G.add(c)
                lo, hi = min(I.values()), max(I.values())
                w = {c: D["n"][c] * (1 + (I[c] - lo) / (hi - lo)) for c in G}
                P.append((rec, ind, I, lo, hi, w, sum(w.values())))
            base[k] = P
        return base[k]

    def rapido(D, ano, total, muda=None):
        P = partes(D, ano)
        if not muda:
            k = (id(D), ano, total)
            if k not in cheio:
                r = {}
                for j, (_, _, _, _, _, w, S) in enumerate(P):
                    for c, x in w.items():
                        r.setdefault(c, [0.0, 0.0])[j] = total / 2 * x / S
                cheio[k] = r
            return cheio[k]
        if len(muda) != 1:
            return orig(D, ano, total, muda)
        (c, m), = muda.items()
        x = {**D["V"][(c, ano)], **m}
        r = {}
        for j, (rec, ind, I, lo, hi, w, S) in enumerate(P):
            v = x[ind]
            if (v is not None and (v < lo or v > hi)) or (c in I and I[c] in (lo, hi) and v != I[c]):
                return orig(D, ano, total, muda)
            if v is not None and vo.sim(x[rec]) and D["n"].get(c):
                wn = D["n"][c] * (1 + (v - lo) / (hi - lo))
                r.setdefault(c, [0.0, 0.0])[j] = total / 2 * wn / (S - w.get(c, 0) + wn)
        return r

    vo.simular = rapido
    return orig


def com_2025(D):
    """2025 com os indicadores de 2026: as duas comparam o Saeb de 2019 e 2023, e o Inep não publicou os de 2025.
    Teste: refaz exatamente as 2.842 redes pagas em 2025, com erro típico de 7% sobre o valor do FNDE."""
    V = dict(D["V"])
    for (c, a), x in D["V"].items():
        y = D["V"].get((c, 2026)) if a == 2025 else None
        if y:
            V[(c, 2025)] = {**x, "ind_aprend": y["ind_aprend"], "atend_fim": y["atend_fim"]}
    total = float(q("select sum(valor) v from staging.fnde_vaar_valor where ano_referencia=2025")[0]["v"])
    return {**D, "V": V, "total25": total}


def perdas(D, D25, c):
    """O que deixou de entrar em 2025 e 2026, por resultado: com a condição cumprida, ou se tivesse melhorado. Faixa de ±15% em 2025 e ±10% em 2026."""
    out = []
    for ano, Dx, tot, folga in ((2025, D25, D25["total25"], .15), (2026, D, D["total26"], .10)):
        x = Dx["V"].get((c, ano))
        if not x:
            continue
        frases, soma, aprender, permanecer = [], 0.0, False, False
        for j, (rec, mel, ind, nome) in enumerate((("recebe_atend", "melhorou_atend", "atend_fim", "permanência"), ("recebe_aprend", "melhorou_aprend", "ind_aprend", "aprendizagem"))):
            if vo.sim(x[rec]) or x[ind] is None:
                continue
            v = vo.simular(Dx, ano, tot, {c: {rec: "Sim"}}).get(c, [0.0, 0.0])[j]
            if v <= 0:
                continue
            soma += v
            if vo.sim(x[mel]):
                cond = "não reduzir a desigualdade de aprendizagem (condição III)" if not vo.sim(x["cond3"]) else "outra condição do VAAR (I, II, IV ou V)"
                frases.append((f"a parte de {nome}, que a rede ganhou ao melhorar e perdeu por {cond}", v))
                aprender = aprender or not vo.sim(x["cond3"])
            else:
                frases.append((f"a parte de {nome}, porque a rede não melhorou esse resultado", v))
                aprender, permanecer = aprender or nome == "aprendizagem", permanecer or nome == "permanência"
        if not soma:
            continue
        lo, hi = soma * (1 - folga), soma * (1 + folga)
        if len(frases) == 1:
            fala = f"Em {ano}, deixaram de entrar {cerca(lo, hi)} do VAAR: {frases[0][0]}. {AVISO}"
        else:
            fala = f"Em {ano}, deixaram de entrar {cerca(lo, hi)} do VAAR: " + "; ".join(f"{t}, {cerca(v * (1 - folga), v * (1 + folga))}" for t, v in frases) + f". {AVISO}"
        out.append(dict(fonte="VAAR", alavanca=f"perda_{ano}", situacao="perdeu", valor_min=lo, valor_max=hi, fala=fala, recurso="Avaliação e Tutor" if aprender else "Gestão Escolar"))
    return out


# ---------- rede ----------

def alavancas_vaar(D, c):
    """[(chave, rótulo, mín, máx, x)] com o total de 2026 e o total estimado de 2027."""
    x = D["V"].get((c, 2027))
    if not x or any(x.get(k) is None for k in ("adeq_fim", "tap_fim", "ind_ini", "ind_aprend", "part_fim", "eq_fim", "mat_fim")):
        return []  # sem indicador de aprendizagem (rede pequena ou sem Saeb): não há alavanca a medir
    a, _, _ = vo.alavancas(D, c, D["total26"])
    b, _, _ = vo.alavancas(D, c, vo.TOTAL27)
    return [(r, x, y) for (r, x), (_, y) in zip(a, b)]


MINIMO = 10_000  # alavanca que vale menos que isso por ano é ruído para o gestor: não entra


def esforco(k, x):
    """Quantos alunos a rede precisa alcançar para a alavanca acontecer (aproximado). Base: os números do próprio indicador do Inep."""
    a, m = x.get("alunos_fim"), x.get("mat_fim")
    try:
        return round({"abandono": lambda: x["aband_fim"], "situacao_final": lambda: x["sir_fim"],
                      "participacao": lambda: a / x["part_fim"] - a, "aprovacao": lambda: (1 - x["tap_fim"]) * m,
                      "adequado_media": lambda: 0.05 * a, "adequado_todos": lambda: 0.05 * a, "adequado_vulneraveis": lambda: 0.05 * a}[k]())
    except (KeyError, TypeError, ZeroDivisionError):
        return None


def fora_de_2027(D, c):
    """Rede sem VAAR em 2027: o motivo, e quanto entraria com a condição cumprida (ou se tivesse melhorado). Faixa com os dois totais."""
    x = D["V"].get((c, 2027))
    if not x:
        return dict(fonte="VAAR", alavanca="estimativa_2027", situacao="sem_vaar", valor_min=None, valor_max=None, recurso="",
                    fala="A rede não tem indicador do VAAR para 2027.")
    melhorou = [rec for rec, mel in (("recebe_atend", "melhorou_atend"), ("recebe_aprend", "melhorou_aprend")) if vo.sim(x[mel])]
    habil = vo.sim(x["hab5"])
    muda = {r: "Sim" for r in (melhorou if melhorou and not habil else ("recebe_atend", "recebe_aprend"))}
    va = sum(vo.simular(D, 2027, D["total26"], {c: muda}).get(c, [0.0, 0.0]))
    vb = sum(vo.simular(D, 2027, vo.TOTAL27, {c: muda}).get(c, [0.0, 0.0]))
    lo, hi = min(va, vb), max(va, vb)
    if not habil and not vo.sim(x["cond3"]):
        motivo = "por não reduzir a desigualdade de aprendizagem (condição III)"
        acao = "Cumprir essa condição vem antes de qualquer nota, porque é ela que libera o resto."
    elif not habil:
        motivo = "por falhar em outra condição do VAAR (I, II, IV ou V)"
        acao = "Cumprir essa condição vem antes de qualquer nota, porque é ela que libera o resto."
    else:
        motivo = "porque cumpriu as condições, mas não melhorou nenhum dos dois resultados"
        acao = "O caminho é melhorar a aprendizagem ou a permanência até a próxima apuração."
    if hi > 0:
        quanto = f"Com a condição cumprida, entrariam {cerca(lo, hi)}" if melhorou and not habil else f"Se tivesse cumprido e melhorado, entrariam {cerca(lo, hi)}"
        fala = f"Em 2027, a rede ficou sem VAAR {motivo}. {quanto}: é o que está em jogo no próximo ciclo. {AVISO} {acao}"
    else:
        fala = f"Em 2027, a rede ficou sem VAAR {motivo}. {acao}"
    return dict(fonte="VAAR", alavanca="estimativa_2027", situacao="sem_vaar", valor_min=lo if hi > 0 else None, valor_max=hi if hi > 0 else None, fala=fala, recurso="")


def chave_vaar(rot):
    for k, t in (("abandono", "Abandono"), ("situacao_final", "Situação final"), ("participacao", "Participação"), ("aprovacao", "Aprovação")):
        if rot.startswith(t):
            return k
    return "adequado_media" if "só na média" in rot else "adequado_todos" if "para todos" in rot else "adequado_vulneraveis" if "vulneráveis" in rot else None


def fala_vaar(rot, k, n, va, vb):
    """Fala da alavanca: o fato, o valor por aluno e o total. Sem texto do EduTrilha (fica na coluna recurso e num quadro só)."""
    v = cerca(va, vb)
    pa = f"R$ {fmt((va + vb) / 2 / n, 0)}" if n else None
    if k == "abandono":
        q_ = rot.split("foram ")[1].split(" alunos")[0]
        return f"Em 2025, {q_} alunos abandonaram a rede. Cada aluno que deixa de abandonar vale cerca de {pa} por ano no VAAR; levar o abandono a zero vale {v}. Reduzir em parte já rende em parte: a conta é proporcional. {AVISO}", "Gestão Escolar"
    if k == "situacao_final":
        q_ = rot.split("faltou para ")[1].split(" alunos")[0]
        return f"{q_} alunos ficaram sem situação final (aprovado, reprovado ou abandono) informada no Censo de 2025. Cada aluno registrado vale cerca de {pa} por ano no VAAR; registrar todos vale {v}. {AVISO}", "Gestão Escolar"
    if k == "participacao":
        p_ = rot.split("de ")[1].split(" para")[0]
        return f"{p_} dos alunos fizeram o Saeb de 2025. Cada aluno a mais na prova vale cerca de {pa} por ano; chegar a 100% vale {v}. {AVISO}", "Gestão Escolar"
    if k == "aprovacao":
        p_ = rot.split("de ")[1].split(" para")[0]
        return f"A aprovação usada pelo VAAR foi de {p_}. Chegar a 100% vale {v} por ano. Aprovar sem aprender não é o caminho: o que conta é recuperar quem está para trás. {AVISO}", "Avaliação e Tutor"
    if k == "adequado_todos":
        return f"Se 5 em cada 100 alunos a mais chegarem ao adequado, em todos os grupos, entram {v} por ano: cerca de {pa} por aluno que chega lá. {AVISO}", "Avaliação e Tutor"
    if k == "adequado_vulneraveis":
        return f"Se esses 5 em cada 100 vierem só dos alunos mais vulneráveis, entram {v} por ano: a regra do VAAR paga mais quando quem está atrás avança. {AVISO}", "Avaliação e Tutor"
    if k == "adequado_media":
        return f"Se vierem só de quem não é dos mais vulneráveis, entram {v} por ano, bem menos. {AVISO}", "Avaliação e Tutor"
    raise ValueError("alavanca sem modelo de fala: " + rot)


VAGA = {"creche": ("creche parcial", "creche integral"), "pré-escola": ("pré-escola parcial", "pré-escola integral")}


def fundeb_matricula(R, c):
    """Fundeb por matrícula (Portaria MEC/MF 11/2026, valores de Alagoas): vagas que faltam e alunos em tempo integral. Receita, não sobra."""
    m = R["m"][c]; g = lambda k: m.get((k, 2025))
    out = []
    for chave, nome, mat, pop, alvo, texto in (
            ("fundeb_creche", "creche", g("matriculas_creche_ate_3_anos"), m.get(("populacao_faixa_0_a_3_anos", 2022)), 0.5, "atender metade das crianças de 0 a 3 anos"),
            ("fundeb_pre_escola", "pré-escola", g("matriculas_pre_escola_4_a_5_anos"), m.get(("populacao_faixa_4_a_5_anos", 2022)), 1.0, "atender todas as crianças de 4 e 5 anos (a pré-escola é obrigatória)")):
        if mat is None or not pop:
            continue
        falta = round(alvo * pop - mat)
        if falta < 10:
            continue
        lo, hi = falta * rp.VAL[VAGA[nome][0]], falta * rp.VAL[VAGA[nome][1]]
        out.append(dict(fonte="Fundeb por matrícula", alavanca=chave, situacao="ganho", valor_min=lo, valor_max=hi, recurso="",
                        fala=f"Para {texto}, faltam cerca de {fmt(falta)} vagas (população do Censo 2022). Cada vaga traz de R$ {fmt(rp.VAL[VAGA[nome][0]])} (parcial) a R$ {fmt(rp.VAL[VAGA[nome][1]])} (integral) por ano do Fundeb: {cerca(lo, hi)} por ano. É receita, não sobra: a vaga também tem custo. {AVISO}"))
    base = g("matriculas_basica_municipal")
    integral = sum(g(f"matriculas_tempo_integral_{e}_municipal") or 0 for e in ("creche", "pre_escola", "anos_iniciais", "anos_finais"))
    if base:
        falta = round(0.25 * base - integral)
        d1 = rp.VAL["anos finais integral"] - rp.VAL["anos finais parcial"]; d2 = rp.VAL["anos iniciais integral"] - rp.VAL["anos iniciais parcial"]
        if falta >= 10:
            lo, hi = falta * min(d1, d2), falta * max(d1, d2)
            out.append(dict(fonte="Fundeb por matrícula", alavanca="fundeb_integral", situacao="ganho", valor_min=lo, valor_max=hi, recurso="",
                            fala=f"Hoje {fmt(100 * integral / base, 0)}% dos alunos da rede estão em tempo integral. Para chegar a 25%, faltam cerca de {fmt(falta)} alunos. Cada aluno que passa para o integral traz de R$ {fmt(min(d1, d2))} a R$ {fmt(max(d1, d2))} a mais por ano do Fundeb: {cerca(lo, hi)} por ano. É receita, não sobra: o turno a mais também tem custo. {AVISO}"))
    return [x for x in out if x["valor_max"] >= MINIMO]


def achados_rede(D, D25, R, c, nome, esc):
    out = perdas(D, D25, c)
    if len(out) == 2:
        lo, hi = sum(a["valor_min"] for a in out), sum(a["valor_max"] for a in out)
        out.insert(0, dict(fonte="VAAR", alavanca="perda_2_anos", situacao="perdeu", valor_min=lo, valor_max=hi, recurso="",
                           fala=f"Nos últimos dois anos, a rede deixou de receber {cerca(lo, hi)} do VAAR, a parte do Fundeb que depende de resultado. {AVISO}"))
    E = vo.estimativa27(D)
    if c in E:
        lo, hi, _ = E[c]
        out.append(dict(fonte="VAAR", alavanca="estimativa_2027", situacao="habilitada", valor_min=lo, valor_max=hi,
                        fala=f"Pela estimativa, a rede deve receber {faixa(lo, hi)} do VAAR em 2027. {AVISO} As alavancas abaixo mostram o que faz esse valor crescer nos próximos anos.", recurso=""))
    else:
        out.append(fora_de_2027(D, c))
    alv = alavancas_vaar(D, c)
    x27 = D["V"].get((c, 2027)) or {}
    for rot, va, vb in alv:
        if max(va, vb) < MINIMO:
            continue
        k = chave_vaar(rot); n = esforco(k, x27)
        f, rec = fala_vaar(rot, k, n, va, vb)
        out.append(dict(fonte="VAAR", alavanca=k, situacao="ganho", valor_min=min(va, vb), valor_max=max(va, vb), fala=f, recurso=rec, alunos=n))
    if c in E and not alv:
        out.append(dict(fonte="VAAR", alavanca="manter", situacao="manter", valor_min=None, valor_max=None,
                        fala=f"{nome} já está no topo das alavancas do VAAR que dá para medir: participação, aprovação, adequado e abandono. O ganho agora é manter." + (" O salto do Saeb de 2025 nos anos finais ainda está em conferência." if c == 2705507 else ""), recurso="Avaliação e Tutor"))
    if c > 100 and c // 100000 == 27:
        iq = R["iq"][2027].get(c)
        if iq is not None:
            for k, rot, d, rec, fala in (
                ("icms_alfabetizacao", "+0,10 no IQA (alfabetização, Saveal do 2º ano)", 0.04, "Avaliação e Tutor",
                 "No ICMS educacional, a alfabetização pesa 40%. Subir 0,10 no IQA (Saveal do 2º ano) vale {v} por ano. {a}"),
                ("icms_ideb", "+0,5 no Ideb das duas etapas", 0.01, "Avaliação e Tutor",
                 "No ICMS educacional, +0,5 ponto no Ideb do 5º e do 9º ano vale {v} por ano. {a}")):
                g = rp.ganho(R, c, iq + d)
                if g < MINIMO:
                    continue
                out.append(dict(fonte="ICMS educacional", alavanca=k, situacao="ganho", valor_min=0.8 * g, valor_max=g, fala=fala.format(v=cerca(0.8 * g, g), a=AVISO), recurso=rec))
            for rot, p, nt, px, fa, nn, gg in rp.degraus(R, c):
                if px is None:
                    continue
                nomeind = rot.split(":")[0].split(" ÷")[0].lower()
                chave = {"creche": "icms_creche", "pré-escola": "icms_pre_escola", "tempo integral": "icms_integral"}[nomeind]
                if gg < MINIMO:
                    continue
                out.append(dict(fonte="ICMS educacional", alavanca=chave, situacao="ganho", valor_min=0.8 * gg, valor_max=gg,
                                fala=f"Faltam {fmt(fa)} matrículas de {nomeind} para o próximo degrau do ICMS educacional, o que vale {cerca(0.8 * gg, gg)} por ano. {AVISO} O dinheiro maior da vaga nova vem do Fundeb.", recurso=""))
    if c > 100 and c // 100000 == 27:
        out += fundeb_matricula(R, c)
    for i, x in enumerate(out, 1):
        x.update(rede=c, ordem=i, ano_ref=2027)
    return out


# ---------- escolas ----------

def escolas(c, rede):
    onde = f"m.codigo_ibge={c}" if c > 100 else "m.uf='AL'"
    et = "('ANOS_INICIAIS','ANOS_FINAIS')" if c > 100 else "('ANOS_INICIAIS','ANOS_FINAIS','ENSINO_MEDIO')"
    rows = q(f"""select i.codigo_inep, i.nome, m.nome municipio, b.etapa, b.proficiencia_lp lp, b.proficiencia_mt mt, b.rendimento, b.ideb,
          case b.etapa when 'ANOS_INICIAIS' then c.matriculas_anos_iniciais when 'ANOS_FINAIS' then c.matriculas_anos_finais else c.matriculas_ensino_medio end alunos
        from observatorio.ideb_da_instituicao b join observatorio.instituicoes i using(codigo_inep) join observatorio.municipios m on m.id=i.municipio_id
        left join observatorio.censo_da_instituicao c on c.codigo_inep=b.codigo_inep and c.edicao=2025
        where {onde} and i.rede='{rede}' and b.edicao=2025 and b.etapa in {et} and (b.proficiencia_lp is not null or b.proficiencia_mt is not null)""")
    out = []
    for r in rows:
        serie, base, nome_et = ETAPAS[r["etapa"]]
        for d in ("LP", "MT"):
            if not r[d.lower()]:
                continue
            p = float(r[d.lower()]); corte = CORTE[(serie, d)]
            nivel = 0 if p < base else math.floor((p - base) / 25) + 1
            prox = base + 25 * nivel
            if p >= corte:
                g, falta, alvo = "adequado", 0.0, "adequado"
            elif corte - p <= POUCO:
                g, falta, alvo = "pouco_corte", corte - p, "adequado"
            elif prox - p <= POUCO:
                g, falta, alvo = "pouco_nivel", prox - p, f"nível {nivel + 1}"
            elif corte - p > LONGE:
                g, falta, alvo = "muito_atras", corte - p, "adequado"
            else:
                g, falta, alvo = "caminho", corte - p, "adequado"
            rend = float(r["rendimento"]) if r["rendimento"] else None
            x = dict(codigo_inep=r["codigo_inep"], nome=r["nome"], municipio=r["municipio"], rede=c, etapa=r["etapa"], disciplina=d, grupo=g,
                     media=round(p, 1), falta=round(falta, 1), corte=corte, nivel=nivel, alvo=alvo, rendimento=rend,
                     ideb=float(r["ideb"]) if r["ideb"] else None, alunos=int(float(r["alunos"])) if r["alunos"] else None)
            x["fala"], x["recurso"] = fala_escola(x, nome_et), "Avaliação e Tutor"
            out.append(x)
    return sorted(out, key=lambda x: (x["nome"], x["etapa"], x["disciplina"]))


def pts(v):
    return f"{fmt(v, 1)} ponto" if round(v, 1) < 2 else f"{fmt(v, 1)} pontos"


MINUSC = {"de", "da", "do", "das", "dos", "e", "em", "a", "o"}
FORA = {"ANOS_INICIAIS": 275, "ANOS_FINAIS": 350, "ENSINO_MEDIO": 375}


def nome_bonito(n):
    if not n.isupper():
        return n
    w = n.lower().split()
    return " ".join(p if (i and p in MINUSC) else p.capitalize() for i, p in enumerate(w))


def fala_escola(x, nome_et):
    """Fala curta da escola: o fato e o próximo passo. O EduTrilha fica num quadro só."""
    e, d, f = nome_bonito(x["nome"]), DISC[x["disciplina"]], x["falta"]
    g = x["grupo"]
    t = {"adequado": f"A {e} já está no adequado em {d} no {nome_et} (média {fmt(x['media'], 1)}). O próximo passo é manter e aprofundar.",
         "pouco_corte": f"A {e} ficou a {pts(f)} do adequado em {d} no {nome_et}: está entre as que mais rápido podem virar.",
         "pouco_nivel": f"A {e} ficou a {pts(f)} do {x['alvo']} do Saeb em {d} no {nome_et}; o adequado está a {pts(x['corte'] - x['media'])}.",
         "muito_atras": f"A {e} está {pts(f)} abaixo do adequado em {d} no {nome_et}: tem muito espaço para subir.",
         "caminho": f"A {e} está a {pts(f)} do adequado em {d} no {nome_et}."}[g]
    if x["media"] > FORA[x["etapa"]]:
        t += " Atenção: essa média está muito acima do comum para a etapa; conferir com o resultado oficial antes de usar."
    if x["rendimento"] is not None and x["rendimento"] < 0.9:
        t += f" A aprovação desta etapa está em {fmt(100 * x['rendimento'], 0)}%, e isso puxa o Ideb para baixo."
    return t


# ---------- saídas ----------

ORDEM_GRUPO = ["pouco_corte", "pouco_nivel", "muito_atras", "caminho", "adequado"]


def linhas_de_escola(esc):
    """Uma linha por escola e etapa, com as duas disciplinas. Grupo: o mais perto do próximo passo (a mesma regra da tela)."""
    L = {}
    for x in esc:
        l = L.setdefault((x["codigo_inep"], x["etapa"]), dict(nome=x["nome"], municipio=x["municipio"], etapa=x["etapa"], alunos=x["alunos"], ideb=x["ideb"], grupos=[]))
        l[x["disciplina"]] = x; l["grupos"].append(x["grupo"])
    for l in L.values():
        l["grupo"] = min(l["grupos"], key=ORDEM_GRUPO.index)
    return sorted(L.values(), key=lambda l: (l["nome"], l["etapa"]))

def md(c, nome, ach, esc):
    E = "rede municipal" if c > 100 else "rede estadual"
    ctx = f"{nome} (AL), {E}" if c > 100 else "Alagoas, rede estadual (Seduc)"
    R = [f"# {ctx}: plano de ganho, o que aumenta a receita e em quais escolas agir", "",
         f"Contexto: {ctx}. Receita ligada ao resultado (VAAR do Fundeb{' e ICMS educacional' if c > 100 else ''}), escolas pelo Saeb de 2025 e a fala do parceiro do gestor para cada achado. Valores em reais por ano, sempre como faixa: estimativa, não promessa.", "",
         "## Resumo para decisão", ""]
    perda = {a["alavanca"]: a for a in ach if a["alavanca"].startswith("perda_")}
    if perda:
        tot = perda.get("perda_2_anos") or next(iter(perda.values()))
        anos = " e ".join(k[-4:] for k in ("perda_2025", "perda_2026") if k in perda)
        R.append(f"- **O que deixou de entrar:** {faixa(tot['valor_min'], tot['valor_max'])} do VAAR em {anos}. O motivo de cada ano está na tabela abaixo.")
    vaar = [a for a in ach if a["fonte"] == "VAAR" and a["valor_max"] and a["alavanca"] != "estimativa_2027" and not a["alavanca"].startswith("perda_")]
    if vaar:
        top = max(vaar, key=lambda a: a["valor_max"])
        R.append(f"- **A alavanca de maior valor no VAAR:** {ROTULO[top['alavanca']].lower()}. {top['fala'].split('. ')[0]}. Vale {cerca(top['valor_min'], top['valor_max'])} por ano.")
        vul = next((a for a in vaar if a["alavanca"] == "adequado_vulneraveis"), None)
        med = next((a for a in vaar if a["alavanca"] == "adequado_media"), None)
        if vul and med:
            R.append(f"- **Subir a nota de quem está atrás vale mais:** +5 pontos no adequado só entre os mais vulneráveis vale {cerca(vul['valor_min'], vul['valor_max'])}; só na média, {cerca(med['valor_min'], med['valor_max'])}.")
    n = defaultdict(set)
    for x in esc:
        n[x["grupo"]].add(x["codigo_inep"])
    R.append(f"- **Escolas:** {len(n['pouco_corte'])} a até {POUCO} pontos do adequado, {len(n['pouco_nivel'])} a até {POUCO} pontos do próximo nível, {len(n['muito_atras'])} mais de {LONGE} pontos abaixo do adequado (pelo menos uma disciplina e etapa).")
    R += ["", "## Como ler", "",
          "- **VAAR:** a parte do Fundeb que a União paga a quem cumpre cinco condições e melhora. São dois resultados, julgados em separado: aprendizagem (Saeb, aprovação, participação e desigualdade) e permanência (abandono e situação final). O total do país é fixo e é dividido pelo peso de cada rede: alunos × um fator de 1 a 2 pelo indicador.",
          "- **Aluno adequado:** quem passou do corte do Inep no Saeb (Língua Portuguesa 200 no 5º ano, 275 no 9º e 300 no médio; Matemática 225, 300 e 350). O próprio Inep chama o corte de provisório.",
          "- **Alunos a alcançar:** quantos alunos a rede precisa mudar de situação para a alavanca acontecer (aproximado). **Por aluno alcançado:** o meio da faixa dividido por eles; é a medida de esforço e retorno. A conta é proporcional: fazer metade rende cerca de metade.",
          "", "## Como o EduTrilha ajuda", "", *COMO_AJUDA,
          "", "## Alavancas da rede e a fala do parceiro", "", f"Contexto: {ctx}. Cada valor supõe as outras redes paradas; o total nacional do VAAR é fixo.", "",
          "| Fonte | Alavanca | Valor por ano | Alunos a alcançar | Por aluno alcançado | Recurso do EduTrilha | Fala do parceiro |", "|---|---|---|---|---|---|---|"]
    for a in ach:
        v = faixa(a["valor_min"], a["valor_max"]) if a["valor_max"] else "—"
        n = a.get("alunos")
        pa = reais_inteiros((a["valor_min"] + a["valor_max"]) / 2 / n) if n and a["valor_max"] and not a["alavanca"].startswith(("perda", "estimativa")) else "—"
        R.append(f"| {a['fonte']} | {ROTULO[a['alavanca']]} | {v} | {fmt(n) if n else '—'} | {pa} | {a.get('recurso') or '—'} | {a['fala']} |")
    R += ["", "## Escolas por grupo", "",
          f"Contexto: {ctx}, Saeb de 2025, média da escola por etapa. Uma linha por escola e etapa, com as duas disciplinas. O grupo da linha é o da disciplina mais perto do próximo passo. Escolas em ordem de nome, sem ranking.", ""]
    linhas = linhas_de_escola(esc)
    for g, rot in GRUPOS:
        xs = [l for l in linhas if l["grupo"] == g]
        if not xs:
            continue
        R += [f"### {rot} ({len(xs)} escolas e etapas)", "",
              "| Escola | " + ("Município | " if c < 100 else "") + "Etapa | Alunos | Ideb 2025 | Língua Portuguesa (até o adequado) | Matemática (até o adequado) |",
              "|---|" + ("---|" if c < 100 else "") + "---|---|---|---|---|"]
        for l in xs:
            nota = lambda d: "—" if d not in l else f"{fmt(l[d]['media'], 1)} ({'adequado' if not l[d]['falta'] else 'faltam ' + fmt(l[d]['falta'], 1) + (' até o ' + l[d]['alvo'] if l[d]['alvo'] != 'adequado' else '')})"
            R.append(f"| {l['nome']} | " + (f"{l['municipio']} | " if c < 100 else "") + f"{ETAPAS[l['etapa']][2]} | {fmt(l['alunos']) if l['alunos'] else '—'} | {fmt(l['ideb'], 1) if l['ideb'] else '—'} | {nota('LP')} | {nota('MT')} |")
        R.append("")
    R += ["## Limites", "",
          "- A média da escola não é o indicador do VAAR: o Inep usa a distribuição dos alunos e a desigualdade na rede. A lista mostra onde agir; o dinheiro é sempre da rede.",
          "- O valor de cada alavanca supõe as outras redes paradas. O total nacional do VAAR é fixo: se muitas redes melhorarem, o valor por aluno cai.",
          "- **Perda de 2025 e 2026:** a regra oficial aplicada como se a rede tivesse cumprido a condição que faltou, ou melhorado o resultado, com as outras redes paradas. O Inep não publicou os indicadores de 2025; usa-se o de 2026, que compara as mesmas edições do Saeb (2019 e 2023). Testada contra o FNDE, a conta acerta as 2.842 redes pagas em 2025, com erro típico de 7%; daí a faixa de 15% em 2025 e de 10% em 2026.",
          "- **Por que 2027 rende menos por aluno que 2026:** muito mais redes passaram a receber (cerca de 4.700, contra 3.000), e o total do país é quase o mesmo. Na rede típica que recebe pelos dois resultados, o valor por aluno cai de cerca de R$ 725 para cerca de R$ 280. A perda passada não é a medida do ganho futuro.",
          "- A faixa do VAAR vai do total de 2026 aos 8,1 bilhões estimados para 2027. A do ICMS vai do valor líquido (sem os 20% que vão ao Fundeb) ao bruto.",
          "- A participação no Saeb por escola não entra: o arquivo do Inep esconde o código da escola.",
          "- O próximo Saeb que muda o repasse é o de 2027. Os indicadores dizem o que mudou, não a causa.",
          "- Fontes: Inep (indicadores do VAAR, Saeb e Ideb 2025 por escola), FNDE, Seplag/AL (IQEAL) e Censo Escolar 2025; contas em `vaar_oficial.py` e `receita_por_desempenho.py`.", ""]
    return milhao("\n".join(R))


def todas_as_redes(D):
    """Todas as redes do VAAR de 2027. Escolas e ICMS só em Alagoas, por ora."""
    nomes = {int(r["c"]): r["nome"] for r in q("select codigo_ibge c, nome from observatorio.municipios")}
    ufs = {int(r["c"]): r["nome"] for r in q("select codigo_ibge c, nome from observatorio.ufs")}
    out = []
    for c in sorted({c for (c, a) in D["V"] if a == 2027}):
        if c < 100 and c in ufs:
            out.append((c, f"{ufs[c]}, rede estadual", "ESTADUAL" if c == 27 else None, None, None))
        elif c in nomes:
            out.append((c, nomes[c], "MUNICIPAL" if c // 100000 == 27 else None, None, None))
    return out


ORIG = {}


def gerar(todas=False):
    D = vo.carregar_vaar()
    ORIG["simular"] = acelerar()
    D25, R = com_2025(D), rp.carregar()
    tudo = []
    for c, nome, rede, pasta, arq in (todas_as_redes(D) if todas else REDES):
        esc = escolas(c, rede) if rede else []
        tudo.append((c, nome, pasta, arq, achados_rede(D, D25, R, c, nome, esc), esc))
    return tudo, D


def conferir_rapido(D, amostra=60):
    """A conta rápida tem de dar o mesmo que a original (vaar_oficial.simular), alavanca por alavanca."""
    import random
    rapido = vo.simular
    cs = random.Random(1).sample(sorted({c for (c, a) in D["V"] if a == 2027}), amostra) + [2704302, 2706307, 27]
    pior = 0.0
    for c in cs:
        if not alavancas_vaar(D, c):
            continue
        a = vo.alavancas(D, c)[0]
        vo.simular = ORIG["simular"]
        b = vo.alavancas(D, c)[0]
        vo.simular = rapido
        for (r1, v1), (r2, v2) in zip(a, b):
            assert r1 == r2
            pior = max(pior, abs(v1 - v2))
    assert pior < 1, f"conta rápida diverge em R$ {pior:.2f}"
    print(f"conta rápida confere em {len(cs)} redes (maior diferença R$ {pior:.4f})")


def conferir(tudo):
    for c, nome, _, _, ach, esc in tudo:
        for a in ach:
            assert a["fala"] and "promet" not in a["fala"].replace("não promessa", ""), a
            if a["valor_max"]:
                assert 0 <= a["valor_min"] <= a["valor_max"], a
                assert "R$" in a["fala"], a
        for x in esc:
            assert "R$" not in x["fala"], x
            assert x["grupo"] != "adequado" or x["media"] >= x["corte"]
            assert x["falta"] >= 0
        if c in (2704302, 2705507, 2706307, 27):
            print(c, nome, len(ach), "achados da rede;", len(esc), "escola×disciplina;", dict(Counter(x["grupo"] for x in esc)))
    print(len(tudo), "redes;", sum(len(t[4]) for t in tudo), "achados da rede;", sum(len(t[5]) for t in tudo), "de escola")


COLS_R = ["rede", "ordem", "fonte", "alavanca", "situacao", "valor_min", "valor_max", "alunos", "ano_ref", "fala", "recurso"]
COLS_E = ["codigo_inep", "rede", "etapa", "disciplina", "grupo", "media", "falta", "alvo", "rendimento", "ideb", "alunos", "fala", "recurso"]


def banco(tudo):
    def csvs(rows, cols):
        b = io.StringIO(); w = csv.writer(b, lineterminator="\n")
        for r in rows:
            w.writerow(["" if r.get(k) is None else (round(r[k], 2) if isinstance(r[k], float) else r[k]) for k in cols])
        return b.getvalue()
    a = csvs([x for t in tudo for x in t[4]], COLS_R)
    e = csvs([x for t in tudo for x in t[5]], COLS_E)
    sql = f"""begin;
drop table if exists observatorio.plano_da_rede, observatorio.plano_da_escola;
create table observatorio.plano_da_rede(rede int not null, ordem int not null, fonte text not null, alavanca text not null, situacao text not null,
  valor_min numeric, valor_max numeric, alunos int, ano_ref int not null, fala text not null, recurso text, primary key (rede, ordem));
create table observatorio.plano_da_escola(codigo_inep char(8) not null, rede int not null, etapa text not null, disciplina text not null, grupo text not null,
  media numeric not null, falta numeric not null, alvo text not null, rendimento numeric, ideb numeric, alunos int, fala text not null, recurso text not null,
  primary key (codigo_inep, etapa, disciplina));
comment on table observatorio.plano_da_rede is 'Plano de ganho: alavancas de receita ligadas ao resultado e fala do parceiro (gerado por plano_de_ganho.py).';
comment on column observatorio.plano_da_rede.alunos is 'Esforço: alunos que a rede precisa alcançar para a alavanca acontecer (aproximado, pelos números do indicador do Inep).';
comment on table observatorio.plano_da_escola is 'Plano de ganho: grupo de cada escola no Saeb 2025 (por pouco, muito atrás, adequado) e fala do parceiro.';
copy observatorio.plano_da_rede({','.join(COLS_R)}) from stdin with (format csv);
{a}\\.
copy observatorio.plano_da_escola({','.join(COLS_E)}) from stdin with (format csv);
{e}\\.
commit;
"""
    subprocess.run(["psql", "-d", "edutrilha", "-v", "ON_ERROR_STOP=1", "-q"], input=sql, text=True, check=True)
    print(q("select (select count(*) from observatorio.plano_da_rede) r, (select count(*) from observatorio.plano_da_escola) e")[0])


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "conferir"
    tudo, D = gerar(todas=modo == "banco")
    conferir(tudo)
    if modo == "conferir":
        conferir_rapido(D)
    elif modo == "md":
        for c, nome, pasta, arq, ach, esc in tudo:
            p = os.path.join(RAIZ, "conhecimento", "gestor", pasta, arq)
            open(p, "w", encoding="utf-8").write(md(c, nome, ach, esc))
            print("escrito", os.path.relpath(p, RAIZ))
    elif modo == "banco":
        banco(tudo)
