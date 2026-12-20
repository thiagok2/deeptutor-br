#!/usr/bin/env python3
"""Gera os .md das escolas da rede estadual de Alagoas (só leitura no banco local edutrilha).

Uso: python3 escolas_estado.py SAIDA_MACEIO.md SAIDA_INTERIOR.md
Lê: observatorio.instituicoes, municipios, censo_da_instituicao, ideb_da_instituicao, comparacao_posicao.
As funções leitura/posicao são as mesmas do gerador de Maceió.
"""
import csv, io, subprocess, sys, math, statistics, unicodedata
from collections import defaultdict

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


def I(x):
    return int(float(x or 0))


SMALL = {"de", "da", "do", "das", "dos", "e", "a", "o"}
KEEP = {"EEEP", "EEEM", "EEEF", "CEPI", "EJA", "II", "III", "IV", "AL", "UFAL", "CAIC", "IFAL", "PM", "CE", "EE", "CETI", "NEI"}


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
ETR = {"ANOS_INICIAIS": "anos iniciais", "ANOS_FINAIS": "anos finais", "ENSINO_MEDIO": "ensino médio"}
NO = {"anos iniciais": "nos", "anos finais": "nos", "ensino médio": "no"}
DO = {"anos iniciais": "dos", "anos finais": "dos", "ensino médio": "do"}

escolas = q("""
select i.codigo_inep, i.nome, i.localizacao, m.nome as municipio, m.codigo_ibge, c.*
from observatorio.instituicoes i
join observatorio.municipios m on m.id=i.municipio_id
join observatorio.censo_da_instituicao c on c.codigo_inep=i.codigo_inep and c.edicao=2025
where m.uf='AL' and i.rede ilike 'estadual'
order by m.nome, i.nome""")
NOME = {e["codigo_inep"]: titulo(e["nome"]) for e in escolas}
ESC = {e["codigo_inep"]: e for e in escolas}
cods = ",".join(f"'{c}'" for c in NOME)
salas23 = {r["codigo_inep"]: r["salas_utilizadas"] for r in q(f"select codigo_inep, salas_utilizadas from observatorio.censo_da_instituicao where edicao=2023 and codigo_inep in ({cods})")}
ideb = defaultdict(lambda: defaultdict(dict))
for r in q(f"select codigo_inep, etapa, edicao, ideb, rendimento, proficiencia_mt, proficiencia_lp, motivo_sem_divulgacao from observatorio.ideb_da_instituicao where codigo_inep in ({cods}) and edicao>=2015"):
    ideb[r["codigo_inep"]][r["etapa"]][int(r["edicao"])] = r
comp = defaultdict(dict)
for r in q(f"select codigo, etapa, indicador, valor, inse_nivel, posicao_uf, posicao_br, posicao_br_inse, meta, atingiu_meta from observatorio.comparacao_posicao where nivel='ESCOLA' and edicao=2025 and codigo in ({cods})"):
    comp[r["codigo"]][(r["indicador"], r["etapa"])] = r
BAIRRO = {}
for r in q("select co_entidade, no_bairro from staging.tb_unidade_ensino_censo_inep where nu_ano_censo=2025 and no_bairro is not null"):
    if r["co_entidade"].zfill(8) in NOME:
        BAIRRO[r["co_entidade"].zfill(8)] = titulo("".join(ch for ch in unicodedata.normalize("NFD", r["no_bairro"]) if unicodedata.category(ch) != "Mn"))


def get(cod, ind, etapa=None):
    d = comp[cod]
    if etapa:
        return d.get((ind, etapa))
    for (i, e), r in d.items():
        if i == ind and e not in ETR:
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
        fr.append(f"{rot}: só há um resultado de Ideb; sem tendência.")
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
    return get(cod, ind)


# ---------- posições dentro da rede estadual ----------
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
    return 1 + sum(1 for v in d.values() if v > d[cod])


def dec(n):
    return max(1, math.ceil(0.1 * n))


p90 = lambda v: sorted(v)[int(0.9 * (len(v) - 1))]
p10 = lambda v: sorted(v)[int(0.1 * (len(v) - 1))]
MATR = {c: I(ESC[c]["matriculas_total"]) for c in NOME}
APT = {c: MATR[c] / float(ESC[c]["turmas_total"]) for c in NOME if f(ESC[c]["turmas_total"]) and MATR[c] > 0}
T90 = p90(list(APT.values()))
INF = {}
for c in NOME:
    r = get(c, "infraestrutura")
    if r and f(r["valor"]) is not None:
        INF[c] = f(r["valor"])
I10, I90 = p10(list(INF.values())), p90(list(INF.values()))
ESPEC = {c: I(ESC[c]["matriculas_educacao_especial"]) for c in NOME}
E90 = p90([v for v in ESPEC.values() if v > 0])
M95 = sorted(MATR.values(), reverse=True)[9]


def integral_em(c):
    e = ESC[c]
    m = I(e["matriculas_ensino_medio"])
    return (I(e["matriculas_integral_ensino_medio"]) / m) if m else None


IEM = {c: integral_em(c) for c in NOME if integral_em(c) is not None}


def destaques(cod):
    e = ESC[cod]
    out = []
    for et, rot in ETR.items():
        if cod not in I25[et]:
            continue
        n = len(I25[et])
        rk = rank_desc(I25[et], cod)
        v = I25[et][cod]
        med = n1(statistics.median(I25[et].values()))
        if rk <= dec(n):
            out.append((0, f"(+) Ideb {DO[rot]} {rot} de {n1(v)}: {rk}º entre as {n} escolas estaduais com Ideb nessa etapa em 2025 (mediana da rede estadual {med})."))
        elif rk > n - dec(n):
            out.append((1, f"(−) Ideb {DO[rot]} {rot} de {n1(v)}: {rk}º entre as {n} escolas estaduais com Ideb nessa etapa em 2025, entre os 10% mais baixos (mediana da rede estadual {med})."))
        if cod in D[et]:
            m = len(D[et])
            dv = D[et][cod]
            rk2 = rank_desc(D[et], cod)
            if rk2 <= dec(m) and dv >= 0.5:
                out.append((0, f"(+) Uma das maiores altas da rede estadual {NO[rot]} {rot} entre 2023 e 2025: Ideb +{n1(dv)} ({rk2}º de {m} escolas)."))
            elif rk2 > m - dec(m) and dv <= -0.5:
                out.append((1, f"(−) Uma das maiores quedas da rede estadual {NO[rot]} {rot} entre 2023 e 2025: Ideb −{n1(abs(dv))} ({m - rk2 + 1}ª maior queda entre {m} escolas)."))
        r = comp[cod].get(("ideb", et))
        if r:
            vs = [x for x in (r["posicao_uf"], r["posicao_br"], r["posicao_br_inse"]) if x]
            if vs and all(x == "ABAIXO" for x in vs):
                out.append((1, f"(−) {NO[rot].capitalize()} {rot}, o Ideb está abaixo dos pares em todos os grupos de comparação (Alagoas, Brasil" + (", Brasil de mesmo INSE" if r["posicao_br_inse"] else "") + ")."))
            elif vs and "ABAIXO" not in vs and sum(x == "ACIMA" for x in vs) >= 2:
                out.append((0, f"(+) {NO[rot].capitalize()} {rot}, o Ideb está acima dos pares em pelo menos dois grupos e em nenhum abaixo."))
            meta = f(r["meta"])
            if meta is not None and f(r["valor"]) is not None:
                gap = f(r["valor"]) - meta
                if gap <= -0.8:
                    out.append((1, f"(−) {NO[rot].capitalize()} {rot}, o Ideb está {n1(-gap)} pontos abaixo da meta do Inep ({n2(meta)})."))
                elif gap >= 0.8:
                    out.append((0, f"(+) {NO[rot].capitalize()} {rot}, o Ideb está {n1(gap)} pontos acima da meta do Inep ({n2(meta)})."))
        s_ = serie(cod, et)
        if 2025 in s_ and f(s_[2025]["rendimento"]) is not None and f(s_[2025]["rendimento"]) < 0.90 and f(s_[2025]["ideb"]) is not None:
            out.append((1, f"(−) Aprovação de {pct(f(s_[2025]['rendimento']))} {NO[rot]} {rot}: abaixo de 90%."))
    if cod in APT and APT[cod] >= T90:
        out.append((1, f"(−) Turmas grandes: {n1(APT[cod])} alunos por turma (matrículas ÷ turmas do Censo), entre os 10% mais altos da rede estadual (mediana {n1(statistics.median(APT.values()))})."))
    if cod in INF:
        if INF[cod] <= I10:
            out.append((1, f"(−) Nota de infraestrutura {n1(INF[cod])}, entre as 10% mais baixas da rede estadual (mediana {n1(statistics.median(INF.values()))})."))
        elif INF[cod] >= I90:
            out.append((0, f"(+) Nota de infraestrutura {n1(INF[cod])}, entre as 10% mais altas da rede estadual (mediana {n1(statistics.median(INF.values()))})."))
    acess = (e["tem_rampa"] == "t") + (e["tem_banheiro_acessivel"] == "t")
    esp = ESPEC[cod]
    if esp >= 5 and acess == 0:
        out.append((1, f"(−) Atende {esp} alunos de educação especial e declara não ter rampa nem banheiro acessível."))
    elif esp >= E90 and acess == 2 and e["tem_atendimento_especializado"] == "t":
        out.append((0, f"(+) Atende {esp} alunos de educação especial (entre os 10% maiores números da rede) com rampa, banheiro acessível e atendimento educacional especializado."))
    me = I(e["matriculas_ensino_medio"])
    if cod in IEM and me >= 50:
        if IEM[cod] >= 0.95:
            out.append((0, f"(+) Ensino médio quase todo em tempo integral: {IEM[cod]*100:.0f}% das {ints(me)} matrículas."))
        elif IEM[cod] == 0 and len(IEM) and sum(1 for v in IEM.values() if v > 0) > 0 and me >= 300:
            out.append((2, f"(•) Ensino médio de {ints(me)} matrículas sem nenhuma em tempo integral."))
    pro = I(e["matriculas_profissional"])
    if pro and MATR[cod] and pro / MATR[cod] >= 0.5:
        out.append((2, f"(•) Escola com perfil de educação profissional: {ints(pro)} matrículas profissionais ({pro/MATR[cod]*100:.0f}% do total)."))
    if MATR[cod] >= M95:
        out.append((2, f"(•) Uma das dez maiores escolas da rede estadual: {ints(MATR[cod])} matrículas."))
    return out


def posicao_rede(cod):
    base = "Sem destaque extremo em 2025 (nem entre os 10% mais altos nem entre os 10% mais baixos da rede estadual). Posição na rede:"
    partes = []
    for et, rot in ETR.items():
        if cod in I25[et]:
            n = len(I25[et]); r = rank_desc(I25[et], cod)
            txt = f"Ideb {DO[rot]} {rot} {n1(I25[et][cod])}, {r}º entre {n} escolas da rede estadual (mediana {n1(statistics.median(I25[et].values()))})"
            if cod in D[et]:
                md = statistics.median(D[et].values())
                txt += f"; variação 2023→2025 {'+' if D[et][cod] >= 0 else '−'}{n1(abs(D[et][cod]))} (mediana da rede {'+' if md >= 0 else '−'}{n1(abs(md))})"
            partes.append(txt)
    if cod in APT:
        partes.append(f"alunos por turma {n1(APT[cod])} (mediana da rede {n1(statistics.median(APT.values()))})")
    if MATR[cod] > 0:
        partes.append(f"{ints(MATR[cod])} matrículas, {1 + sum(1 for v in MATR.values() if v > MATR[cod])}º maior entre {len(MATR)} escolas estaduais (mediana {ints(statistics.median(MATR.values()))})")
    if not any(cod in I25[et] for et in ETR):
        partes.append("sem Ideb divulgado em 2025")
    return base + " " + "; ".join(partes) + "."


LEG = {"ND": "participantes insuficientes no Saeb", "ND*": "solicitação de não divulgação", "ND**": "situação adversa na aplicação", "ND***": "20% ou mais do material extraviado"}


def bloco(e):
    cod = e["codigo_inep"]
    nome = NOME[cod]
    mun = titulo(e["municipio"])
    mat = {k: I(e[k]) for k in ("matriculas_total", "matriculas_anos_iniciais", "matriculas_anos_finais", "matriculas_ensino_medio", "matriculas_eja", "matriculas_educacao_especial", "matriculas_profissional")}
    etapas = [(r, mat[k]) for k, r in (("matriculas_anos_iniciais", "anos iniciais"), ("matriculas_anos_finais", "anos finais"), ("matriculas_ensino_medio", "ensino médio"), ("matriculas_eja", "EJA")) if mat[k] > 0]
    outros = [(r, I(e[k])) for k, r in (("matriculas_creche", "creche"), ("matriculas_pre_escola", "pré-escola")) if I(e[k]) > 0]
    etapas += outros
    loc = "urbana" if e["localizacao"].upper().startswith("URB") else "rural"
    L = [f"## {nome} — {mun}/AL, rede estadual (INEP {cod})" + (" — " + ", ".join(r for r, _ in etapas) if etapas else ""), ""]
    ident = f"**Identificação.** Escola estadual {loc} de {mun}" + (f", {'localidade' if BAIRRO[cod].lower().startswith(('zona ', 'distrito', 'povoado', 'sitio', 'assentamento')) else 'bairro'} {BAIRRO[cod]}" if BAIRRO.get(cod) else "") + " (rede estadual de Alagoas, Seduc). "
    if etapas:
        ident += "Matrículas: " + "; ".join(f"{r} {ints(n)}" for r, n in etapas) + f" (total {ints(mat['matriculas_total'])}). " + f"{ints(e['turmas_total'])} turmas, {ints(e['docentes_total'])} docentes, {ints(e['salas_utilizadas'])} salas utilizadas. Censo 2025."
    else:
        ident += f"**Sem matrículas de escolarização registradas no Censo 2025** (provável unidade de apoio, de atendimento especializado ou sem preenchimento); {ints(e['salas_utilizadas'])} salas utilizadas. Não tratar como escola em funcionamento regular sem confirmar com a Seduc."
    if mat["matriculas_profissional"]:
        ident += f" Matrículas de educação profissional: {ints(mat['matriculas_profissional'])}."
    integ = sum(I(e[k]) for k in ("matriculas_integral_anos_iniciais", "matriculas_integral_anos_finais", "matriculas_integral_ensino_medio"))
    if integ and mat["matriculas_total"] and integ / mat["matriculas_total"] >= 0.05:
        ident += f" Matrículas em tempo integral: {ints(integ)} ({integ/mat['matriculas_total']*100:.0f}% do total)."
    L += [ident, ""]
    dst = destaques(cod)
    if dst:
        L += ["**Destaques (relativos à rede estadual de Alagoas e aos pares).**"] + ["- " + t for _, t in sorted(dst, key=lambda x: x[0])] + [""]
    else:
        L += ["**Destaques.** " + posicao_rede(cod), ""]

    alertas = []
    s23, s25, tur = f(salas23.get(cod)), f(e["salas_utilizadas"]), f(e["turmas_total"]) or 0
    if s25 and ((s23 and s23 > 0 and s25 / s23 >= 3 and s25 >= 20) or (tur and s25 >= 30 and s25 >= 3 * tur)):
        alertas.append(f"O Censo 2025 registra {ints(s25)} salas utilizadas ({ints(s23)} em 2023, {ints(tur)} turmas), valor que parece erro de preenchimento; não usar.")

    et_rot = [(k, v) for k, v in ETR.items()]
    tem_ideb = any(serie(cod, et) for et, _ in et_rot)
    if tem_ideb:
        direcoes = {}
        for et, rot in et_rot:
            q_ = quadro(cod, et)
            if q_:
                L += [f"**Resultado — {rot}.**", "", q_, ""]
        L.append("**Posição em 2025.**")
        for et, rot in et_rot:
            if not quadro(cod, et):
                continue
            p = posicao(cod, et, rot.capitalize())
            if p[0] is None:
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
        ds = [d for d in direcoes.values() if d in (1, -1)]
        if len(ds) >= 2 and 1 in ds and -1 in ds:
            lit.append("As etapas andam em sentidos opostos na mesma escola.")
        if lit:
            L += ["**Leitura.** " + " ".join(lit), ""]
        faltas = []
        for et, rot in et_rot:
            for ed, r in serie(cod, et).items():
                if f(r["ideb"]) is None and r["motivo_sem_divulgacao"] and any(f(x["ideb"]) is not None for x in serie(cod, et).values()):
                    faltas.append(f"{rot} {ed} ({r['motivo_sem_divulgacao']})")
        res = []
        if faltas:
            cf = sorted({x[x.rfind("(") + 1:-1] for x in faltas})
            res.append("Edições sem resultado divulgado: " + ", ".join(faltas) + ". " + "; ".join(f"{c} = {LEG.get(c, c)}" for c in cf) + ".")
        _mk = {"ANOS_INICIAIS": "matriculas_anos_iniciais", "ANOS_FINAIS": "matriculas_anos_finais", "ENSINO_MEDIO": "matriculas_ensino_medio"}
        hist = [rot for et, rot in et_rot if quadro(cod, et) and mat[_mk[et]] == 0]
        if hist:
            res.append("A escola não registra matrículas de " + " nem de ".join(hist) + " no Censo 2025; os resultados dessa etapa são históricos.")
        res.append("Os dados não dizem o que mudou na escola.")
        L += ["**Ressalvas.** " + " ".join(alertas + res), ""]
    else:
        L += ["**Resultado.** Esta escola não tem Ideb nem Saeb divulgados. **Os dados não permitem afirmar nada sobre a aprendizagem dos estudantes.**" + (" " + " ".join(alertas) if alertas else ""), ""]

    est = []
    for ind, nm in (("alunos_por_turma", "alunos por turma"), ("alunos_por_professor", "alunos por professor"), ("tecnicos_total", "técnicos de apoio (por escola)"), ("infraestrutura", "nota de infraestrutura")):
        r = rv(cod, ind)
        if r:
            est.append(f"{nm} {n1(f(r['valor']))} (Brasil {V.get(r['posicao_br'], '—')}, Alagoas {V.get(r['posicao_uf'], '—')})")
    if est:
        est_txt = "Comparação com pares (mesma rede, etapas e porte; \"abaixo\" é pior: turmas maiores, menos técnicos ou menor nota): " + "; ".join(est) + "."
    elif tur:
        est_txt = f"Sem grupo de comparação (cálculo próprio sobre o Censo): alunos por turma {n1(mat['matriculas_total'] / tur)}."
    else:
        est_txt = ""
    sim = lambda k: e[k] == "t"
    itens = [("biblioteca", "tem_biblioteca"), ("quadra de esportes", "tem_quadra_esportes"), ("laboratório de informática", "tem_laboratorio_informatica"), ("laboratório de ciências", "tem_laboratorio_ciencias"), ("rampa", "tem_rampa"), ("banheiro acessível", "tem_banheiro_acessivel"), ("esgoto da rede pública", "tem_esgoto_rede_publica"), ("internet", "tem_internet")]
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


def cabecalho(titulo_, escopo, n):
    return f"""# Rede estadual de Alagoas (Seduc): escolas {escopo}, uma a uma

Uso: conversar com a gestão da Secretaria de Estado da Educação de Alagoas (Seduc) sobre cada escola estadual {escopo} ({n} escolas com Censo Escolar 2025). Contexto: Alagoas, rede estadual, escola por escola.

## Como ler
- **Fontes:** Censo Escolar 2025 e 2023 (Inep), Ideb e Saeb por escola (Inep), comparação com pares calculada pelo Observatório.
- **Rede de referência:** "entre as escolas estaduais" significa as 334 escolas da rede estadual de Alagoas com Censo 2025. Os rankings completos estão no arquivo de rankings da rede estadual.
- **Pares:** escolas da mesma rede, etapa e porte, no Brasil e em Alagoas; "mesmo INSE" restringe ao mesmo nível socioeconômico. "Acima", "na faixa" e "abaixo" referem-se aos quartis do grupo. Em razões de estrutura (alunos por turma ou por professor, técnicos), **"abaixo" é pior**.
- **Ideb do ensino médio** tem escolas com poucas edições e série instável; **causas não aparecem nos dados**.
- **Escolas militares, de tempo integral e profissionais** têm perfis de matrícula e de público diferentes; comparar com cautela.
- **Dados declaratórios:** estrutura, matrículas e pessoal vêm do Censo Escolar, preenchido pela própria escola.
- O texto foi gerado a partir das tabelas do Observatório; frases de leitura seguem regras fixas.

"""


if __name__ == "__main__":
    mac = [e for e in escolas if e["municipio"].lower().replace("ó", "o") == "maceio"]
    resto = [e for e in escolas if e not in mac]
    for path, grupo, escopo in ((sys.argv[1], mac, "de Maceió"), (sys.argv[2], resto, "do interior (fora de Maceió)")):
        with open(path, "w") as fh:
            fh.write(cabecalho("", escopo, len(grupo)))
            for e in grupo:
                fh.write(bloco(e) + "\n")
        print(path, len(grupo), "escolas")
