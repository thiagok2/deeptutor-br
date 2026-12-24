"""Bloco de cada escola na ficha do município (spec 20261224-1100, D3 e D4).

Funções puras sobre dicionários; `carregar` é a única que lê o banco. A regra do "a conferir" do Censo mora no backend
(`app.observatorio.escola_extra`), a mesma da página da escola no Observatório.
"""
from __future__ import annotations

from app.observatorio.escola_extra import MINIMO_DE_ALUNOS as MINIMO_ALUNOS
from app.observatorio.escola_extra import MATRICULAS, OFERTA
from app.observatorio.escola_extra import a_conferir as conferir_censo
from app.observatorio.db import cursor

EDICOES = (2019, 2021, 2023, 2025)
ETAPAS_IDEB = (("ANOS_INICIAIS", "AI", "anos iniciais", 5), ("ANOS_FINAIS", "AF", "anos finais", 9))
# Corte do "adequado" (Todos pela Educação, 2006), o mesmo do Observatório (saeb_rede.PONTOS).
CORTE = {(5, "LP"): 200, (5, "MT"): 225, (9, "LP"): 275, (9, "MT"): 300}
ESTAVEL, QUEDA_GRANDE = 0.3, -0.7
# Legenda do Inep no rodapé das planilhas do Ideb 2025.
LEGENDA_ND = {
    "ND": "não divulgado pelo Inep por participantes insuficientes no Saeb",
    "ND*": "não divulgado a pedido (Portarias Inep 410/2011 e 304/2013)",
    "ND**": "não divulgado por situação adversa na aplicação do Saeb",
    "ND***": "não divulgado porque 20% ou mais do material do Saeb se extraviou",
}
DESTOA = 10  # pontos: série com aprovação tão abaixo da etapa aparece no fluxo
NOME_SERIE = {"ANOS_INICIAIS": lambda s: f"{s}º ano", "ANOS_FINAIS": lambda s: f"{s + 5}º ano"}


def br(v: float, casas: int = 1) -> str:
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v: float, casas: int = 0) -> str:
    return f"{br(v, casas)}%"


def plural(n: float, um: str, varios: str) -> str:
    return f"{br(n, 0)} {um if round(n) == 1 else varios}"


def juntar(itens: list[str]) -> str:
    return itens[0] if len(itens) == 1 else ", ".join(itens[:-1]) + " e " + itens[-1]


# ---------------------------------------------------------------- Ideb e trajetória

def motivo(edicao: int, linha: dict | None) -> str:
    """Por que a edição não tem nota (D3): sem linha, a escola não tinha a etapa; ND pela legenda; senão, sem nota divulgada."""
    if linha is None:
        return "a escola não tinha a etapa"
    if linha.get("motivo"):
        return LEGENDA_ND.get(linha["motivo"], f"não divulgado ({linha['motivo']})")
    return "sem nota divulgada"


def composicao(l: dict) -> str:
    """Ideb = aprendizagem (nota padronizada) × aprovação (rendimento), com as médias do Saeb."""
    partes = []
    if l.get("nota") is not None and l.get("rendimento") is not None:
        partes.append(f"aprendizagem {br(l['nota'], 2)} × aprovação {pct(100 * l['rendimento'])}")
    medias = [f"{n} {br(l[k], 1)}" for k, n in (("portugues", "português"), ("matematica", "matemática")) if l.get(k) is not None]
    if medias:
        partes.append("; ".join(medias))
    return f" ({'; '.join(partes)})" if partes else ""


def edicoes_txt(linhas: dict[int, dict]) -> str:
    """As quatro edições, sempre (P1): nota com composição, ou o motivo de não ter."""
    out = []
    for ed in EDICOES:
        l = linhas.get(ed)
        out.append(f"{ed}: {br(l['ideb'], 1)}{composicao(l)}" if l and l.get("ideb") is not None else f"{ed}: {motivo(ed, l)}")
    return " · ".join(out)


def partes(a: dict, b: dict) -> tuple[float, float] | None:
    """A mudança do Ideb em duas partes que somam a mudança toda, em pontos do Ideb: a da aprendizagem e a da aprovação.
    A mesma conta do cartão "O que puxou o Ideb" do Observatório (regraDasVisoes.partes)."""
    if None in (a.get("nota"), b.get("nota"), a.get("rendimento"), b.get("rendimento")):
        return None
    return ((b["nota"] - a["nota"]) * (a["rendimento"] + b["rendimento"]) / 2,
            (b["rendimento"] - a["rendimento"]) * (a["nota"] + b["nota"]) / 2)


def _trecho(a: dict, b: dict) -> tuple[float, str | None]:
    delta = round(b["ideb"] - a["ideb"], 1)
    p = partes(a, b)
    if abs(delta) < ESTAVEL or p is None:
        return delta, None
    return delta, "aprendizagem" if abs(p[0]) >= abs(p[1]) else "aprovação"


def _frase_trecho(delta: float, puxado: str | None, quando: str) -> str:
    if abs(delta) < ESTAVEL:
        return f"estável {quando}"
    pelo = f", pela {puxado}" if puxado else ""
    if delta <= QUEDA_GRANDE:
        return f"caiu {br(abs(delta), 1)} {quando}{pelo}: queda grande"
    return f"{'subiu' if delta > 0 else 'caiu'} {br(abs(delta), 1)} {quando}{pelo}"


def trajetoria(linhas: dict[int, dict]) -> str | None:
    """Regra fixa (R1.2): a primeira edição com nota desde 2019 contra a última, e as duas últimas com nota."""
    com = [linhas[e] | {"edicao": e} for e in EDICOES if linhas.get(e) and linhas[e].get("ideb") is not None]
    if len(com) < 2:
        return None
    partes = []
    if len(com) > 2:
        partes.append(_frase_trecho(*_trecho(com[0], com[-1]), f"desde {com[0]['edicao']}"))
    partes.append(_frase_trecho(*_trecho(com[-2], com[-1]), f"no último ciclo ({com[-2]['edicao']} a {com[-1]['edicao']})"))
    return "; ".join(partes) + "."


def faixa_saeb(media: float, corte: int) -> str:
    """Faixas do EduTrilha pela distância do corte (D4)."""
    falta = corte - media
    if falta <= 0:
        return "já no adequado"
    rotulo = "perto de chegar" if falta <= 5 else "no caminho" if falta <= 25 else "muito atrás"
    return f"faltam {br(falta, 1)}, {rotulo}"


def saeb_txt(serie: int, l: dict) -> str | None:
    partes = [f"{n} {br(l[k], 1)} (adequado a partir de {CORTE[(serie, c)]}: {faixa_saeb(l[k], CORTE[(serie, c)])})"
              for k, n, c in (("portugues", "português", "LP"), ("matematica", "matemática", "MT")) if l.get(k) is not None]
    return "; ".join(partes) if partes else None


# ---------------------------------------------------------------- perfil, fluxo, professores, escola

ITENS = [  # chave do Censo, nome; o bloco diz o que tem e o que falta
    ("tem_agua_potavel", "água potável"), ("tem_banheiro", "banheiro"), ("tem_cozinha", "cozinha"), ("tem_refeitorio", "refeitório"),
    ("tem_biblioteca_ou_leitura", "biblioteca ou sala de leitura"), ("tem_quadra_esportes", "quadra de esportes"),
    ("tem_laboratorio_informatica", "laboratório de informática"), ("tem_laboratorio_ciencias", "laboratório de ciências"),
    ("tem_internet_alunos", "internet para os alunos"), ("tem_banheiro_acessivel", "banheiro acessível"), ("tem_rampa", "rampa"),
    ("tem_sala_atendimento_especial", "sala de atendimento especializado"),
]
# Na escola só de educação infantil, laboratório, quadra e internet para alunos não dizem nada: ficam de fora.
SO_PARA_MAIORES = {"tem_quadra_esportes", "tem_laboratorio_informatica", "tem_laboratorio_ciencias", "tem_internet_alunos"}
ITENS_INFANTIS = [("tem_parque_infantil", "parque infantil"), ("tem_banheiro_infantil", "banheiro infantil"),
                  ("tem_sala_repouso", "sala de repouso"), ("tem_material_infantil", "material pedagógico para a educação infantil")]
EQUIPE = [("profissionais_psicologia", "psicólogo"), ("profissionais_bibliotecario", "bibliotecário"),
          ("profissionais_assistencia_social", "assistente social"), ("profissionais_fonoaudiologia", "fonoaudiólogo"),
          ("profissionais_coordenacao", "coordenador pedagógico")]
ETAPAS_CENSO = {"CRE": "creche", "PRE": "pré-escola", "AI": "anos iniciais", "AF": "anos finais", "EM": "ensino médio", "EJA": "EJA"}


def so_infantil(c: dict) -> bool:
    return c.get("matriculas_anos_iniciais") == 0 and c.get("matriculas_anos_finais") == 0 and bool(c.get("matriculas_creche") or c.get("matriculas_pre_escola"))


def duas(rot: str, vi, vf, fmt) -> str | None:
    """Um indicador nos anos iniciais e finais, só com o que existe."""
    partes = [f"{fmt(v)} nos {e}" for v, e in ((vi, "anos iniciais"), (vf, "anos finais")) if v is not None]
    return f"{rot} {' e '.join(partes)}" if partes else None


def perfil(c: dict, ctx: dict, anos: dict[int, dict], rede_especial: float | None) -> str | None:
    nomes = [ETAPAS_CENSO.get(e, e) for e in (c.get("etapas") or "").split("+") if e]
    if not nomes:  # o índice do Inep não traz etapa da escola só de educação infantil: vem das matrículas
        nomes = [n for k, n in (("matriculas_creche", "creche"), ("matriculas_pre_escola", "pré-escola")) if c.get(k)]
    etapas = juntar(nomes) if nomes else None
    partes = [etapas, (c.get("localizacao") or "").lower() or None]
    if c.get("alunos"):
        evol = [anos[a]["matriculas_total"] for a in sorted(anos) if anos[a].get("matriculas_total")]
        desde = min((a for a in anos if anos[a].get("matriculas_total")), default=None)
        partes.append(plural(c["alunos"], "aluno", "alunos") + (f" ({br(evol[0], 0)} em {desde})" if desde and desde < c["edicao"] and evol[0] != c["alunos"] else ""))
    if c.get("turmas"):
        por_etapa = duas("alunos por turma:", ctx.get("alunos_por_turma_anos_iniciais"), ctx.get("alunos_por_turma_anos_finais"), lambda v: br(v, 1))
        partes.append(plural(c["turmas"], "turma", "turmas") + (f" ({por_etapa})" if por_etapa else ""))
    if c.get("professores"):
        partes.append(plural(c["professores"], "professor", "professores"))
    integ = sum(c.get(k) or 0 for k in ("matriculas_integral_creche", "matriculas_integral_pre_escola", "matriculas_integral_anos_iniciais", "matriculas_integral_anos_finais"))
    if integ:
        partes.append(f"{br(integ, 0)} em tempo integral")
    horas = duas("horas de aula por dia:", ctx.get("horas_de_aula_anos_iniciais"), ctx.get("horas_de_aula_anos_finais"), lambda v: br(v, 1))
    if horas:
        partes.append(horas)
    esp = c.get("matriculas_educacao_especial")
    if esp and c.get("alunos"):
        partes.append(f"educação especial: {br(esp, 0)} alunos, {pct(100 * esp / c['alunos'])}" + (f" (rede municipal: {pct(rede_especial, 1)})" if rede_especial is not None else ""))
    if c.get("inse_nivel"):
        partes.append(f"nível socioeconômico dos alunos (Inse, Inep) {c['inse_nivel']} de 8")
    if c.get("complexidade_gestao"):
        partes.append(f"complexidade de gestão (Inep) {c['complexidade_gestao']} de 6")
    partes = [p for p in partes if p]
    return f"- **Perfil (Censo {c['edicao']}):** {'; '.join(partes)}." if partes else None


def fluxo(rend: dict[int, dict], aprov: dict[tuple, dict[int, float]], etapas: list[tuple[str, str]]) -> str | None:
    """Aprovação, reprovação e abandono do último ano; o abandono de dois anos antes; a série que destoa da etapa."""
    if not rend:
        return None
    ult = max(rend)
    partes = []
    for et, rot in etapas:
        r = rend[ult].get(et)
        if not r or r.get("aprovacao") is None:
            continue
        t = f"{rot}: aprovação {pct(r['aprovacao'], 1)}, reprovação {pct(r['reprovacao'] or 0, 1)}, abandono {pct(r['abandono'] or 0, 1)}"
        antes = (rend.get(ult - 2) or {}).get(et)
        if antes and antes.get("abandono") is not None and r.get("abandono") is not None and round(antes["abandono"], 1) != round(r["abandono"], 1):
            t += f" (abandono em {ult - 2}: {pct(antes['abandono'], 1)})"
        series = aprov.get((et, ult)) or {}
        total = series.get(0)
        if total is not None and et in NOME_SERIE:
            fora = [f"{NOME_SERIE[et](s)} com {pct(v, 1)}" for s, v in sorted(series.items()) if s and v and total - v >= DESTOA]
            if fora:
                t += f"; aprovação bem abaixo da etapa ({pct(total, 1)}): {juntar(fora)}"
        partes.append(t)
    return f"- **Fluxo em {ult} (Inep, taxas de rendimento):** {'; '.join(partes)}." if partes else None


def professores(c: dict, ctx: dict) -> list[str]:
    p = [duas("aulas dadas por professor com formação adequada:", c.get("formacao_adequada_anos_iniciais"), c.get("formacao_adequada_anos_finais"), pct),
         duas("professores com curso superior:", ctx.get("docentes_com_superior_anos_iniciais"), ctx.get("docentes_com_superior_anos_finais"), pct),
         f"permanência dos professores na escola (regularidade, Inep) {br(c['regularidade_docente'], 1)} de 5" if c.get("regularidade_docente") is not None else None,
         duas("professores com esforço alto (muitas turmas, escolas ou alunos):", ctx.get("esforco_docente_alto_anos_iniciais"), ctx.get("esforco_docente_alto_anos_finais"), pct)]
    out = []
    p = [x for x in p if x]
    if p:
        out.append(f"- **Professores (Inep):** {'; '.join(p)}.")
    dist = duas("", c.get("distorcao_anos_iniciais"), c.get("distorcao_anos_finais"), lambda v: pct(v, 1))
    if dist:
        out.append(f"- **Alunos com 2 anos ou mais de atraso (distorção idade-série, Inep):**{dist}.")
    return out


def escola_txt(c: dict) -> str | None:
    """Itens do Censo (tem / falta), computadores, transporte, equipe declarada, conselho e grêmio."""
    if c.get("edicao") is None or "tem_banheiro" not in c:
        return None
    lista = ITENS_INFANTIS + [i for i in ITENS if i[0] not in SO_PARA_MAIORES] if so_infantil(c) else ITENS
    tem = [n for k, n in lista if c.get(k) is True]
    falta = [n for k, n in lista if c.get(k) is False]
    partes = []
    if falta:
        partes.append(f"falta {juntar(falta)}")
    if tem:
        partes.append(f"tem {juntar(tem)}")
    if not so_infantil(c):
        comp = sum(c.get(k) or 0 for k in ("computadores_alunos_desktop", "computadores_alunos_portatil", "tablets_alunos"))
        partes.append(f"{plural(comp, 'computador ou tablet', 'computadores ou tablets')} para os alunos" if comp else "nenhum computador ou tablet para os alunos")
    if c.get("matriculas_transporte_publico"):
        partes.append(f"transporte escolar público para {plural(c['matriculas_transporte_publico'], 'aluno', 'alunos')}")
    sem = [n for k, n in EQUIPE if c.get(k) == 0]
    com = [n for k, n in EQUIPE if c.get(k)]
    if sem or com:
        partes.append("equipe declarada: " + "; ".join(x for x in (f"com {juntar(com)}" if com else None, f"sem {juntar(sem)}" if sem else None) if x))
    for k, n in (("tem_conselho_escolar", "conselho escolar"), ("tem_gremio_estudantil", "grêmio estudantil")):
        if c.get(k) is not None and not (k == "tem_gremio_estudantil" and so_infantil(c)):
            partes.append(f"{n}: {'sim' if c[k] else 'não'}")
    return f"- **Escola (Censo {c['edicao']}):** {'; '.join(partes)}." if partes else None


# ---------------------------------------------------------------- o bloco

def ideb_linhas(e: dict, c: dict | None, edicao_atual: int) -> list[str]:
    out = []
    oferece = set((c.get("etapas") or "").split("+")) if c and c.get("etapas") else None
    for et, sigla, rot, serie in ETAPAS_IDEB:
        linhas = (e.get("ideb") or {}).get(et) or {}
        com_nota = [ed for ed, l in linhas.items() if l.get("ideb") is not None]
        recentes = [ed for ed in com_nota if ed >= EDICOES[0]]
        nao_oferece = oferece is not None and sigla not in oferece
        if recentes:
            nota = f" Só histórico: no Censo de {c['edicao']} a escola não oferece mais os {rot}." if nao_oferece else ""
            traj = trajetoria(linhas)
            out.append(f"- **Ideb dos {rot}:** {edicoes_txt(linhas)}." + (f" Trajetória: {traj}" if traj else "") + nota)
            ult = linhas.get(edicao_atual)
            s = saeb_txt(serie, ult) if ult and not nao_oferece else None
            if s:
                out.append(f"- **Saeb {edicao_atual}, {serie}º ano:** {s}.")
        elif not nao_oferece and (com_nota or linhas.get(edicao_atual)):
            ult_nota = max(com_nota) if com_nota else None
            desde = f"a última nota é de {ult_nota}" if ult_nota else "nunca teve nota divulgada"
            out.append(f"- **Ideb dos {rot}:** sem nota de {EDICOES[0]} a {EDICOES[-1]} ({desde}); em {edicao_atual}: {motivo(edicao_atual, linhas.get(edicao_atual))}.")
    return out


def bloco(inep: str, e: dict, c: dict | None, extra: dict, rede_especial: float | None, edicao_atual: int) -> list[str]:
    """As linhas do bloco de uma escola, sem o título (o gerador põe o título e o 'sem avaliação')."""
    c = c or {}
    ctx = extra.get("contexto") or {}
    anos = extra.get("censo_anos") or {}
    out = []
    p = perfil(c, ctx, anos, rede_especial) if c else None
    if p:
        out.append(p)
    out += ideb_linhas(e, c, edicao_atual)
    etapas = [(et, rot) for et, _s, rot, _n in ETAPAS_IDEB]
    f = fluxo(extra.get("rendimento") or {}, extra.get("aprovacao") or {}, etapas)
    if f:
        out.append(f)
    if c:
        out += professores(c, ctx)
        esc = escola_txt(c)
        if esc:
            out.append(esc)
    pd = pdde_txt(extra.get("pdde") or {}, extra.get("pdde_situacao") or {})
    if pd:
        out.append(pd)
    avisos = conferir_censo([a | {"edicao": ano} for ano, a in anos.items()])
    if avisos:
        out.append(f"- **A conferir com a escola:** {' '.join(avisos)}")
    return out


def _reais(v: float) -> str:
    return f"R$ {br(v / 1e3, 1)} mil" if v >= 1e3 else f"R$ {br(v, 0)}"


def pdde_txt(pdde: dict[int, list[dict]], situacao: dict[int, dict]) -> str | None:
    """PDDE da escola: pago por ano (programas do último ano), devido e não pago, saldo do dia da consulta e prestação de contas.
    Pago None (antes de 2021) é "não informado" pelo PDDE Info, não zero."""
    anos = sorted(a for a, ls in pdde.items() if any((l["pago"] or 0) > 0 or (l["devido"] or 0) > 0 for l in ls))
    if not anos and not situacao:
        return None
    partes, pagos = [], []
    for a in anos:
        devido = sum(l["devido"] or 0 for l in pdde[a])
        if all(l["pago"] is None for l in pdde[a]):
            partes.append(f"{a}: não informado ({_reais(devido)} previstos)")
            continue
        pagos.append(a)
        pago = sum(l["pago"] or 0 for l in pdde[a])
        t = f"{a}: {_reais(pago)}"
        if devido - pago >= 1:
            t += f" ({_reais(devido - pago)} devidos e não pagos)"
        partes.append(t)
    txt = "- **PDDE (dinheiro do FNDE direto para a escola), pago por ano:** " + ("; ".join(partes) + "." if partes else "nenhum pagamento achado.")
    if pagos:
        programas = sorted({l["programa"] for l in pdde[pagos[-1]] if (l["pago"] or 0) > 0})
        if programas:
            txt += f" Em {pagos[-1]}: {juntar(programas)}."
    saldo = next((situacao[a]["saldo_em_conta"] for a in sorted(situacao, reverse=True) if situacao[a].get("saldo_em_conta")), None)
    if saldo:
        txt += f" Saldo em conta no dia da consulta: {_reais(saldo)}."
    if situacao:
        ult = max(situacao)
        s = situacao[ult]
        if s.get("pendencias"):
            txt += f" Em {ult}, o PDDE Info apontava: {s['pendencias']}; com pendência, a escola deixa de receber até resolver."
        elif s.get("prestacao_suspensa") is True:
            txt += f" Em {ult}, a escola estava com repasse suspenso por pendência na prestação de contas."
        elif s.get("prestacao_suspensa") is False:
            txt += f" Em {ult}, nenhuma pendência apontada."
    return txt + " Fonte: FNDE, PDDE Info."


# ---------------------------------------------------------------- carga

COLUNAS_CENSO = ("tem_agua_potavel", "tem_banheiro", "tem_cozinha", "tem_refeitorio", "tem_quadra_esportes", "tem_laboratorio_informatica",
                 "tem_laboratorio_ciencias", "tem_internet_alunos", "tem_banheiro_acessivel", "tem_rampa", "tem_sala_atendimento_especial",
                 "tem_parque_infantil", "tem_banheiro_infantil", "tem_sala_repouso", "tem_material_infantil", "computadores_alunos_desktop",
                 "computadores_alunos_portatil", "tablets_alunos", "matriculas_transporte_publico", "matriculas_educacao_especial",
                 "profissionais_psicologia", "profissionais_bibliotecario", "profissionais_assistencia_social", "profissionais_fonoaudiologia",
                 "profissionais_coordenacao", "tem_conselho_escolar", "tem_gremio_estudantil")


def carregar(de: int, ate: int) -> dict[str, dict]:
    """Por escola municipal (inep): Ideb completo, rendimento, aprovação por série, Censo ano a ano e contexto do Inep."""
    saida: dict[str, dict] = {}
    escolas = """(SELECT DISTINCT codigo_inep FROM observatorio.comparacao_escola WHERE rede = 'MUNICIPAL' AND codigo_ibge BETWEEN %s AND %s)"""
    with cursor() as cur:
        cur.execute(f"""SELECT codigo_inep::text AS inep, etapa, edicao, ideb::float8 AS ideb, nota_padronizada::float8 AS nota, rendimento::float8 AS rendimento,
                              proficiencia_lp::float8 AS portugues, proficiencia_mt::float8 AS matematica, motivo_sem_divulgacao AS motivo
                       FROM observatorio.ideb_da_instituicao WHERE codigo_inep IN {escolas} AND etapa IN ('ANOS_INICIAIS', 'ANOS_FINAIS')""", [de, ate])
        for l in cur.fetchall():
            saida.setdefault(l.pop("inep"), {}).setdefault("ideb", {}).setdefault(l.pop("etapa"), {})[l.pop("edicao")] = l
        cur.execute(f"SELECT * FROM observatorio.rendimento_da_instituicao WHERE codigo_inep IN {escolas} AND ano >= 2019", [de, ate])
        for l in cur.fetchall():
            por = {}
            for et, suf in (("ANOS_INICIAIS", "anos_iniciais"), ("ANOS_FINAIS", "anos_finais")):
                v = {k: None if l[f"{k}_{suf}"] is None else float(l[f"{k}_{suf}"]) for k in ("aprovacao", "reprovacao", "abandono")}
                if v["aprovacao"] is not None:
                    por[et] = v
            if por:
                saida.setdefault(l["codigo_inep"], {}).setdefault("rendimento", {})[l["ano"]] = por
        cur.execute(f"""SELECT codigo_inep::text AS inep, etapa, edicao, serie, aprovacao::float8 AS aprovacao FROM observatorio.aprovacoes_da_instituicao
                        WHERE codigo_inep IN {escolas} AND edicao >= 2023 AND aprovacao IS NOT NULL""", [de, ate])
        for l in cur.fetchall():
            saida.setdefault(l["inep"], {}).setdefault("aprovacao", {}).setdefault((l["etapa"], l["edicao"]), {})[l["serie"]] = l["aprovacao"]
        por_etapa = ", ".join(OFERTA + MATRICULAS)
        cur.execute(f"""SELECT codigo_inep::text AS inep, edicao, matriculas_total, salas_utilizadas, turmas_total, {por_etapa}
                        FROM observatorio.censo_da_instituicao WHERE codigo_inep IN {escolas} AND edicao >= 2019""", [de, ate])
        for l in cur.fetchall():
            saida.setdefault(l.pop("inep"), {}).setdefault("censo_anos", {})[l.pop("edicao")] = l
        cur.execute(f"""SELECT DISTINCT ON (codigo_inep) codigo_inep::text AS inep, horas_de_aula_anos_iniciais::float8 AS horas_de_aula_anos_iniciais,
                              horas_de_aula_anos_finais::float8 AS horas_de_aula_anos_finais, alunos_por_turma_anos_iniciais::float8 AS alunos_por_turma_anos_iniciais,
                              alunos_por_turma_anos_finais::float8 AS alunos_por_turma_anos_finais, docentes_com_superior_anos_iniciais::float8 AS docentes_com_superior_anos_iniciais,
                              docentes_com_superior_anos_finais::float8 AS docentes_com_superior_anos_finais, esforco_docente_alto_anos_iniciais::float8 AS esforco_docente_alto_anos_iniciais,
                              esforco_docente_alto_anos_finais::float8 AS esforco_docente_alto_anos_finais
                       FROM observatorio.indicadores_de_contexto_da_instituicao WHERE codigo_inep IN {escolas} ORDER BY codigo_inep, ano_referencia DESC""", [de, ate])
        for l in cur.fetchall():
            saida.setdefault(l.pop("inep"), {})["contexto"] = l
        cur.execute("SELECT to_regclass('observatorio.pdde_da_instituicao') IS NOT NULL AS ha")
        if cur.fetchone()["ha"]:
            cur.execute(f"""SELECT codigo_inep::text AS inep, ano, programa, devido::float8 AS devido, pago::float8 AS pago
                            FROM observatorio.pdde_da_instituicao WHERE codigo_inep IN {escolas}""", [de, ate])
            for l in cur.fetchall():
                saida.setdefault(l.pop("inep"), {}).setdefault("pdde", {}).setdefault(l.pop("ano"), []).append(l)
            cur.execute(f"""SELECT codigo_inep::text AS inep, ano, saldo_em_conta::float8 AS saldo_em_conta, prestacao_suspensa, pendencias
                            FROM observatorio.pdde_situacao_da_instituicao WHERE codigo_inep IN {escolas}""", [de, ate])
            for l in cur.fetchall():
                saida.setdefault(l.pop("inep"), {}).setdefault("pdde_situacao", {})[l.pop("ano")] = l
    return saida


def rede_especial(censo: dict[str, dict]) -> float | None:
    """Parte dos alunos da rede municipal na educação especial, somando as escolas do último Censo."""
    alunos = sum(c.get("alunos") or 0 for c in censo.values() if c.get("matriculas_educacao_especial") is not None)
    esp = sum(c.get("matriculas_educacao_especial") or 0 for c in censo.values())
    return 100 * esp / alunos if alunos else None
