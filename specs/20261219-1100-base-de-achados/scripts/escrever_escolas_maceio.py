#!/usr/bin/env python3
"""Gera o .md das escolas da rede municipal de Maceió (só leitura no banco local edutrilha).

Uso: python3 escrever_escolas_maceio.py SAIDA.md
Lê: observatorio.instituicoes, municipios, censo_da_instituicao, ideb_da_instituicao, comparacao_posicao.
"""
import csv, io, subprocess, sys
from collections import defaultdict

IBGE = 2704302
ED = [2015, 2017, 2019, 2021, 2023, 2025]


def q(sql):
    out = subprocess.run(["psql", "-d", "edutrilha", "--csv", "-c", sql], capture_output=True, text=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(out)))


def f(x):
    return None if x in (None, "") else float(x)


def n1(x):
    return "—" if x is None else f"{x:.1f}".replace(".", ",").replace("-", "−")


def n2(x):
    return "—" if x is None else f"{x:.2f}".replace(".", ",").replace("-", "−")


def pct(x):
    return "—" if x is None else f"{x*100:.1f}%".replace(".", ",")


def ints(x):
    return "—" if x in (None, "") else f"{int(float(x)):,}".replace(",", ".")


SMALL = {"de", "da", "do", "das", "dos", "e", "a", "o"}
KEEP = {"CMEI", "EMEF", "EMEI", "EJA", "II", "III", "IV", "AL", "UFAL", "CAIC", "NEI"}


_ROM = __import__("re").compile(r"(?<![\wÀ-ÿ])(ii|iii|iv|vi|vii|viii|ix|xi|xii)(?![\wÀ-ÿ])", __import__("re").I)


def titulo(s):
    out = []
    for i, w in enumerate(s.split()):
        if w.upper() in KEEP:
            out.append(w.upper())
        elif w.lower() in SMALL and i > 0:
            out.append(w.lower())
        else:
            out.append(w.capitalize())
    return _ROM.sub(lambda m: m.group(1).upper(), " ".join(out))


V = {"ACIMA": "acima", "NA_FAIXA": "na faixa", "ABAIXO": "abaixo"}

escolas = q(f"""
select i.codigo_inep, i.nome, i.localizacao, c.matriculas_total, c.matriculas_creche, c.matriculas_pre_escola,
 c.matriculas_anos_iniciais, c.matriculas_anos_finais, c.matriculas_eja, c.matriculas_educacao_especial,
 c.turmas_total, c.docentes_total, c.salas_utilizadas, c.salas_climatizadas, c.tem_biblioteca, c.tem_quadra_esportes,
 c.tem_laboratorio_informatica, c.tem_rampa, c.tem_banheiro_acessivel, c.tem_esgoto_rede_publica,
 c.tem_sala_atendimento_especial, c.tem_atendimento_especializado, c.tem_parque_infantil, c.tem_internet,
 c.matriculas_integral_creche, c.matriculas_integral_pre_escola, c.matriculas_integral_anos_iniciais, c.matriculas_integral_anos_finais,
 c2.salas_utilizadas as salas_2023
from observatorio.instituicoes i
join observatorio.municipios m on m.id=i.municipio_id
join observatorio.censo_da_instituicao c on c.codigo_inep=i.codigo_inep and c.edicao=2025
left join observatorio.censo_da_instituicao c2 on c2.codigo_inep=i.codigo_inep and c2.edicao=2023
where m.codigo_ibge={IBGE} and i.rede ilike 'municipal'
order by i.nome""")

cods = ",".join(f"'{e['codigo_inep']}'" for e in escolas)
ideb = defaultdict(lambda: defaultdict(dict))
for r in q(f"select codigo_inep, etapa, edicao, ideb, rendimento, proficiencia_mt, proficiencia_lp, motivo_sem_divulgacao from observatorio.ideb_da_instituicao where codigo_inep in ({cods}) and edicao>=2015"):
    ideb[r["codigo_inep"]][r["etapa"]][int(r["edicao"])] = r

comp = defaultdict(dict)  # codigo -> (indicador, etapa) -> row
for r in q(f"select codigo, etapa, indicador, valor, inse_nivel, posicao_uf, posicao_br, posicao_br_inse, meta, atingiu_meta from observatorio.comparacao_posicao where nivel='ESCOLA' and edicao=2025 and codigo in ({cods})"):
    comp[r["codigo"]][(r["indicador"], r["etapa"])] = r


def get(cod, ind, etapa=None):
    d = comp[cod]
    if etapa:
        return d.get((ind, etapa))
    for (i, e), r in d.items():
        if i == ind and e in ("AI", "AF", "AI+AF", "EI"):
            return r
    return None


def serie(cod, etapa):
    s = ideb[cod].get(etapa, {})
    return {e: s[e] for e in ED if e in s}


def tem_dado(r):
    return f(r["ideb"]) is not None or f(r["rendimento"]) is not None


def quadro(cod, etapa):
    s = serie(cod, etapa)
    s = {e: r for e, r in s.items() if tem_dado(r) or r["motivo_sem_divulgacao"]}
    if not s:
        return None
    linhas = ["| Edição | Ideb | Aprovação | Saeb Matemática | Saeb Português |", "|---|---|---|---|---|"]
    for e, r in s.items():
        if f(r["ideb"]) is None:
            mot = r["motivo_sem_divulgacao"]
            linhas.append(f"| {e} | sem resultado{f' ({mot})' if mot else ''} | {pct(f(r['rendimento']))} | | |")
        else:
            linhas.append(f"| {e} | {n1(f(r['ideb']))} | {pct(f(r['rendimento']))} | {n1(f(r['proficiencia_mt']))} | {n1(f(r['proficiencia_lp']))} |")
    return "\n".join(linhas)


def com_ideb(cod, etapa):
    return [(e, r) for e, r in serie(cod, etapa).items() if f(r["ideb"]) is not None]


def leitura(cod, etapa, rot):
    """frases de leitura por etapa; devolve lista de frases e marcador de direção."""
    pts = com_ideb(cod, etapa)
    fr, direcao = [], None
    if len(pts) >= 2:
        (ea, a), (eb, b) = pts[-2], pts[-1]
        d = f(b["ideb"]) - f(a["ideb"])
        da = (f(b["rendimento"]) - f(a["rendimento"])) * 100 if f(a["rendimento"]) is not None and f(b["rendimento"]) is not None else None
        mt = f(b["proficiencia_mt"]) - f(a["proficiencia_mt"]) if f(b["proficiencia_mt"]) is not None and f(a["proficiencia_mt"]) is not None else None
        lp = f(b["proficiencia_lp"]) - f(a["proficiencia_lp"]) if f(b["proficiencia_lp"]) is not None and f(a["proficiencia_lp"]) is not None else None
        verbo = "subiu" if d >= 0.3 else "caiu" if d <= -0.3 else "ficou estável"
        direcao = 1 if d >= 0.3 else -1 if d <= -0.3 else 0
        txt = f"{rot}: entre {ea} e {eb}, o Ideb {verbo} ({n1(f(a['ideb']))} → {n1(f(b['ideb']))})"
        det = []
        if da is not None:
            det.append(f"aprovação {pct(f(a['rendimento']))} → {pct(f(b['rendimento']))}")
        if mt is not None:
            det.append(f"Matemática {'+' if mt>=0 else '−'}{abs(mt):.1f}".replace(".", ",") + " pontos")
        if lp is not None:
            det.append(f"Português {'+' if lp>=0 else '−'}{abs(lp):.1f}".replace(".", ",") + " pontos")
        txt += "; " + "; ".join(det) + "." if det else "."
        fr.append(txt)
        if direcao != 0 and da is not None and mt is not None and lp is not None:
            saeb = (abs(mt) + abs(lp)) / 2
            if abs(da) < 2 and saeb >= 8:
                fr.append("A variação vem do Saeb, não do fluxo: a aprovação quase não mudou.")
            elif abs(da) >= 5 and saeb < 8:
                fr.append("A variação vem do fluxo (aprovação), não do Saeb.")
            elif abs(da) >= 5 and saeb >= 8:
                fr.append("A variação vem da aprovação e do Saeb ao mesmo tempo.")
    if len(pts) >= 3:
        ids = [(ed, f(r["ideb"])) for ed, r in pts]
        pico = max(ids, key=lambda x: x[1])
        fundo = min(ids, key=lambda x: x[1])
        ult = ids[-1]
        if pico[0] != ult[0] and pico[1] - ult[1] >= 1.0:
            fr.append(f"Em relação ao pico de {pico[0]} ({n1(pico[1])}), o Ideb de {ult[0]} está {n1(pico[1]-ult[1])} pontos abaixo.")
        elif fundo[0] != ult[0] and ult[1] - fundo[1] >= 1.0 and fundo[0] != ids[0][0]:
            fr.append(f"Em relação ao ponto mais baixo ({fundo[0]}, {n1(fundo[1])}), o Ideb de {ult[0]} está {n1(ult[1]-fundo[1])} pontos acima.")
    if len(pts) >= 4:
        ids = [f(r["ideb"]) for _, r in pts]
        ap = [f(r["rendimento"]) * 100 for _, r in pts if f(r["rendimento"]) is not None]
        if max(ids) - min(ids) >= 2.0 or (ap and max(ap) - min(ap) >= 15):
            fr.append("Série instável (Ideb entre " + n1(min(ids)) + " e " + n1(max(ids)) + (f"; aprovação entre {min(ap):.0f}% e {max(ap):.0f}%" if ap else "") + "): não ler a variação entre duas edições como tendência.")
    if len(pts) == 1:
        fr.append("Só há um resultado de Ideb; sem tendência.")
    return fr, direcao


def posicao(cod, etapa, rot):
    d = {i: get(cod, i, etapa) for i in ("ideb", "matematica", "portugues", "aprovacao")}
    if not d["ideb"]:
        return None, []
    r = d["ideb"]
    meta = f(r["meta"])
    linha = f"{rot}: Ideb {n1(f(r['valor']))}"
    if meta is not None:
        linha += f", {'acima da meta' if r['atingiu_meta']=='t' else 'abaixo da meta'} ({n2(meta)})"
        _v = f(r['valor'])
        if _v is not None and (round(_v, 1) >= meta) != (r['atingiu_meta'] == 't'):
            linha += " — classificação do Observatório, que usa o Ideb não arredondado; com o valor de uma casa decimal exibido aqui parece o contrário"
    inse = r["inse_nivel"]
    veredito = {}
    for k, nome in (("ideb", "Ideb"), ("matematica", "Matemática"), ("portugues", "Português"), ("aprovacao", "aprovação")):
        x = d[k]
        if x:
            veredito[nome] = (x["posicao_uf"], x["posicao_br"], x["posicao_br_inse"])
    partes = []
    for nome, (uf, br, bi) in veredito.items():
        t = f"{nome}: Brasil {V.get(br,'—')}"
        if bi:
            t += f", Brasil de mesmo INSE (nível {inse}) {V.get(bi,'—')}"
        t += f", Alagoas {V.get(uf,'—')}"
        partes.append(t)
    mud = []
    for nome, vv in veredito.items():
        if nome == "aprovação":
            continue
        if "ABAIXO" in {v for v in vv if v} and len({v for v in vv if v}) > 1:
            mud.append(f"{nome}: o veredito muda conforme o grupo (" + "; ".join(f"{g} {V.get(v,'—')}" for g, v in zip(["Alagoas", "Brasil", f"Brasil de mesmo INSE (nível {inse})"], [vv[0], vv[1], vv[2]]) if v) + ").")
    return linha + ".", partes, mud


def rv(cod, ind):
    r = get(cod, ind)
    if not r:
        return None
    return r


import math, statistics

ETR = {"ANOS_INICIAIS": "anos iniciais", "ANOS_FINAIS": "anos finais"}
NOME = {e["codigo_inep"]: titulo(e["nome"]) for e in escolas}
ESC = {e["codigo_inep"]: e for e in escolas}
import unicodedata
BAIRRO = {r["co_entidade"].zfill(8): titulo("".join(ch for ch in unicodedata.normalize("NFD", r["no_bairro"]) if unicodedata.category(ch) != "Mn")) for r in q(f"select co_entidade, no_bairro from staging.tb_unidade_ensino_censo_inep where nu_ano_censo=2025 and co_municipio={IBGE} and no_bairro is not null") if r["no_bairro"]}

# Ideb 2025 e variação 2023→2025 por etapa, dentro da rede municipal
I25 = {et: {} for et in ETR}
D = {et: {} for et in ETR}
for cod in NOME:
    for et in ETR:
        r = comp[cod].get(("ideb", et))
        if r and f(r["valor"]) is not None:
            I25[et][cod] = f(r["valor"])
        s_ = serie(cod, et)
        if 2023 in s_ and 2025 in s_ and f(s_[2023]["ideb"]) is not None and f(s_[2025]["ideb"]) is not None:
            D[et][cod] = f(s_[2025]["ideb"]) - f(s_[2023]["ideb"])


def rank_desc(d, cod):
    ordem = sorted(d.values(), reverse=True)
    return 1 + sum(1 for v in ordem if v > d[cod])


def dec(n):
    return max(1, math.ceil(0.1 * n))


def serie_vals(ind):
    out = {}
    for cod in NOME:
        r = get(cod, ind)
        if r and f(r["valor"]) is not None:
            out[cod] = f(r["valor"])
    return out


APT = serie_vals("alunos_por_turma")
INF = serie_vals("infraestrutura")
ESPEC = {c: int(float(ESC[c]["matriculas_educacao_especial"] or 0)) for c in NOME}
MATR = {c: int(float(ESC[c]["matriculas_total"] or 0)) for c in NOME}
p90 = lambda v: sorted(v)[int(0.9 * (len(v) - 1))]
p10 = lambda v: sorted(v)[int(0.1 * (len(v) - 1))]
T90 = p90(list(APT.values()))
I10 = p10(list(INF.values()))
I90 = p90(list(INF.values()))
E75 = sorted(ESPEC.values())[int(0.75 * (len(ESPEC) - 1))]
E90 = p90([v for v in ESPEC.values() if v > 0])
M95 = sorted(MATR.values(), reverse=True)[4]


INFANTIL = [c for c in NOME if all(int(float(ESC[c][k] or 0)) == 0 for k in ("matriculas_anos_iniciais", "matriculas_anos_finais", "matriculas_eja")) and not any(c in I25[et] for et in ETR)]
TURM_I = {c: MATR[c] / float(ESC[c]["turmas_total"]) for c in INFANTIL if ESC[c]["turmas_total"] and float(ESC[c]["turmas_total"]) > 0}
DOC_I = {c: MATR[c] / float(ESC[c]["docentes_total"]) for c in INFANTIL if ESC[c]["docentes_total"] and float(ESC[c]["docentes_total"]) > 0}
TI90, TI10 = p90(list(TURM_I.values())), p10(list(TURM_I.values()))
DI90 = p90(list(DOC_I.values()))
MI = sorted((MATR[c] for c in INFANTIL), reverse=True)
MI3 = MI[2]


def destaques_infantil(cod, out):
    if cod in TURM_I and TURM_I[cod] >= TI90:
        out.append((1, f"(−) Turmas grandes para a educação infantil: {n1(TURM_I[cod])} alunos por turma, entre os 10% mais altos das {len(INFANTIL)} unidades de educação infantil da rede (mediana {n1(statistics.median(TURM_I.values()))})."))
    if cod in DOC_I and DOC_I[cod] >= DI90:
        out.append((1, f"(−) {n1(DOC_I[cod])} alunos por docente, entre os 10% mais altos das unidades de educação infantil (mediana {n1(statistics.median(DOC_I.values()))})."))
    if cod in TURM_I and TURM_I[cod] <= TI10:
        out.append((0, f"(+) Turmas pequenas para a educação infantil: {n1(TURM_I[cod])} alunos por turma, entre os 10% mais baixos das unidades (mediana {n1(statistics.median(TURM_I.values()))})."))
    if cod in INFANTIL and MATR[cod] >= MI3:
        out.append((2, f"(•) Uma das três maiores unidades de educação infantil da rede: {ints(MATR[cod])} matrículas."))
    e = ESC[cod]
    c, pr = int(float(e["matriculas_creche"] or 0)), int(float(e["matriculas_pre_escola"] or 0))
    ic = int(float(e["matriculas_integral_creche"] or 0))
    if cod in INFANTIL and c >= 30 and ic == 0:
        out.append((1, f"(−) Tem {c} matrículas de creche e nenhuma em tempo integral."))


def destaques(cod):
    e = ESC[cod]
    out = []
    destaques_infantil(cod, out)
    for et, rot in ETR.items():
        if cod not in I25[et]:
            continue
        n = len(I25[et])
        rk = rank_desc(I25[et], cod)
        v = I25[et][cod]
        if rk <= dec(n):
            out.append((0, f"(+) Ideb dos {rot} de {n1(v)}: {rk}º entre as {n} escolas municipais com Ideb nessa etapa em 2025 (mediana da rede {n1(statistics.median(I25[et].values()))})."))
        elif rk > n - dec(n):
            out.append((1, f"(−) Ideb dos {rot} de {n1(v)}: {rk}º entre as {n} escolas municipais com Ideb nessa etapa em 2025, entre os 10% mais baixos (mediana da rede {n1(statistics.median(I25[et].values()))})."))
        if cod in D[et]:
            m = len(D[et])
            dv = D[et][cod]
            rk2 = rank_desc(D[et], cod)
            if rk2 <= dec(m) and dv >= 0.5:
                out.append((0, f"(+) Uma das maiores altas da rede nos {rot} entre 2023 e 2025: Ideb {'+' if dv>=0 else '−'}{n1(abs(dv))} ({rk2}º de {m} escolas)."))
            elif rk2 > m - dec(m) and dv <= -0.5:
                out.append((1, f"(−) Uma das maiores quedas da rede nos {rot} entre 2023 e 2025: Ideb {n1(dv)} ({m - rk2 + 1}ª maior queda entre {m} escolas)."))
        r = comp[cod].get(("ideb", et))
        if r:
            vs = [r["posicao_uf"], r["posicao_br"], r["posicao_br_inse"]]
            vs = [x for x in vs if x]
            if vs and all(x == "ABAIXO" for x in vs):
                out.append((1, f"(−) Nos {rot}, o Ideb está abaixo dos pares em todos os grupos de comparação (Alagoas, Brasil" + (", Brasil de mesmo INSE" if r["posicao_br_inse"] else "") + ")."))
            elif vs and "ABAIXO" not in vs and "ACIMA" in vs and sum(x == "ACIMA" for x in vs) >= 2:
                out.append((0, f"(+) Nos {rot}, o Ideb está acima dos pares em pelo menos dois grupos e em nenhum abaixo."))
            meta = f(r["meta"])
            if meta is not None and f(r["valor"]) is not None:
                gap = f(r["valor"]) - meta
                if gap <= -0.8:
                    out.append((1, f"(−) Nos {rot}, o Ideb está {n1(-gap)} pontos abaixo da meta ({n2(meta)})."))
                elif gap >= 0.8:
                    out.append((0, f"(+) Nos {rot}, o Ideb está {n1(gap)} pontos acima da meta ({n2(meta)})."))
        s_ = serie(cod, et)
        if 2025 in s_ and f(s_[2025]["rendimento"]) is not None and f(s_[2025]["rendimento"]) < 0.90 and f(s_[2025]["ideb"]) is not None:
            out.append((1, f"(−) Aprovação de {pct(f(s_[2025]['rendimento']))} nos {rot}: abaixo de 90%."))
    if cod in APT and APT[cod] >= T90:
        out.append((1, f"(−) Turmas grandes: {n1(APT[cod])} alunos por turma, entre os 10% mais altos da rede (mediana {n1(statistics.median(APT.values()))})."))
    if cod in INF:
        if INF[cod] <= I10:
            out.append((1, f"(−) Nota de infraestrutura {n1(INF[cod])}, entre as 10% mais baixas da rede (mediana {n1(statistics.median(INF.values()))})."))
        elif INF[cod] >= I90:
            out.append((0, f"(+) Nota de infraestrutura {n1(INF[cod])}, entre as 10% mais altas da rede (mediana {n1(statistics.median(INF.values()))})."))
    acess = (e["tem_rampa"] == "t") + (e["tem_banheiro_acessivel"] == "t")
    esp = ESPEC[cod]
    if esp >= E90 and acess == 0:
        out.append((1, f"(−) Atende {esp} alunos de educação especial (entre os 10% maiores números da rede) e declara não ter rampa nem banheiro acessível."))
    elif esp >= E75 and esp > 0 and acess == 2 and e["tem_atendimento_especializado"] == "t":
        out.append((0, f"(+) Atende {esp} alunos de educação especial com rampa, banheiro acessível e atendimento educacional especializado."))
    if MATR[cod] >= M95 and cod not in INFANTIL:
        out.append((2, f"(•) Uma das cinco maiores unidades da rede: {ints(MATR[cod])} matrículas."))
    return out


def posicao_rede(cod):
    """Sem destaque extremo: mostra onde a unidade fica na rede, com números."""
    base = "Sem destaque extremo em 2025 (nem entre os 10% mais altos nem entre os 10% mais baixos da rede). Posição na rede:"
    partes = []
    for et, rot in ETR.items():
        if cod in I25[et]:
            n = len(I25[et]); r = rank_desc(I25[et], cod)
            txt = f"Ideb dos {rot} {n1(I25[et][cod])}, {r}º entre {n} escolas da rede (mediana {n1(statistics.median(I25[et].values()))})"
            if cod in D[et]:
                txt += f"; variação 2023→2025 {'+' if D[et][cod] >= 0 else '−'}{n1(abs(D[et][cod]))} (mediana da rede {'+' if statistics.median(D[et].values()) >= 0 else '−'}{n1(abs(statistics.median(D[et].values())))})"
            partes.append(txt)
    if cod in APT and cod not in INFANTIL:
        partes.append(f"alunos por turma {n1(APT[cod])} (mediana da rede {n1(statistics.median(APT.values()))})")
    if cod in INFANTIL:
        if cod in TURM_I:
            partes.append(f"alunos por turma {n1(TURM_I[cod])}, {1 + sum(1 for v in TURM_I.values() if v > TURM_I[cod])}º maior entre {len(TURM_I)} unidades de educação infantil (mediana {n1(statistics.median(TURM_I.values()))})")
        if cod in DOC_I:
            partes.append(f"alunos por docente {n1(DOC_I[cod])} (mediana {n1(statistics.median(DOC_I.values()))})")
        partes.append(f"{ints(MATR[cod])} matrículas, {1 + sum(1 for c in INFANTIL if MATR[c] > MATR[cod])}º maior entre {len(INFANTIL)} unidades infantis (mediana {ints(statistics.median([MATR[c] for c in INFANTIL]))})")
        partes.append("sem Ideb nem Saeb, não há dado de aprendizagem")
    return base + " " + "; ".join(partes) + "."


def bloco(e):
    cod = e["codigo_inep"]
    nome = titulo(e["nome"])
    mat = {k: int(float(e[k] or 0)) for k in ("matriculas_total", "matriculas_creche", "matriculas_pre_escola", "matriculas_anos_iniciais", "matriculas_anos_finais", "matriculas_eja", "matriculas_educacao_especial")}
    etapas = []
    for k, rot in (("matriculas_creche", "creche"), ("matriculas_pre_escola", "pré-escola"), ("matriculas_anos_iniciais", "anos iniciais"), ("matriculas_anos_finais", "anos finais"), ("matriculas_eja", "EJA")):
        if mat[k] > 0:
            etapas.append((rot, mat[k]))
    inf_so = mat["matriculas_anos_iniciais"] == 0 and mat["matriculas_anos_finais"] == 0 and mat["matriculas_eja"] == 0
    tipo = "Unidade municipal de educação infantil" if (inf_so and ("cmei" in e["nome"].lower() or "infantil" in e["nome"].lower())) else "Escola municipal"
    loc = "urbana" if e["localizacao"].upper().startswith("URB") else "rural"
    cab = f"## {nome} — Maceió/AL (INEP {cod})" + (" — " + ", ".join(r for r, _ in etapas) if etapas else "")
    L = [cab, ""]
    ident = f"**Identificação.** {tipo} {loc} de Maceió" + (f", {'localidade' if BAIRRO[cod].lower().startswith(('zona ', 'distrito', 'povoado', 'sitio', 'assentamento')) else 'bairro'} {BAIRRO[cod]}" if BAIRRO.get(cod) else "") + ". " + ("Matrículas: " + "; ".join(f"{r} {ints(n)}" for r, n in etapas) + f" (total {ints(mat['matriculas_total'])}). " if etapas else ("**Sem matrículas registradas no Censo 2025** (provável unidade inativa, de apoio ou sem preenchimento; confirmar com a Secretaria antes de tratar como escola em funcionamento). " if mat["matriculas_total"] == 0 else f"Matrículas: {ints(mat['matriculas_total'])}. "))
    ident += f"{ints(e['turmas_total'])} turmas, {ints(e['docentes_total'])} docentes, {ints(e['salas_utilizadas'])} salas utilizadas"
    ident += f" ({ints(e['salas_climatizadas'])} climatizadas). Censo 2025."
    integ = sum(int(float(e[k] or 0)) for k in ("matriculas_integral_creche", "matriculas_integral_pre_escola", "matriculas_integral_anos_iniciais", "matriculas_integral_anos_finais"))
    if integ and mat["matriculas_total"] and integ / mat["matriculas_total"] >= 0.05:
        ident += f" Matrículas em tempo integral: {ints(integ)} ({integ/mat['matriculas_total']*100:.0f}% do total)."
    L += [ident, ""]
    dst = destaques(cod)
    if dst:
        L += ["**Destaques (relativos à rede municipal de Maceió e aos pares).**"] + ["- " + t for _, t in sorted(dst, key=lambda x: x[0])] + [""]
    else:
        L += ["**Destaques.** " + posicao_rede(cod), ""]

    alertas = []
    s23 = f(e["salas_2023"])
    s25 = f(e["salas_utilizadas"])
    tur = f(e["turmas_total"]) or 0
    if s25 and ((s23 and s23 > 0 and s25 / s23 >= 3 and s25 >= 20) or (tur and s25 >= 30 and s25 >= 3 * tur)):
        alertas.append(f"O Censo 2025 registra {ints(s25)} salas utilizadas ({ints(s23)} em 2023, {ints(tur)} turmas), valor que parece erro de preenchimento; não usar.")

    et_rot = [("ANOS_INICIAIS", "anos iniciais"), ("ANOS_FINAIS", "anos finais")]
    tem_ideb = any(com_ideb(cod, et) for et, _ in et_rot)
    direcoes = {}
    if tem_ideb:
        for et, rot in et_rot:
            q_ = quadro(cod, et)
            if q_:
                L += [f"**Resultado — {rot}.**", "", q_, ""]
        L.append("**Posição em 2025.**")
        for et, rot in et_rot:
            p = posicao(cod, et, rot.capitalize())
            if p[0] is None:
                if quadro(cod, et):
                    L.append(f"- {rot.capitalize()}: sem Ideb divulgado em 2025.")
                continue
            linha, partes, mud = p
            L.append(f"- {linha} " + "; ".join(partes) + ".")
            for m in mud:
                L.append(f"  - {m}")
        L.append("")
        lit = []
        for et, rot in et_rot:
            fr, d = leitura(cod, et, rot.capitalize())
            direcoes[et] = d
            lit += fr
        if direcoes.get("ANOS_INICIAIS") is not None and direcoes.get("ANOS_FINAIS") is not None and direcoes["ANOS_INICIAIS"] * direcoes["ANOS_FINAIS"] == -1:
            lit.append("As duas etapas andam em sentidos opostos na mesma escola.")
        if lit:
            L += ["**Leitura.** " + " ".join(lit), ""]
        faltas = []
        for et, rot in et_rot:
            for ed, r in serie(cod, et).items():
                if f(r["ideb"]) is None and r["motivo_sem_divulgacao"] and any(f(x["ideb"]) is not None for x in serie(cod, et).values()):
                    faltas.append(f"{rot} {ed} ({r['motivo_sem_divulgacao']})")
        res = []
        if faltas:
            LEG = {"ND": "participantes insuficientes no Saeb", "ND*": "solicitação de não divulgação", "ND**": "situação adversa na aplicação", "ND***": "20% ou mais do material extraviado"}
            cods_f = sorted({x[x.rfind("(")+1:-1] for x in faltas})
            res.append("Edições sem resultado divulgado: " + ", ".join(faltas) + ". " + "; ".join(f"{c} = {LEG.get(c, c)}" for c in cods_f) + ".")
        _mk = {"ANOS_INICIAIS": "matriculas_anos_iniciais", "ANOS_FINAIS": "matriculas_anos_finais"}
        hist = [rot for et, rot in et_rot if quadro(cod, et) and mat[_mk[et]] == 0]
        if hist:
            res.append("A unidade não registra matrículas de " + " nem de ".join(hist) + " no Censo 2025; os resultados dessa etapa são históricos.")
        res.append("Os dados não dizem o que mudou na escola.")
        L += ["**Ressalvas.** " + " ".join(alertas + res), ""]
    else:
        L += ["**Resultado.** Esta unidade não tem Ideb nem Saeb divulgados. **Os dados não permitem afirmar nada sobre a aprendizagem das crianças.**" + (" " + " ".join(alertas) if alertas else ""), ""]

    # estrutura
    t = rv(cod, "alunos_por_turma")
    p = rv(cod, "alunos_por_professor")
    ft = rv(cod, "tecnicos_total")
    fi = rv(cod, "infraestrutura")
    est = []

    def ver(r, quanto, nome):
        if not r:
            return None
        return f"{nome} {n1(f(r['valor']))} (Brasil {V.get(r['posicao_br'],'—')}, Alagoas {V.get(r['posicao_uf'],'—')})"
    for r, nome in ((t, "alunos por turma"), (p, "alunos por professor"), (ft, "técnicos de apoio (por escola)"), (fi, "nota de infraestrutura")):
        x = ver(r, None, nome)
        if x:
            est.append(x)
    if not est and e["turmas_total"] and float(e["turmas_total"] or 0) > 0 and mat["matriculas_total"]:
        at = mat["matriculas_total"] / float(e["turmas_total"])
        ad = mat["matriculas_total"] / float(e["docentes_total"]) if e["docentes_total"] and float(e["docentes_total"]) > 0 else None
        est_txt = f"Sem grupo de comparação (cálculo próprio sobre o Censo): alunos por turma {n1(at)}" + (f"; alunos por docente {n1(ad)}" if ad else "") + "."
    elif est:
        est_txt = "Comparação com pares (mesma rede, etapa e porte; \"abaixo\" é pior: turmas maiores, menos técnicos ou menor nota): " + "; ".join(est) + "."
    else:
        est_txt = ""
    sim = lambda k: e[k] == "t"
    itens = [("biblioteca", "tem_biblioteca"), ("quadra de esportes", "tem_quadra_esportes"), ("laboratório de informática", "tem_laboratorio_informatica"), ("parque infantil", "tem_parque_infantil"), ("rampa", "tem_rampa"), ("banheiro acessível", "tem_banheiro_acessivel"), ("esgoto da rede pública", "tem_esgoto_rede_publica"), ("internet", "tem_internet")]
    tem = [n for n, k in itens if sim(k)]
    nao = [n for n, k in itens if not sim(k)]
    est2 = f"Tem: {', '.join(tem) if tem else 'nenhum dos itens listados'}. Não declara: {', '.join(nao) if nao else 'nenhum item faltante entre os listados'}."
    esp = mat["matriculas_educacao_especial"]
    insc = f"Atende {ints(esp)} alunos de educação especial" if esp else "Não registra matrículas de educação especial"
    insc += "; " + ("tem sala de atendimento especial" if sim("tem_sala_atendimento_especial") else "não tem sala de atendimento especial") + "; " + ("oferece atendimento educacional especializado" if sim("tem_atendimento_especializado") else "não declara atendimento educacional especializado") + "."
    if esp and not (sim("tem_rampa") or sim("tem_banheiro_acessivel")):
        insc += " **Declara não ter rampa nem banheiro acessível** (dado declarado ao Censo; não verificado em campo, e uma escola térrea pode não precisar de rampa)."
    L += ["**Estrutura e pessoal.** " + (est_txt + " " if est_txt else "") + est2 + " " + insc, "", "---", ""]
    return "\n".join(L)


cab = f"""# Maceió (AL, IBGE {IBGE}): escolas da rede municipal, uma a uma

Uso: conversar com a gestão sobre cada unidade da rede municipal de Maceió ({len(escolas)} unidades com Censo Escolar 2025). Contexto: Maceió, rede municipal, escola por escola.

## Como ler
- **Fontes:** Censo Escolar 2025 e 2023 (Inep), Ideb e Saeb por escola (Inep), comparação com pares calculada pelo Observatório.
- **Pares:** escolas da mesma rede, etapa e porte, no Brasil e em Alagoas; "mesmo INSE" restringe ao mesmo nível socioeconômico. "Acima", "na faixa" e "abaixo" referem-se aos quartis do grupo. Em razões de estrutura (alunos por turma ou por professor, técnicos), **"abaixo" é pior**.
- **Causas não aparecem nos dados.** Uma queda ou alta de uma escola não diz o que a explica.
- **Série instável ou com poucas edições:** não ler variação entre duas edições como tendência.
- **Educação infantil não tem Ideb nem Saeb.** As unidades só de creche e pré-escola têm bloco descritivo.
- **Dados declaratórios:** estrutura, matrículas e pessoal vêm do Censo Escolar, preenchido pela própria escola.
- O texto foi gerado a partir das tabelas do Observatório; frases de leitura seguem regras fixas (variação do Ideb, causa aparente entre fluxo e Saeb, série instável, etapas divergentes, valor improvável no Censo).

"""

def lista(et, ordem_desc, k=5):
    ks = sorted(I25[et], key=lambda c: I25[et][c], reverse=ordem_desc)[:k]
    return "; ".join(f"{NOME[c]} (INEP {c}) {n1(I25[et][c])}" for c in ks)


def listad(et, desc, k=5):
    ks = [c for c in sorted(D[et], key=lambda c: D[et][c], reverse=desc) if (D[et][c] >= 0.05 if desc else D[et][c] <= -0.05)][:k]
    if not ks:
        return "nenhuma escola" + (" subiu" if desc else " caiu") + " 0,1 ou mais"
    return "; ".join(f"{NOME[c]} (INEP {c}) {'+' if D[et][c]>=0 else '−'}{n1(abs(D[et][c]))}" for c in ks)


def pares_baixo(et):
    out = []
    for c in NOME:
        r = comp[c].get(("ideb", et))
        if r:
            vs = [x for x in (r["posicao_uf"], r["posicao_br"], r["posicao_br_inse"]) if x]
            if vs and all(x == "ABAIXO" for x in vs):
                out.append(c)
    return out


pan = ["## Panorama da rede municipal (Ideb 2025)", "", "Contexto: Maceió, rede municipal, panorama. Escolas com Ideb divulgado em 2025 e a comparação com os pares."]
for et, rot in ETR.items():
    n = len(I25[et])
    if not n:
        continue
    acima = sum(1 for c in I25[et] if comp[c][("ideb", et)]["atingiu_meta"] == "t")
    pb = pares_baixo(et)
    pan += ["", f"**{rot.capitalize()}: {n} escolas com Ideb em 2025.** Mediana {n1(statistics.median(I25[et].values()))}; mínimo {n1(min(I25[et].values()))}; máximo {n1(max(I25[et].values()))}. {acima} de {n} atingiram a meta calculada pelo EduTrilha.",
            f"- Cinco maiores: {lista(et, True)}.", f"- Cinco menores: {lista(et, False)}.",
            f"- Maiores altas 2023→2025 ({len(D[et])} escolas comparáveis): {listad(et, True)}.", f"- Maiores quedas 2023→2025: {listad(et, False)}.",
            f"- Escolas abaixo dos pares em todos os grupos: {len(pb)} de {n}" + (": " + "; ".join(f"{NOME[c]} (INEP {c})" for c in pb[:12]) + ("; e outras." if len(pb) > 12 else ".") if pb else ".")]
semacess = [c for c in NOME if ESPEC[c] > 0 and ESC[c]["tem_rampa"] != "t" and ESC[c]["tem_banheiro_acessivel"] != "t"]
top_sem = sorted(semacess, key=lambda c: -ESPEC[c])[:5]
pan += ["", f"**Inclusão e acessibilidade.** {len(semacess)} {'escola atende' if len(semacess)==1 else 'escolas atendem'} educação especial e {'declara' if len(semacess)==1 else 'declaram'} não ter rampa nem banheiro acessível, somando {sum(ESPEC[c] for c in semacess)} matrículas de educação especial. Maiores casos: " + "; ".join(f"{NOME[c]} (INEP {c}) {ESPEC[c]}" for c in top_sem) + ".",
        "", f"**Turmas.** Alunos por turma: mediana {n1(statistics.median(APT.values()))}; as cinco maiores: " + "; ".join(f"{NOME[c]} (INEP {c}) {n1(APT[c])}" for c in sorted(APT, key=lambda c: -APT[c])[:5]) + ".",
        "", f"**Infraestrutura.** Nota mediana {n1(statistics.median(INF.values()))}; as cinco menores: " + "; ".join(f"{NOME[c]} (INEP {c}) {n1(INF[c])}" for c in sorted(INF, key=lambda c: INF[c])[:5]) + ".", ""]
cab = cab + "\n".join(pan) + "\n\n"

def nb(c):
    return BAIRRO.get(c, "bairro não informado")


def cab_r(txt):
    return f"Contexto: Maceió/AL (IBGE {IBGE}), rede municipal, Ideb 2025 e Censo Escolar 2025. {txt}"


def tabela_ranking(et, rot):
    ks = sorted(I25[et], key=lambda c: -I25[et][c])
    n = len(ks)
    out = []
    lote = 22
    pos = {}
    ant = None
    for i, c in enumerate(ks):
        if ant is None or I25[et][c] != ant[1]:
            ant = (i + 1, I25[et][c])
        pos[c] = ant[0]
    for a in range(0, n, lote):
        parte = ks[a:a + lote]
        out += [f"### Ranking do Ideb 2025, {rot}, escolas municipais de Maceió: posições {pos[parte[0]]} a {pos[parte[-1]]} de {n}", "",
                cab_r(f"Ranking das {n} escolas municipais com Ideb divulgado em 2025 nos {rot}, da maior para a menor nota (empates dividem a posição). Meta = meta para 2025 calculada pelo EduTrilha (o Inep publicou metas só até 2021)."), "",
                "| Pos. | Escola (INEP) | Bairro | Ideb 2025 | Aprovação 2025 | Variação 2023→2025 | Meta |", "|---|---|---|---|---|---|---|"]
        for c in parte:
            r = comp[c][("ideb", et)]
            ap = f(ideb[c][et].get(2025, {}).get("rendimento")) if ideb[c].get(et) else None
            d = D[et].get(c)
            out.append(f"| {pos[c]} | {NOME[c]} ({c}) | {nb(c)} | {n1(I25[et][c])} | {pct(ap)} | {('+' if d >= 0 else '−') + n1(abs(d)) if d is not None else 'sem 2023'} | {'atingiu' if r['atingiu_meta']=='t' else ('não atingiu' if r['atingiu_meta']=='f' else '—')} |")
        out.append("")
    return out


def tabela_var(et, rot):
    ks = sorted(D[et], key=lambda c: -D[et][c])
    out = [f"### Variação do Ideb de 2023 para 2025, {rot}, escolas municipais de Maceió ({len(ks)} escolas comparáveis)", "",
           cab_r(f"Da maior alta à maior queda. Variação de uma escola entre duas edições não indica tendência nem causa."), "",
           "| Escola (INEP) | Bairro | Ideb 2023 | Ideb 2025 | Variação |", "|---|---|---|---|---|"]
    for c in ks:
        s_ = serie(c, et)
        out.append(f"| {NOME[c]} ({c}) | {nb(c)} | {n1(f(s_[2023]['ideb']))} | {n1(f(s_[2025]['ideb']))} | {('+' if D[et][c] >= 0 else '−') + n1(abs(D[et][c]))} |")
    subiu = sum(1 for v in D[et].values() if v > 0.04); caiu = sum(1 for v in D[et].values() if v < -0.04)
    out += ["", f"Resumo: {subiu} {'escola subiu' if subiu==1 else 'escolas subiram'}, {caiu} {'caiu' if caiu==1 else 'caíram'} e {len(ks) - subiu - caiu} {'ficou estável' if len(ks)-subiu-caiu==1 else 'ficaram estáveis'} (±0,0).", ""]
    return out


def classe_traj(vals):
    """vals: lista (edicao, ideb) em ordem. Regras fixas e simples."""
    v = [x for _, x in vals]
    liq = v[-1] - v[0]
    passos = [b - a for a, b in zip(v, v[1:])]
    if ((max(v) - min(v) >= 2.0) and (max(v) - min(v) - abs(liq) >= 1.0)) or (min(passos) <= -0.8 and max(passos) >= 0.8):
        return "oscilante"
    if liq >= 1.0 and min(passos) > -0.5:
        return "alta consistente"
    if liq >= 1.0:
        return "alta com recuo"
    if liq <= -0.5:
        return "queda"
    return "estável"


def tabela_trajetoria(et, rot):
    linhas = []
    for c in NOME:
        s_ = {e: f(r["ideb"]) for e, r in serie(c, et).items() if f(r["ideb"]) is not None}
        if len(s_) >= 4 and 2025 in s_:
            vals = sorted(s_.items())
            linhas.append((c, vals, classe_traj(vals)))
    if not linhas:
        return []
    ordem = {"alta consistente": 0, "alta com recuo": 1, "estável": 2, "oscilante": 3, "queda": 4}
    linhas.sort(key=lambda x: (ordem[x[2]], -(x[1][-1][1] - x[1][0][1])))
    cont = defaultdict(int)
    for _, _, k in linhas:
        cont[k] += 1
    out = [f"### Trajetória do Ideb 2015 a 2025, {rot}, escolas municipais de Maceió ({len(linhas)} escolas com 4 ou mais edições)", "",
           cab_r(f"Escolas com ao menos 4 resultados de Ideb nos {rot}, incluindo 2025. Classificação por regra fixa: alta consistente = subiu 1,0 ou mais entre a primeira e a última edição sem queda de 0,5 ou mais entre duas edições seguidas; alta com recuo = subiu 1,0 ou mais mas teve queda de 0,5 ou mais em algum intervalo; queda = caiu 0,5 ou mais; oscilante = amplitude de 2,0 ou mais, ou salto de 0,8 ou mais para cima e para baixo; estável = o restante. A edição de 2021 foi afetada pela pandemia: queda em 2021 seguida de recuperação conta como oscilação. A trajetória descreve o número, não a causa."), "",
           "Resumo: " + "; ".join(f"{k} {cont[k]}" for k in ordem if cont[k]) + ".", "",
           "| Escola (INEP) | Bairro | " + " | ".join(str(e) for e in ED) + " | Primeira→última | Classe |", "|---|---|" + "---|" * len(ED) + "---|---|"]
    for c, vals, k in linhas:
        d = dict(vals)
        dif = vals[-1][1] - vals[0][1]
        out.append(f"| {NOME[c]} ({c}) | {nb(c)} | " + " | ".join(n1(d.get(e)) for e in ED) + f" | {'+' if dif >= 0 else '−'}{n1(abs(dif))} ({vals[0][0]}→{vals[-1][0]}) | {k} |")
    out.append("")
    return out


def por_bairro(et, rot):
    if sum(1 for c in NOME if c not in BAIRRO) >= 0.8 * len(NOME):
        return []
    g = defaultdict(list)
    for c in I25[et]:
        g[nb(c)].append(c)
    linhas = []
    for b, cs in g.items():
        v = [I25[et][c] for c in cs]
        linhas.append((statistics.median(v), b, cs))
    linhas.sort(key=lambda x: (-x[0], x[1]))
    out = [f"### Ideb 2025 por bairro, {rot}, escolas municipais de Maceió", "",
           cab_r(f"Mediana do Ideb das escolas municipais de cada bairro nos {rot}. Bairros com uma ou duas escolas têm mediana frágil: ler como situação da escola, não do bairro. Não é a divisão administrativa oficial da cidade (o Censo informa o bairro da escola, não a região administrativa)."), "",
           "| Bairro | Escolas com Ideb | Mediana | Menor | Maior | Escolas (Ideb) |", "|---|---|---|---|---|---|"]
    for m, b, cs in linhas:
        v = [I25[et][c] for c in cs]
        det = "; ".join(f"{NOME[c]} {n1(I25[et][c])}" for c in sorted(cs, key=lambda c: -I25[et][c]))
        out.append(f"| {b} | {len(cs)} | {n1(m)} | {n1(min(v))} | {n1(max(v))} | {det} |")
    out.append("")
    return out


def bloco_zona():
    out = ["### Zona urbana e rural, rede municipal de Maceió", "", cab_r("Comparação do Ideb 2025 por localização da escola."), ""]
    for et, rot in ETR.items():
        for z in ("URBANA", "RURAL"):
            cs = [c for c in I25[et] if ESC[c]["localizacao"].upper() == z]
            if cs:
                v = [I25[et][c] for c in cs]
                out.append(f"- {rot.capitalize()}, zona {z.lower()}: {len(cs)} {'escola' if len(cs)==1 else 'escolas'}, mediana {n1(statistics.median(v))}, de {n1(min(v))} a {n1(max(v))}.")
    out.append("")
    out.append("Só uma escola da rede com Ideb é rural (anos iniciais); a comparação urbana × rural não tem base para conclusão.")
    out.append("")
    return out


def bloco_metas():
    out = ["### Metas do Ideb 2025: quem atingiu e quem não atingiu, escolas municipais de Maceió", "", cab_r("Meta para cada escola em 2025 calculada pelo EduTrilha (o Inep publicou metas só até 2021)."), ""]
    for et, rot in ETR.items():
        ok = [c for c in I25[et] if comp[c][("ideb", et)]["atingiu_meta"] == "t"]
        no = [c for c in I25[et] if comp[c][("ideb", et)]["atingiu_meta"] == "f"]
        out.append(f"**{rot.capitalize()}:** {len(ok)} atingiram e {len(no)} não atingiram a meta ({len(I25[et])} com Ideb" + (f"; {len(I25[et]) - len(ok) - len(no)} sem meta calculada" if len(I25[et]) - len(ok) - len(no) else "") + ").")
        out.append("- Atingiram: " + ("; ".join(f"{NOME[c]} ({nb(c)}) Ideb {n1(I25[et][c])}, meta {n1(f(comp[c][('ideb', et)]['meta']))}" for c in sorted(ok, key=lambda c: -I25[et][c])) or "nenhuma") + ".")
        out.append("- Mais distantes da meta: " + "; ".join(f"{NOME[c]} ({nb(c)}) Ideb {n1(I25[et][c])}, meta {n1(f(comp[c][('ideb', et)]['meta']))}" for c in sorted(no, key=lambda c: I25[et][c] - f(comp[c][('ideb', et)]['meta']) )[:15]) + ".")
        out.append("")
    return out


def bloco_estrutura():
    out = ["### Estrutura, turmas e acessibilidade, escolas municipais de Maceió (Censo 2025)", "", cab_r("Listas completas de estrutura. Dados declarados ao Censo."), ""]
    out.append("**Maiores turmas (alunos por turma, 20 maiores):** " + "; ".join(f"{NOME[c]} ({nb(c)}) {n1(APT[c])}" for c in sorted(APT, key=lambda c: -APT[c])[:20]) + ".")
    out.append("")
    out.append("**Menor nota de infraestrutura (20 menores; nota calculada pelo Observatório, escala e composição não documentadas aqui, usar só para comparar escolas entre si):** " + "; ".join(f"{NOME[c]} ({nb(c)}) {n1(INF[c])}" for c in sorted(INF, key=lambda c: INF[c])[:20]) + ".")
    out.append("")
    sa = sorted([c for c in NOME if ESPEC[c] > 0 and ESC[c]["tem_rampa"] != "t" and ESC[c]["tem_banheiro_acessivel"] != "t"], key=lambda c: -ESPEC[c])
    out.append(f"**Escolas com alunos de educação especial que declaram não ter rampa nem banheiro acessível ({len(sa)} escolas, {sum(ESPEC[c] for c in sa)} matrículas de educação especial):** " + "; ".join(f"{NOME[c]} ({nb(c)}) {ESPEC[c]}" for c in sa) + ".")
    out.append("")
    def integ(c):
        e = ESC[c]
        t = sum(int(float(e[k] or 0)) for k in ("matriculas_integral_creche", "matriculas_integral_pre_escola", "matriculas_integral_anos_iniciais", "matriculas_integral_anos_finais"))
        return t
    ti = sorted(NOME, key=lambda c: -integ(c))
    com = [c for c in ti if integ(c) > 0]
    out.append(f"**Matrículas em tempo integral:** {len(com)} de {len(NOME)} unidades declaram alguma; total {sum(integ(c) for c in NOME)} matrículas em tempo integral na rede. Maiores: " + "; ".join(f"{NOME[c]} ({nb(c)}) {integ(c)} de {MATR[c]}" for c in ti[:15]) + ".")
    out.append("")
    ks = sorted(TURM_I, key=lambda c: -TURM_I[c])
    out.append(f"**Unidades de educação infantil ({len(ks)}), alunos por turma (do maior ao menor):** " + "; ".join(f"{NOME[c]} ({nb(c)}) {n1(TURM_I[c])}" for c in ks) + ".")
    out.append("")
    return out


R = [f"# Maceió (AL): rankings, altas, quedas e bairros da rede municipal", "",
     cab_r("Este arquivo responde perguntas de comparação dentro da rede municipal: melhores e piores escolas, quem mais subiu e mais caiu, bairros, metas atingidas, turmas, acessibilidade e tempo integral. Cada seção repete o contexto para poder ser lida isoladamente."), "",
     "## Como ler", "- Ideb 2025 e Censo 2025 (Inep). Comparação **dentro da rede municipal de Maceió**; a comparação com escolas de outras cidades está no bloco de cada escola.", "- Variação entre duas edições não é tendência, e os dados não dizem a causa.", "- Bairro é o informado pela escola ao Censo. A divisão em regiões administrativas da cidade não está nas bases; se a gestão precisar, é preciso uma tabela bairro→região da prefeitura.", ""]
for et, rot in ETR.items():
    R += [f"## Anos {rot.split()[1]}: ranking, altas e quedas", ""] + tabela_ranking(et, rot) + tabela_var(et, rot) + tabela_trajetoria(et, rot)
R += ["## Bairros e zona", ""]
for et, rot in ETR.items():
    R += por_bairro(et, rot)
R += bloco_zona() + ["## Metas do Ideb", ""] + bloco_metas() + ["## Estrutura, acessibilidade e tempo integral", ""] + bloco_estrutura()
if len(sys.argv) > 2:
    open(sys.argv[2], "w", encoding="utf-8").write("\n".join(R))
    print("rankings →", sys.argv[2], len(" ".join(R).split()), "palavras")

blocos = [bloco(e) for e in escolas]
saida = sys.argv[1]
with open(saida, "w", encoding="utf-8") as fh:
    fh.write(cab + "\n".join(blocos))
print(len(blocos), "blocos →", saida)
