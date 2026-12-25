"""Seções da rede na ficha do município (spec 20261224-1100, D5 e R3, R6).

Os números vêm das mesmas funções do Observatório (`vaar.da_rede`, `dinheiro.montar`, `saeb_rede.montar`) e das séries de
`contexto_municipio`. Sem tabela: o pedaço que a busca devolve perderia o cabeçalho.
"""
from __future__ import annotations

from app.observatorio.db import cursor

# Texto pedido pelo Thiago (24/12): vem antes dos números, sempre que a participação no Saeb aparece.
AVISO_SAEB = ("O Saeb não separa rede municipal de estadual: os números somam as escolas públicas das duas redes no município, "
              "não só as da prefeitura")
AVISO_TRANSICAO = ("O Inep não separa rede municipal de estadual nas taxas de transição por município: os números somam as escolas "
                   "públicas das duas redes, não só as da prefeitura")

CONDICOES = {"I": "diretor escolhido por mérito ou com a comunidade", "II": "pelo menos 80% dos alunos no Saeb",
             "III": "reduzir a desigualdade de aprendizagem", "IV": "lei estadual do ICMS educacional", "V": "currículo alinhado à BNCC"}
SITUACAO = {"dois": "recebeu pelos dois resultados (aprendizagem e permanência)", "um": "recebeu por um resultado",
            "melhorou_zerada": "melhorou a aprendizagem, mas foi zerada por uma condição", "zerada": "zerada por uma condição, sem melhorar a aprendizagem",
            "sem_avanco": "cumpriu as condições, mas não melhorou"}
ANOS_DINHEIRO = range(2021, 2026)
ETAPAS_VINCULO = (("basica", "toda a educação básica"), ("creche", "creche"), ("pre_escola", "pré-escola"),
                  ("anos_iniciais", "anos iniciais"), ("anos_finais", "anos finais"))
ETAPAS_TRANSICAO = (("anos_iniciais", "anos iniciais"), ("anos_finais", "anos finais"), ("medio", "ensino médio"))
TAXAS = (("promocao", "promoção"), ("repeticao", "repetência"), ("evasao", "evasão"), ("migracao_eja", "migração para a EJA"))
PARTICIPACAO = (("5ef", "5º ano"), ("9ef", "9º ano"), ("em", "ensino médio"))
QUESTIONARIO = (("diretor_menos_2_anos_na_escola", "Escolas com diretor há menos de 2 anos na escola", "diretor"),
                ("conselho_escolar", "Escolas com Conselho Escolar", "diretor"),
                ("trafico_drogas", "Escolas em que o diretor relatou tráfico de drogas no ano", "diretor"),
                ("professor_formacao_20h", "Professores que fizeram ao menos um curso de 20 a 180 horas no ano", "professor"),
                ("professor_menos_3_anos_na_escola", "Professores há menos de 3 anos na escola", "professor"))


def br(v: float, casas: int = 1) -> str:
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v: float, casas: int = 0) -> str:
    return f"{br(v, casas)}%"


def curto(v: float) -> str:
    a = abs(v)
    sinal = "−" if v < 0 else ""
    if a >= 1e9:
        return f"{sinal}R$ {br(a / 1e9, 1)} bi"
    if a >= 1e6:
        return f"{sinal}R$ {br(a / 1e6, 1)} mi"
    if a >= 1e3:
        return f"{sinal}R$ {br(a / 1e3, 0)} mil"
    return f"{sinal}R$ {br(a, 0)}"


def juntar(itens: list[str]) -> str:
    return itens[0] if len(itens) == 1 else ", ".join(itens[:-1]) + " e " + itens[-1]


# ---------------------------------------------------------------- VAAR: as condições, ano a ano

def vaar_condicoes(v: dict) -> list[str]:
    """Por ano: a situação, a condição que falhou e a mudança na aprendizagem (R3.1)."""
    if not v.get("disponivel"):
        return []
    out = []
    for a in v.get("anos") or []:
        if not a.get("situacao"):
            continue
        t = SITUACAO[a["situacao"]]
        if a.get("valor") is None and a["situacao"] in ("dois", "um"):  # ano ainda não pago: habilitada, não "recebeu"
            t = t.replace("recebeu", "vai receber")
        if a["situacao"] in ("melhorou_zerada", "zerada"):
            f = a.get("falhas") or []
            t += f"; não cumpriu {'a condição' if len(f) == 1 else 'as condições'} {juntar([f'{x} ({CONDICOES.get(x, x)})' for x in f])}" if f else "; a base não diz qual condição falhou"
        elif a["situacao"] == "um":
            t += " (só a aprendizagem)" if a.get("ganhou_aprendizagem") else " (só a permanência)"
        if a.get("mudanca") is not None:
            t += f"; aprendizagem {'subiu' if a['mudanca'] > 0 else 'caiu' if a['mudanca'] < 0 else 'ficou igual'} {br(abs(a['mudanca']), 2)} no indicador do Inep"
        out.append(f"- **VAAR de {a['ano']}, condições:** {t}.")
    if out:
        out.append("- **As cinco condições do VAAR:** " + "; ".join(f"{c}, {n}" for c, n in CONDICOES.items())
                   + ". Quem não cumpre uma delas fica sem o VAAR do ano, mesmo que melhore. Fonte: Inep, indicadores do VAAR.")
    return out


# ---------------------------------------------------------------- dinheiro: quanto entra e onde vai

def _valor(linha: dict, v: float) -> str:
    if linha.get("unidade") == "%":
        return pct(v, 1)
    return f"R$ {br(v, 0)}" if abs(v) < 100_000 else curto(v)  # valor por aluno: o número inteiro, não "R$ 8 mil"


def _serie_dinheiro(linha: dict) -> str | None:
    vs = [x for x in linha["valores"] if x["ano"] in ANOS_DINHEIRO]
    if not vs:
        return None
    txt = " · ".join(f"{x['ano']}: {_valor(linha, x['valor'])}" for x in vs)
    marcas = [f"{x['ano']}, {x['a_conferir'].replace(' (', ', ').rstrip(')')}" for x in vs if x.get("a_conferir")]
    return txt + (f"; a conferir: {'; '.join(marcas)}" if marcas else "")


def cobertura_txt(d: dict) -> list[str]:
    """R9 (spec 20261224-1254): o que os números cobrem e o que fica fora, antes dos números da seção."""
    c = d.get("cobertura")
    if not c:
        return []
    topo = []
    if c.get("resultado"):
        topo.append("- **Dinheiro que depende de resultado** (já está dentro do Fundeb e do ICMS, não é dinheiro a mais):")
        topo += [f"  - {f}" for f in c["resultado"]]
        topo.append(f"  - Como funciona: {RESULTADO_REGRA}")
        topo.append("  - VAAR, Fonte: FNDE. ICMS pela nota, Fonte: Sefaz-AL, Índices de Participação dos Municípios no ICMS.")
    if c.get("travado"):
        topo.append("- **Dinheiro travado ou que deixou de entrar:**")
        topo += [f"  - {f}" for f in c["travado"]]
    return topo + [f"- **Atenção, o que estes números cobrem:** {' '.join(c['despesa'])}",
                   f"- **Fica fora desse total:** {' '.join(c['fora'])}",
                   f"- **Receitas, o que temos e o que falta:** {' '.join(c['receita'])}",
                   "- **O que é cada receita e como pode ser gasta, com exemplos:** ver `BR-cada-receita-como-gastar.md` na base de "
                   "financiamento."]


RESULTADO_REGRA = ("o VAAR é parte da complementação da União ao Fundeb e vai para a rede que cumpre as condições "
                   "(entre elas, 80% dos alunos no Saeb) e melhora atendimento e aprendizagem medida pelo Saeb, a prova do Ideb; conta a "
                   "melhora, não o nível. O ICMS educacional de Alagoas reparte 18% da cota municipal do ICMS pelo IQEAL (nota de "
                   "qualidade educacional da SEPLAG e da SEDUC), comparando a nota do município com a soma dos 102. Os dois já estão "
                   "dentro do Fundeb e do ICMS: melhorar não traz dinheiro à parte, aumenta essa parte.")


PDDE_O_QUE = ("Programa Dinheiro Direto na Escola: dinheiro do FNDE que cai na conta do caixa escolar, para a escola decidir com "
             "a comunidade (pequenos reparos, material, equipamentos). O valor básico depende do número de alunos no Censo Escolar "
             "do ano anterior, com uma parte fixa por escola e uma parte por aluno (Resolução CD/FNDE nº 15/2021 e atualizações); há "
             "ainda ações com finalidade própria, como Educação Conectada, tempo integral, sala de recursos e escola acessível. Para "
             "receber, a escola precisa ter caixa escolar (escola pequena pode receber pela prefeitura) e prestar contas em dia: "
             "pendência suspende o repasse. Não passa pela contabilidade da prefeitura, por isso não está na despesa declarada ao Tesouro.")


def fundeb_total(entra: list[dict]) -> list[str]:
    """Quanto de Fundeb entrou no último ano (cota mais complementação da União), com quem produz e de onde tiramos."""
    por = {l["indicador"]: {v["ano"]: v["valor"] for v in l.get("valores") or [] if v.get("valor") is not None} for l in entra}
    cota, comp = por.get("fundeb_cota") or {}, por.get("fundeb_complementacao") or {}
    anos = [a for a in ANOS_DINHEIRO if a in cota]
    if not anos:
        return []
    a = anos[-1]
    c, u = cota[a], comp.get(a) or 0.0
    return [f"- **Fundeb que entrou em {a}:** {curto(c + u)}" + (f" ({curto(c)} da cota do município mais {curto(u)} de complementação da União)" if u else "")
            + ". Quem produz o dado: a prefeitura, que declara as contas ao Tesouro Nacional. De onde o EduTrilha tirou: Siconfi. "
            "O FNDE calcula e o Tesouro repassa o Fundeb, mas o total recebido que aparece aqui é o que a prefeitura declarou. Fonte: Siconfi."]


def dinheiro_txt(d: dict, codigo: str | None = None, parte: str | None = None) -> list[str]:
    """R6: o que entra, onde vai e, em merenda e transporte, quanto a União mandou contra o que a rede declarou.

    Impostos um a um (pedido de 25/12): não dependem de resultado e não são o foco do parceiro; a ficha só aponta a tela.
    `parte` (spec 20261225-1630, roteiro da tela): "entra" (3.3 Quanto entra), "vai" (3.4 Onde vai) ou None (tudo)."""
    out = []
    grupos = {"entra": ("entra",), "vai": ("vai", "por_tipo", "por_fonte", "outros")}.get(parte, ("entra", "vai", "por_tipo", "por_fonte", "outros"))
    if d.get("de_onde") and codigo and parte != "vai":
        out.append("- **Impostos um a um e dinheiro carimbado, ano a ano (IPTU, ISS, FPM, ICMS e outros):** não entram nesta ficha, porque não "
                   "dependem do resultado da rede. Para quem quiser ver, estão no Observatório EduTrilha: "
                   f"[Financiamento, de onde vem o dinheiro](https://edutrilha.com.br/observatorio/municipio/{codigo}/financiamento#secao-receita_msc).")
    for grupo, titulo, fonte in (("entra", "Dinheiro que entra na educação (o Fundeb pela contabilidade da prefeitura; o resto, pelos repasses do FNDE)", None),
                                 ("vai", "Onde o dinheiro vai, pelo que a prefeitura declarou", "Siope"),
                                 ("por_tipo", "Despesa com educação por tipo, pela contabilidade enviada ao Tesouro", "Siconfi, Matriz de Saldos Contábeis"),
                                 ("por_fonte", "Com que dinheiro a educação foi paga (fonte de recurso)", "Siconfi, Matriz de Saldos Contábeis"),
                                 ("outros", "Para comparar", None)):
        if grupo not in grupos:
            continue
        linhas = [(l, _serie_dinheiro(l)) for l in d.get(grupo) or []]
        linhas = [(l, s) for l, s in linhas if s]
        if not linhas:
            continue
        out.append(f"- **{titulo}, de {ANOS_DINHEIRO[0]} a {ANOS_DINHEIRO[-1]}:**" + (f" Fonte: {fonte}." if fonte else ""))
        if grupo == "entra":  # cada linha com a sua fonte: o Fundeb recebido vem do Siconfi, não do FNDE (pergunta-teste rastro:12)
            out += [f"  - {l['nome']}: {s}. Fonte: {'Siconfi' if l['indicador'].startswith('fundeb_') else 'FNDE'}." for l, s in linhas]
            out += fundeb_total(d.get("entra") or [])
        else:
            out += [f"  - {l['nome']}: {s}." for l, s in linhas]
    if parte != "vai" and any(l["indicador"].startswith("pdde_") for l in d.get("entra") or []):
        out.append(f"- **O que é o PDDE:** {PDDE_O_QUE}")
    for u in (d.get("uniao_rede") or []) if parte != "entra" else []:
        anos = [a for a in u["anos"] if a["ano"] in ANOS_DINHEIRO]
        if not anos:
            continue
        nome = "merenda" if u["area"] == "merenda" else "transporte escolar"
        partes = []
        for a in anos:
            t = f"{a['ano']}, a União mandou {curto(a['uniao'])} e a rede declarou {curto(a['rede'])}"
            if a["proprio"] > 0 and a.get("proprio_percentual") is not None:
                t += f": {curto(a['proprio'])} saíram do caixa da prefeitura ({pct(a['proprio_percentual'])})"
            elif a["proprio"] < 0:
                t += ": a rede declarou menos do que a União mandou (a conferir)"
            partes.append(t)
        out.append(f"- **{nome.capitalize()}: quanto a União mandou ({u['programa']}) e quanto a rede declarou:** {'; '.join(partes)}.")
    if d.get("falta") and parte != "entra":
        out.append(f"- **O que falta:** {d['falta']}")
    if out and d.get("cuidado") and parte != "entra":
        out.append(f"- **Cuidado ao ler:** {d['cuidado']}")
    return out


def pdde_escolas(codigo: int) -> dict:
    from app.observatorio.listas_da_rede import pdde_escolas as ler
    return ler(codigo)


def pdde_escolas_txt(d: dict) -> list[str]:
    """Resumo do PDDE nas escolas da rede no último ano: total, escolas pagas, suspensas (com nome: escola é dado público)."""
    itens, ano = d.get("itens") or [], d.get("ano")
    if not itens or not ano:
        return []
    pago = sum(i["pago"] for i in itens)
    com = sum(1 for i in itens if i["pago"] > 0)
    falta = sum(max(0, i["devido"] - i["pago"]) for i in itens)
    out = [f"- **PDDE nas escolas municipais em {ano}:** {curto(pago)} pagos a {com} de {len(itens)} escolas"
           + (f"; {curto(falta)} previstos e não pagos" if falta >= 1 else "") + ". Fonte: FNDE, PDDE Info."]
    por_motivo: dict[str, list[dict]] = {}
    for i in itens:
        for m in filter(None, (i.get("pendencias") or "").split("; ")):
            por_motivo.setdefault(m, []).append(i)
    if not por_motivo:
        susp = [i for i in itens if i["suspensa"]]
        if susp:
            por_motivo["prestação de contas do caixa escolar pendente"] = susp
    for m, es in sorted(por_motivo.items(), key=lambda x: -len(x[1])):
        recebido = sum(i["pago"] for i in es)
        previsto = sum(i["devido"] for i in es)
        out.append(f"- **Escolas com pendência no PDDE em {ano}: {m} ({len(es)}):** "
                   + "; ".join(sorted(i["nome"].title() for i in es))
                   + (f". Juntas receberam {curto(recebido)} de {curto(previsto)} previstos." if previsto >= 1 else "."))
    if por_motivo:
        motivos = d.get("motivos") or []
        out.append("- **Tipos de pendência que impedem a escola de receber o PDDE, e o que fazer** (regra do FNDE). O PDDE Info diz o "
                   "grupo de cada escola; na prestação de contas, escreve só \"há pendência\", sem dizer qual dos quatro primeiros tipos:")
        out += [f"  - {m}" for m in motivos]
    return out


CERTEZA = {"confirmado": "confirmado", "informado": "informado pela rede", "indício": "indício, a confirmar"}
AVISO_LINHA = ("Texto livre, escrito à mão a partir de diários oficiais, leis e informações de quem conhece a rede; "
               "cada fato diz a fonte e a certeza")


def linha_do_tempo(codigo: int) -> list[dict]:
    from app.observatorio.linha_do_tempo import do_municipio
    return do_municipio(codigo)["itens"]


def linha_do_tempo_txt(itens: list[dict]) -> list[str]:
    """Um fato por linha, em ordem de data, com fonte (e link, se houver) e certeza escritas."""
    if not itens:
        return []
    out = [f"- **Cuidado ao ler:** {AVISO_LINHA}."]
    for i in itens:
        quando = "/".join(reversed(i["data"].split("-"))) if i.get("data") else str(i["ano"])
        fonte = f"[{i['fonte']}]({i['link']})" if i.get("link") else i["fonte"]
        out.append(f"- **{quando} ({i['tema']}):** {i['texto'].rstrip('.')}. Fonte: {fonte}; {CERTEZA.get(i['certeza'], i['certeza'])}.")
    return out


# ---------------------------------------------------------------- Saeb da rede

def _anos(serie: dict[int, float], fmt) -> str:
    return " · ".join(f"{a}: {fmt(v)}" for a, v in sorted(serie.items()))


def saeb_rede_txt(s: dict, ctx: dict[str, dict[int, float]]) -> list[str]:
    """Níveis (só a rede municipal) e, separado e com o aviso antes, a participação (públicas juntas)."""
    out = []
    comp = {"LP": "português", "MT": "matemática"}
    for x in s.get("series") or []:
        anos = {a["ano"]: a["adequado_percentual"] for a in x["anos"]}
        if anos:
            out.append(f"- **Aprendizado adequado na rede municipal, {x['serie']}º ano, {comp.get(x['componente'], x['componente'])} "
                       f"(% dos alunos a partir de {x['adequado_a_partir_de']} pontos):** {_anos(anos, pct)}.")
    if out:
        out.append(f"- **De onde vem:** distribuição dos alunos por nível do Saeb, só da rede municipal (planilhas de resultados do Inep); "
                   f"o corte do adequado é o do Todos pela Educação. Fonte: Inep, resultados do Saeb.")
    part = []
    for et, rot in PARTICIPACAO:
        p = ctx.get(f"saeb_publicas_{et}_participacao_percentual") or {}
        ab, tot = ctx.get(f"saeb_publicas_{et}_escolas_abaixo_80") or {}, ctx.get(f"saeb_publicas_{et}_escolas_avaliadas") or {}
        anos = sorted(set(p) | set(tot))
        if not anos:
            continue
        itens = []
        for a in anos:
            t = [f"{pct(p[a], 1)} dos alunos" if a in p else None,
                 f"{br(ab.get(a, 0), 0)} de {br(tot[a], 0)} escolas abaixo de 80%" if tot.get(a) else None]
            itens.append(f"{a}: " + ", ".join(x for x in t if x))
        part.append(f"  - {rot}: {' · '.join(itens)}.")
    if part:
        out.append(f"- **Participação no Saeb, escolas públicas municipais e estaduais juntas.** Atenção: {AVISO_SAEB[0].lower() + AVISO_SAEB[1:]}. "
                   "A condição II do VAAR pede 80% dos alunos. Fonte: Inep, microdados do Saeb.")
        out += part
    return out


# ---------------------------------------------------------------- professores, transição e questionários

def vinculo_txt(ctx: dict[str, dict[int, float]]) -> list[str]:
    out = []
    for et, rot in ETAPAS_VINCULO:
        ef, te = ctx.get(f"vinculo_{et}_efetivo_percentual") or {}, ctx.get(f"vinculo_{et}_temporario_percentual") or {}
        anos = sorted(set(ef) | set(te))
        if anos:
            out.append(f"  - {rot}: " + " · ".join(f"{a}: " + ", ".join(x for x in (f"efetivos {pct(ef[a])}" if a in ef else None,
                                                                                      f"temporários {pct(te[a])}" if a in te else None) if x) for a in anos) + ".")
    if out:
        out.insert(0, "- **Professores da rede municipal por vínculo (% dos professores):** um professor pode ter mais de um vínculo, "
                      "então efetivos e temporários podem somar mais de 100%. Fonte: Inep, Sinopse Estatística da Educação Básica.")
    return out


def transicao_txt(ctx: dict[str, dict[int, float]]) -> list[str]:
    out = []
    for et, rot in ETAPAS_TRANSICAO:
        anos = sorted({a for t, _ in TAXAS for a in (ctx.get(f"transicao_publicas_{t}_{et}_percentual") or {})})
        if not anos:
            continue
        def ano(a):
            return f"{a} para {a + 1}: " + ", ".join(f"{n} {pct(ctx[f'transicao_publicas_{t}_{et}_percentual'][a], 1)}" for t, n in TAXAS
                                                    if a in (ctx.get(f"transicao_publicas_{t}_{et}_percentual") or {}))
        out.append(f"  - {rot}: {ano(anos[-1])}" + (f" (em {ano(anos[0])})" if len(anos) > 1 else "") + ".")
    if out:
        out.insert(0, f"- **Taxas de transição, escolas públicas municipais e estaduais juntas.** Atenção: {AVISO_TRANSICAO[0].lower() + AVISO_TRANSICAO[1:]}. Promoção: "
                      "passou de ano; repetência: ficou na mesma série; evasão: saiu da escola e não voltou no ano seguinte. Fonte: Inep, taxas de transição.")
    return out


def questionarios_txt(ctx: dict[str, dict[int, float]]) -> list[str]:
    out = []
    for k, rot, quem in QUESTIONARIO:
        v, n = ctx.get(f"saeb_publicas_{k}_percentual") or {}, ctx.get(f"saeb_publicas_{k}_respostas") or {}
        if v:
            out.append(f"  - {rot}: " + " · ".join(f"{a}: {pct(v[a])}" + (f" ({br(n[a], 0)} respostas)" if a in n else "") for a in sorted(v)) + ".")
    if out:
        out.insert(0, f"- **Questionários do Saeb (respostas do diretor e dos professores), escolas públicas municipais e estaduais juntas.** "
                      f"Atenção: {AVISO_SAEB[0].lower() + AVISO_SAEB[1:]}. É o que quem respondeu declarou; com poucas respostas, uma escola muda muito o percentual. "
                      "Fonte: Inep, microdados do Saeb.")
    return out


NOMES_CONTEXTO = ([f"saeb_publicas_{et}_{k}" for et, _ in PARTICIPACAO for k in ("participacao_percentual", "escolas_abaixo_80", "escolas_avaliadas")]
                  + [f"vinculo_{et}_{v}_percentual" for et, _ in ETAPAS_VINCULO for v in ("efetivo", "temporario")]
                  + [f"transicao_publicas_{t}_{et}_percentual" for t, _ in TAXAS for et, _ in ETAPAS_TRANSICAO]
                  + [f"saeb_publicas_{k}_{s}" for k, *_ in QUESTIONARIO for s in ("percentual", "respostas")])


def carregar_contexto(de: int, ate: int) -> dict[str, dict[str, dict[int, float]]]:
    """codigo_ibge (texto) -> indicador -> ano -> valor, só dos indicadores destas seções."""
    saida: dict[str, dict[str, dict[int, float]]] = {}
    with cursor() as cur:
        cur.execute("""SELECT codigo_ibge::text AS cod, indicador, ano_referencia AS ano, valor::float8 AS valor FROM observatorio.contexto_municipio
                       WHERE codigo_ibge BETWEEN %s AND %s AND indicador = ANY(%s) AND valor IS NOT NULL""", [de, ate, NOMES_CONTEXTO])
        for l in cur.fetchall():
            saida.setdefault(l["cod"], {}).setdefault(l["indicador"], {})[l["ano"]] = l["valor"]
    return saida


# Spec 20261225-1130 (pedido de 25/12): as compras de educação entram no parceiro. Software de outras áreas (saúde, tributos) fica fora.
FORA_DA_EDUCACAO = "software: "
MAXIMO_DE_COMPRAS = 12


def compras(codigo: int) -> dict:
    from app.observatorio.compras import do_municipio
    return do_municipio(codigo)


def compras_txt(d: dict, codigo: str) -> list[str]:
    """O que a prefeitura comprou em educação (PNCP): total por tipo e as maiores compras. Pessoa física já vem sem nome."""
    itens = [x for x in d.get("itens") or [] if not (x["categoria"].startswith(FORA_DA_EDUCACAO) and x["categoria"] != "software: educação")]
    validos = [x for x in itens if x.get("valor") and not x.get("a_conferir")]
    if not validos:
        return []
    anos = sorted({x["ano"] for x in validos})
    total = sum(x["valor"] for x in validos)
    por_tipo: dict[str, list[float]] = {}
    for x in validos:
        por_tipo.setdefault(x["categoria"], []).append(x["valor"])
    tipos = sorted(por_tipo.items(), key=lambda t: -sum(t[1]))
    link = f"https://edutrilha.com.br/observatorio/municipio/{codigo}/plano#agindo"
    out = [f"- **Compras de educação publicadas, de {anos[0]} a {anos[-1]}:** {len(validos)} compras, {curto(total)} no total. "
           "Fonte: [PNCP, Portal Nacional de Contratações Públicas](https://pncp.gov.br/), onde a prefeitura publica as compras; "
           f"a lista completa está no [Panorama da rede, O que a prefeitura compra]({link})."]
    out.append("  - Por tipo: " + "; ".join(f"{t}, {curto(sum(v))} ({len(v)} {'compra' if len(v) == 1 else 'compras'})" for t, v in tipos) + ".")
    out.append("- **Maiores compras de educação:**")
    for x in sorted(validos, key=lambda x: -x["valor"])[:MAXIMO_DE_COMPRAS]:
        objeto = " ".join((x.get("objeto") or "").split())
        objeto = objeto[:180].rstrip() + ("…" if len(objeto) > 180 else "")
        modo = f", {x['modalidade'].lower()}" if x.get("modalidade") else ""
        quem = f", fornecedor {x['fornecedor']}" if x.get("fornecedor") else ""
        out.append(f"  - {x['ano']}, {x['categoria']}: {curto(x['valor'])}{modo}{quem}. {objeto.capitalize()}")
    fora = [x for x in itens if x.get("a_conferir")]
    if fora:
        out.append(f"- **Compras com valor a conferir (fora da soma):** {len(fora)}; " + fora[0]["a_conferir"])
    if d.get("cuidado"):
        out.append(f"- **Cuidado ao ler as compras:** {d['cuidado']} Compra é o que foi contratado; não diz se o material chegou nem se foi usado.")
    return out


def _alfabetica(nome: str) -> str:
    import unicodedata
    return unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()


def estado_pdde_e_compras(redes: list[dict], uf_nome: str, data: str) -> str:
    """Arquivo do estado (pedido de 25/12): PDDE repassado às escolas e compras de educação, somados e por rede (ordem alfabética).
    Saldo em conta fica fora: varia muito, sobretudo no fim do ano; o repasse é o principal.
    `redes`: [{"nome", "codigo", "pdde": pdde_escolas(), "compras": compras()}]."""
    l = [f"# {uf_nome}: PDDE repassado às escolas e o que as prefeituras compram em educação",
         f"Dados de {data}. Soma das {len(redes)} redes municipais e uma linha por rede, em ordem alfabética (não é ranking). "
         "O detalhe de cada rede está na ficha dela."]
    pdde = [(r, r["pdde"].get("itens") or [], r["pdde"].get("ano")) for r in redes if r["pdde"].get("itens") and r["pdde"].get("ano")]
    if pdde:
        anos = sorted({a for _, _, a in pdde})
        todas = [i for _, its, _ in pdde for i in its]
        pago, previsto = sum(i["pago"] for i in todas), sum(i["devido"] for i in todas)
        falta = sum(max(0, i["devido"] - i["pago"]) for i in todas)
        l += ["", f"## {uf_nome}: PDDE repassado às escolas municipais ({' e '.join(map(str, anos))})",
              f"- **{uf_nome}, PDDE nas escolas municipais:** {curto(pago)} pagos de {curto(previsto)} previstos, a "
              f"{sum(1 for i in todas if i['pago'] > 0)} de {len(todas)} escolas; {curto(falta)} previstos não entraram. Fonte: FNDE, PDDE Info.",
              "- **Por que importa para a secretaria:** o PDDE cai direto na conta da escola, sem passar pelo caixa da prefeitura. "
              "Escola com pendência (prestação de contas, mandato do caixa escolar, cadastro) deixa de receber; destravar é dinheiro a mais na rede."]
        for r, its, ano in sorted(pdde, key=lambda x: _alfabetica(x[0]["nome"])):
            p, f = sum(i["pago"] for i in its), sum(max(0, i["devido"] - i["pago"]) for i in its)
            l.append(f"- **{r['nome']}, PDDE em {ano}:** {curto(p)} pagos a {sum(1 for i in its if i['pago'] > 0)} de {len(its)} escolas"
                     + (f"; {curto(f)} previstos não entraram" if f >= 1 else "") + ".")
    compras = []
    for r in redes:
        itens = [x for x in r["compras"].get("itens") or [] if x.get("valor") and not x.get("a_conferir")
                 and not (x["categoria"].startswith(FORA_DA_EDUCACAO) and x["categoria"] != "software: educação")]
        if itens:
            compras.append((r, itens))
    if compras:
        todos = [x for _, its in compras for x in its]
        por_tipo: dict[str, list[float]] = {}
        for x in todos:
            por_tipo.setdefault(x["categoria"], []).append(x["valor"])
        inex = sum(x["valor"] for x in todos if (x.get("modalidade") or "").lower().startswith("inexigib"))
        total = sum(x["valor"] for x in todos)
        l += ["", f"## {uf_nome}: o que as prefeituras compram em educação (PNCP)",
              f"- **{uf_nome}, compras de educação publicadas:** {len(todos)} compras de {len(compras)} prefeituras, {curto(total)} no total; "
              f"{round(inex / total * 100)}% do valor sem disputa (inexigibilidade). "
              "Fonte: [PNCP, Portal Nacional de Contratações Públicas](https://pncp.gov.br/).",
              "  - Por tipo: " + "; ".join(f"{t}, {curto(sum(v))} ({len(v)})" for t, v in sorted(por_tipo.items(), key=lambda t: -sum(t[1]))) + ".",
              "- **Cuidado ao ler as compras:** valor contratado, não o que foi pago; antes de 2024 a publicação não era obrigatória, então "
              "faltam compras. Compra não diz se o material chegou nem se foi usado. Pessoa física aparece sem nome."]
        for r, its in sorted(compras, key=lambda x: _alfabetica(x[0]["nome"])):
            tipos: dict[str, float] = {}
            for x in its:
                tipos[x["categoria"]] = tipos.get(x["categoria"], 0) + x["valor"]
            maior = max(tipos.items(), key=lambda t: t[1])
            l.append(f"- **{r['nome']}, compras de educação:** {len(its)} compras, {curto(sum(x['valor'] for x in its))}; "
                     f"o tipo de maior valor é {maior[0]} ({curto(maior[1])}).")
    return "\n".join(l) + "\n"
