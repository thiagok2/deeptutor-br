#!/usr/bin/env python3
"""Repasses do FNDE (merenda, salário-educação, transporte, PDDE, tempo integral, obras) em .md. Só leitura.

Uso:
  fnde_repasses.py municipio IBGE "Nome" SAIDA.md
  fnde_repasses.py estado SAIDA.md
Fontes: staging.fnde_liberacao (consulta Liberação de Recursos do FNDE; prefeituras e Seduc) e
staging.fnde_repasse (Portal da Transparência; usado só no PDDE, pago aos conselhos escolares).
Merenda esperada = matrículas do Censo do ano anterior x valor por dia x 200 dias.
"""
import difflib, functools, re, statistics as st, sys, unicodedata
from collections import defaultdict
from financiamento_potencial import q, fmt, milhao
from receita_por_desempenho import VAL

ANOS = list(range(2019, 2027))
# creche e integral, pré-escola, fundamental, EJA (R$ por aluno e dia letivo)
TX = {**{a: (1.07, .53, .36, .32) for a in (2020, 2021, 2022)}, **{a: (1.37, .72, .50, .41) for a in (2023, 2024, 2025)}, 2026: (1.57, .82, .57, .57)}
ETAPAS = [("creche", "Creche"), ("pre", "Pré-escola"), ("ef", "Ensino fundamental"), ("eja", "EJA")]
PROG = [("merenda", "Merenda (PNAE)", "ALIMENTA"), ("se", "Salário-educação (quota)", "QUOTA"), ("pnate", "Transporte escolar (PNATE)", "PNATE"),
        ("eti", "Escola em Tempo Integral", "ESCOLA EM TEMPO"), ("novas", "Educação infantil, novas turmas e unidades", "EDUCAÇÃO INFANTIL"),
        ("obras", "Obras, ônibus e equipamentos (Proinfância, quadras, PAR)", ("PROINF", "QUADRAS", "PAR -"))]
FONTE_LIB = "FNDE, consulta Liberação de Recursos"


def num(x):
    return float(x) if x else 0.0


def carregar():
    D = {"nome": {int(r["c"]): r["nome"] for r in q("select codigo_ibge c, nome from observatorio.municipios where uf='AL'")}}
    assert len(D["nome"]) == 102
    V, E, P, pr = defaultdict(float), defaultdict(float), defaultdict(set), defaultdict(float)
    # tipo '10' = Seduc, que a consulta mostra dentro de Maceió: fica de fora para não somar ao município
    for r in q("select codigo_ibge c, extract(year from data)::int a, extract(month from data)::int m, bloco b, programa p, parcela k, sum(valor) v from staging.fnde_liberacao where tipo<>'10' group by 1,2,3,4,5,6"):
        c, a, v = int(r["c"]), int(r["a"]), num(r["v"])
        for k, _, pre in PROG:
            if r["b"].startswith(pre):
                V[c, a, k] += v
        if r["b"].startswith("ALIMENTA"):
            p = r["p"]
            # indígena, quilombola e povos tradicionais têm linha própria no lugar da etapa
            e = "trad" if re.search("Indígena|Quilombola|PCT", p) and "MAIS EDU" not in p else "creche" if "Creche" in p else "pre" if "Pré" in p else "eja" if "EJA" in p else "ef" if "Fundamental" in p and "MAIS EDU" not in p else "outros"
            E[c, a, e] += v
            P[c, a, e].add(r["k"])
        if r["b"].startswith("PNATE"):
            pr[c, a, int(r["m"])] += v
    D["V"], D["E"], D["P"], D["pnate_mes"] = V, E, P, pr
    M = defaultdict(float)
    for r in q("select codigo_ibge c, ano_referencia a, indicador i, valor v from observatorio.contexto_municipio where indicador like 'matriculas%municipal'"):
        if int(r["c"]) in D["nome"]:
            M[int(r["c"]), int(r["a"]), r["i"][11:-10]] = num(r["v"])
    D["M"] = M
    D["transp"] = {int(r["c"]): (num(r["rr"]), num(r["t"])) for r in q("""select u.codigo_ibge c, sum(matriculas_residencia_rural) rr, sum(least(matriculas_residencia_rural,matriculas_transporte_publico)) t
        from observatorio.censo_da_instituicao c join observatorio.instituicoes i using(codigo_inep) join observatorio.municipios u on u.id=i.municipio_id
        where u.uf='AL' and rede in ('MUNICIPAL','ESTADUAL') and edicao=2025 group by 1""")}
    return D


def esperado(D, c, a):
    """Merenda pela regra: Censo do ano anterior; aluno integral recebe o valor de creche."""
    t, m = TX[a], lambda k: D["M"].get((c, a - 1, k), 0)
    ip, ii = m("tempo_integral_pre_escola"), m("tempo_integral_anos_iniciais") + m("tempo_integral_anos_finais")
    ef = m("anos_iniciais") + m("anos_finais")
    return {"creche": 200 * t[0] * m("creche"), "pre": 200 * ((m("pre_escola") - ip) * t[1] + ip * t[0]),
            "ef": 200 * ((ef - ii) * t[2] + ii * t[0]), "eja": 200 * t[3] * m("eja")}


def razao(D, c, a):
    e, r = sum(esperado(D, c, a).values()), sum(D["E"][c, a, k] for k in ("creche", "pre", "ef", "eja", "trad"))
    return e, r, (r / e if e else None)


def se_mat(D, c, a):
    m = D["M"].get((c, a - 1, "basica"))
    return D["V"][c, a, "se"] / m if m else None


def tab(cab, linhas):
    return "\n".join(["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)] + ["| " + " | ".join(l) + " |" for l in linhas]) + "\n"


def rs(v):
    return fmt(v, 0, rs=True) if v else "—"


def mm(v, d=1):
    return fmt(v / 1e6, d) + " milhões" if v >= 950e3 else fmt(round(v, -3), rs=True)


# ---------- PDDE: casar o nome do conselho escolar com o da escola ----------
VAZIAS = set("DE DA DO DAS DOS E A O CONSELHO ESCOLAR CAIXA ESCOLA ESCOLAS MUNICIPAL ESTADUAL ENSINO ENS FUNDAMENTAL FUNTAMENTAL BASICA EDUCACAO EDUC INFANTIL CENTRO CRECHE GRAU PROFESSOR PROFESSORA PROF PROFA DR DOUTOR DOUTORA GOVERNADOR GOV UNIDADE EXECUTORA ASSOCIACAO PAIS MESTRES APOIO CMEI CEI UEX COMUNIDADE EM ED INF FUND PADRE PE MARECHAL MAL DESEMBARGADOR DES DEPUTADO DEP SENADOR SEN CONS ESC MUN".split())


@functools.lru_cache(None)
def chave(s):
    t = re.sub(r"[^A-Z0-9 ]", " ", unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().upper()).split()
    return [x for x in t if len(x) > 1 and x not in VAZIAS] or t


@functools.lru_cache(None)
def igual(x, y):
    return x == y or (min(len(x), len(y)) > 3 and difflib.SequenceMatcher(None, x, y).ratio() >= .8)


def parecido(a, b):
    """Jaccard de palavras, aceitando grafia próxima (JAYME/JAIME) e nome cortado no cadastro."""
    ka, kb = chave(a), chave(b)
    n = sum(any(igual(x, y) for y in kb) for x in ka)
    return max(n / len(set(ka) | set(kb)), .9 * n / min(len(ka), len(kb)) if min(len(ka), len(kb)) >= 2 else 0)


def pdde(c, anos=(2025, 2026)):
    # o Portal da Transparência escreve o município em maiúsculas e sem acento
    mu = unicodedata.normalize("NFKD", q(f"select nome from observatorio.municipios where codigo_ibge={c}")[0]["nome"]).encode("ascii", "ignore").decode().upper().replace("'", "''")
    # linha com município preenchido = rede municipal; sem município = rede estadual
    U = {r["f"]: r["n"] for r in q(f"select favorecido f, max(nome_favorecido) n from staging.fnde_repasse where escopo='AL' and acao='0515' and municipio='{mu}' and ano in {anos} and tipo_favorecido like 'Entid%' and nome_favorecido !~* 'pestalozzi|estadual|funcae|amigos' group by 1")}
    S = {r["k"]: (r["n"], num(r["m"])) for r in q(f"select i.codigo_inep k, i.nome n, coalesce(c.matriculas_total,0) m from observatorio.instituicoes i join observatorio.municipios u on u.id=i.municipio_id join observatorio.censo_da_instituicao c on c.codigo_inep=i.codigo_inep and c.edicao=2025 where u.codigo_ibge={c} and i.rede='MUNICIPAL'")}
    pares = sorted(((parecido(n, s[0]), f, k) for f, n in U.items() for k, s in S.items()), reverse=True)
    uf, us = {}, {}
    for x, f, k in pares:
        if x < .5:
            break
        if f not in uf and k not in us:
            uf[f], us[k] = k, f
    # último pagamento de quem não aparece agora: distingue quem parou de quem nunca recebeu
    H = q(f"select nome_favorecido n, max(ano) a, round(avg(v)) v from (select nome_favorecido, ano, sum(valor) v from staging.fnde_repasse where escopo='AL' and acao='0515' and municipio='{mu}' and ano<{min(anos)} and nome_favorecido !~* 'estadual' group by 1,2) x group by 1")
    usados = {U[f] for f in uf}

    # um conselho só pode ser de uma escola: atribui do par mais parecido para o menos
    alvo = {k: s for k, s in S.items() if k not in us and s[1] > 50}
    ult = {}
    for x, i, k in sorted(((parecido(h["n"], s[0]), i, k) for i, h in enumerate(H) if h["n"] not in usados for k, s in alvo.items()), reverse=True):
        if x >= .6 and k not in ult and i not in {v for v in ult.values()}:
            ult[k] = i
    falta = sorted((s + ((H[ult[k]]["a"], num(H[ult[k]]["v"])) if k in ult else (None, 0)) for k, s in alvo.items()), key=lambda s: -s[1])
    anual = {int(r["a"]): r for r in q(f"select ano a, sum(valor) v, count(distinct favorecido) n, count(distinct favorecido) filter (where plano ilike '%despesas diversas%' or plano ilike '%primeira infancia%') b, sum(valor) filter (where plano ilike '%despesas diversas%' or plano ilike '%primeira infancia%') vb from staging.fnde_repasse where escopo='AL' and acao='0515' and municipio='{mu}' and nome_favorecido !~* 'estadual|pestalozzi|funcae|amigos' group by 1")}
    return dict(U=U, S=S, sem_par=[U[f] for f in U if f not in uf], falta=falta, anual=anual, grandes=sum(s[1] > 50 for s in S.values()), us=us)


# ---------- blocos comuns ----------
def valor_vaga(D, c, se):
    M = lambda k: D["M"].get((c, 2025, k), 0)
    t = TX[2026]
    L = [("Nova vaga de creche, tempo integral", VAL["creche integral"], se, 200 * t[0]),
         ("Nova vaga de creche, tempo parcial", VAL["creche parcial"], se, 200 * t[0]),
         ("Nova vaga de pré-escola, tempo integral", VAL["pré-escola integral"], se, 200 * t[0]),
         ("Nova vaga de pré-escola, tempo parcial", VAL["pré-escola parcial"], se, 200 * t[1]),
         ("Aluno dos anos iniciais que passa de parcial a integral", VAL["anos iniciais integral"] - VAL["anos iniciais parcial"], 0, 200 * (t[0] - t[2])),
         ("Aluno dos anos finais que passa de parcial a integral", VAL["anos finais integral"] - VAL["anos finais parcial"], 0, 200 * (t[0] - t[2]))]
    return tab(["Mudança", "Fundeb", "Salário-educação", "Merenda", "Total por aluno e ano"],
               [[n, fmt(f, rs=True), fmt(s, rs=True) if s else "não muda", fmt(p, rs=True), f"**{fmt(f + s + p, rs=True)}**"] for n, f, s, p in L]), L


REGRA_SALDO = """- **Regra que pode explicar parcela que não vem:** se, em 31 de dezembro, a conta da merenda tem saldo acima de **30%** dos recursos disponíveis no ano, o FNDE desconta o excesso dos repasses do ano seguinte, **primeiro do ensino fundamental** e depois das outras etapas (Resolução CD/FNDE 6/2020, art. 47; Informes PNAE 1 e 3 de 2022). O dinheiro em conta continua com a rede, mas o repasse novo não entra."""

CALENDARIO = [["**Até 31/12/2026**", "Conferir o saldo da conta da merenda e do transporte; pagar primeiro com o recurso federal e só depois com o próprio, sem compra apressada", "evita desconto nos repasses de 2027"],
              ["Janeiro", "Conferir no extrato o saldo de 31/12 e pedir ao FNDE a situação do município (coefa@fnde.gov.br)", "merenda"],
              ["Fevereiro a novembro", "Acompanhar cada parcela na consulta Liberação de Recursos; parcela zerada pede resposta no mesmo mês", "merenda, transporte, salário-educação"],
              ["Até a data de referência do Censo (fim de maio)", "Registrar todas as matrículas, o tempo integral, a residência rural e o transporte de cada aluno", "todos os repasses do ano seguinte"],
              ["Ao longo do ano", "Regularizar conselho escolar com cadastro ou prestação de contas pendente", "PDDE"]]

FONTES = """## Fontes

- FNDE, [Liberação de Recursos](https://www.fnde.gov.br/pls/simad/internet_fnde.LIBERACOES_01_PC): pagamentos a prefeituras e à Seduc, consultados em dezembro de 2026.
- CGU, [Portal da Transparência, transferências](https://portaldatransparencia.gov.br/download-de-dados/transferencias): PDDE pago aos conselhos escolares, até novembro de 2026.
- Merenda: Resolução CD/FNDE 6/2020 (regras e saldo), [Informe PNAE 1/2022](https://www.gov.br/fnde/pt-br/acesso-a-informacao/acoes-e-programas/programas/pnae/InformeRecursosPNAE001Fevereiro2022Geral.pdf), [Informe PNAE 3/2022](https://www.gov.br/fnde/pt-br/acesso-a-informacao/acoes-e-programas/programas/pnae/InformeRecursosPNAE003Maro2022ExplicaoSaldoVF.pdf); valores por dia de 2026: Resolução CD/FNDE 1/2026.
- Salário-educação: FNDE, [efeito da ADPF 188 do STF](https://www.gov.br/fnde/pt-br/acesso-a-informacao/acoes-e-programas/financiamento/salario-educacao/efeito-da-adpf-188-stf).
- Transporte: [Resolução CD/FNDE 14/2026](https://www.gov.br/fnde/pt-br/acesso-a-informacao/legislacao/resolucoes/2026/resolucao-cd-fnde-no-14-de-12-de-agosto-de-2026).
- Fundeb 2026: Portaria Interministerial MEC/MF 11/2026. Matrículas: Censo Escolar (Inep).
"""


def municipio(c, nome, saida):
    D = carregar()
    assert D["nome"].get(c) == nome, (c, D["nome"].get(c), nome)
    V, E, P = D["V"], D["E"], D["P"]
    ctx = f"Contexto: {nome}/AL (IBGE {c}), rede municipal."
    se, m25 = se_mat(D, c, 2026), D["M"][c, 2025, "basica"]
    pd = pdde(c)
    R = {a: razao(D, c, a) for a in TX}
    perda = {a: R[a][0] - R[a][1] for a in (2022, 2023, 2024, 2025, 2026) if R[a][2] < .9}
    o = [f"# {nome} (AL): repasses do FNDE (merenda, salário-educação, transporte, PDDE)\n",
         f"{ctx} Dinheiro federal da educação que vem **além do Fundeb**, de 2019 a 2026: quanto entrou, quanto deveria ter entrado pela regra e o que fazer para não perder. Valores correntes (sem correção pela inflação). Estimativas não são promessa nem previsão.\n",
         "## Resumo para o prefeito e o secretário\n"]
    tot = {a: sum(V[c, a, k] for k, *_ in PROG) for a in ANOS}
    vaga, L = valor_vaga(D, c, se)
    o.append(f"- **O FNDE pagou {mm(tot[2026])} à prefeitura em 2026**, contra {mm(tot[2023])} em 2023. {"A maior parte da alta é o" if V[c,2026,'se'] - V[c,2023,'se'] > .5 * (tot[2026] - tot[2023]) > 0 else "O que mais mudou de regra foi o"} **salário-educação**: de {mm(V[c,2023,'se'])} para {mm(V[c,2026,'se'])}, porque desde 2024 o país divide esse dinheiro só pelo número de matrículas.")
    if perda:
        o.append(f"- **Merenda que não entrou:** pela regra, faltaram cerca de **{mm(sum(perda.values()))}** em " + ", ".join(f"{a} ({fmt(100*R[a][2])}% do esperado)" for a in perda) + ". O motivo não está nos dados; a hipótese principal é saldo parado na conta (ver abaixo).")
    else:
        o.append("- **Merenda:** o que entrou de 2022 a 2026 ficou perto ou acima do esperado pela regra (" + ", ".join(f"{a}: {fmt(100*R[a][2])}%" for a in range(2022, 2027)) + ").")
    o.append(f"- **Cada matrícula nova vale mais do que o Fundeb:** vaga de creche integral soma cerca de **{fmt(sum(L[0][1:]), rs=True)} por ano** (Fundeb, salário-educação e merenda). Cem vagas: cerca de {mm(100*sum(L[0][1:]), 2)}.")
    if pd["falta"]:
        o.append(f"- **PDDE:** {len(pd['falta'])} escolas municipais com mais de 50 alunos não foram encontradas entre as que receberam em 2025 ou 2026. " + (f"Dessas, {sum(bool(s[2]) for s in pd['falta'])} já receberam antes e pararam. " if any(s[2] for s in pd["falta"]) else "") + "É lista **a conferir**, não confirmação de perda.")
    o.append("- **Prazo:** o saldo da conta da merenda é medido em **31 de dezembro**.\n")

    o += ["## Quanto entrou por programa\n", f"{ctx} Pagamentos do FNDE à prefeitura" + (" e ao fundo municipal de educação" if c == 2706307 else "") + f", em reais correntes. Fonte: {FONTE_LIB}. \"—\" = nenhum pagamento encontrado.\n"]
    o.append(tab(["Programa"] + [str(a) for a in ANOS], [[n] + [rs(V[c, a, k]) for a in ANOS] for k, n, _ in PROG if any(V[c, a, k] for a in ANOS)] + [["**Soma**"] + [f"**{rs(tot[a])}**" for a in ANOS]]))
    o.append("- O PDDE não entra aqui: vai direto aos conselhos escolares (seção própria).")
    if V[c, 2023, "eti"]:
        o.append(f"- **Escola em Tempo Integral** pagou em 2023 e 2024 ({mm(V[c,2023,'eti']+V[c,2024,'eti'], 2)} no total) e **não teve pagamento encontrado em 2025 e 2026**. É dinheiro para criar vagas, não para mantê-las: depois disso, a vaga integral se sustenta com o Fundeb e a merenda.")
    if V[c, 2025, "novas"]:
        o.append(f"- **Novas turmas de educação infantil:** {mm(V[c,2025,'novas'])} em 2025. O programa custeia a turma nova até ela contar no Fundeb; não se repete por si.")
    elif not any(V[c, a, "novas"] for a in ANOS):
        o.append("- **Novas turmas de educação infantil:** nenhum pagamento de 2019 a 2026. O programa custeia a turma ou unidade nova até ela contar no Fundeb. Se a rede abriu creche ou pré-escola nesse período, vale verificar no Simec se havia direito ao pedido.")
    if c == 2706307:
        o.append("- Em 2024 o salário-educação passou a ser pago ao CNPJ da Secretaria Municipal de Educação; a tabela soma os dois.")
    o.append("")

    o += ["## Merenda: esperado pela regra e recebido\n",
          f"{ctx} Esperado = matrículas do Censo do ano anterior × valor por aluno e dia × 200 dias letivos. Recebido = pagamentos do FNDE nas mesmas etapas, mais os de alunos indígenas e quilombolas, que têm linha própria e valor maior. Cálculo próprio.\n"]
    o.append(tab(["Ano", "Esperado", "Recebido", "Recebido ÷ esperado"], [[str(a), rs(R[a][0]), rs(R[a][1]), f"{fmt(100*R[a][2])}%"] for a in range(2020, 2027)]))
    o.append("- Diferença de até uns 10% é normal (parcelas extras em 2020 e 2021, arredondamento, matrículas corrigidas). A mediana dos municípios de Alagoas ficou entre 97% e 100% de 2022 a 2026.")
    if perda:
        o += ["", f"### Onde faltou\n", f"{ctx} Anos com menos de 90% do esperado. Parcelas = quantas foram pagas; o normal é de 8 a 10 por ano.\n"]
        o.append(tab(["Ano", "Etapa", "Esperado", "Recebido", "Parcelas pagas"], [[str(a), n, rs(esperado(D, c, a)[k]), rs(E[c, a, k]), str(len(P[c, a, k])) if P[c, a, k] else "nenhuma"] for a in perda for k, n in ETAPAS]))
    o.append(REGRA_SALDO)
    if perda:
        o.append(f"- **O padrão em {nome} é compatível com essa regra** (o corte pega primeiro o ensino fundamental), **mas a causa não está confirmada**. Prestação de contas ou cadastro do conselho de alimentação pendente também suspendem parcelas. Quem responde é a Secretaria (extrato de 31/12 de cada ano) ou o FNDE.")
        o.append("- **Não tratar o valor como dinheiro a recuperar:** se foi desconto por saldo, a regra não prevê devolução. O ganho está em não repetir.")
    o += ["", f"**Valor por aluno e dia letivo, 2026:** creche e tempo integral R$ 1,57; pré-escola R$ 0,82; ensino fundamental e EJA R$ 0,57. De 2023 a 2025: R$ 1,37, R$ 0,72, R$ 0,50 e R$ 0,41 (EJA).\n"]

    o += ["## Salário-educação: a receita que mais cresceu\n",
          f"{ctx} Quota paga pelo FNDE dividida pelas matrículas do Censo do ano anterior.\n",
          tab(["Ano", "Valor", "Por matrícula"], [[str(a), rs(V[c, a, "se"]), rs(se_mat(D, c, a))] for a in range(2021, 2027)]),
          "- **Por que subiu:** o Supremo Tribunal Federal decidiu (ADPF 188) que a quota de estados e municípios é dividida só pelo número de matrículas, sem levar em conta onde o tributo foi arrecadado, com efeito desde 2024. Alagoas ganhou.",
          f"- **Cada matrícula a mais acrescenta cerca de {fmt(se, rs=True)} por ano**; cada matrícula perdida tira o mesmo valor. Não há diferença entre etapas nem entre parcial e integral.",
          "- **Uso:** é para manutenção e desenvolvimento do ensino e **não pode pagar pessoal** (Lei 9.766/1998). Serve para material, transporte, reforma e equipamento.",
          "- Pergunta útil à Secretaria: em que foi aplicado o aumento desde 2024?\n"]

    o += ["## Quanto vale cada matrícula, somando tudo\n", f"{ctx} Valores de 2026. Fundeb: valor por matrícula em Alagoas com a complementação VAAF. Salário-educação: média do município. Merenda: 200 dias. **Estimativa, não promessa.**\n", vaga,
          "- Os arquivos de receita por desempenho contam só o Fundeb; **aqui o total é maior** porque entram o salário-educação e a merenda.",
          "- É receita, não sobra: a vaga custa equipe, comida e espaço, e o valor da merenda federal cobre só parte da refeição.",
          "- A matrícula registrada no Censo de um ano rende no ano seguinte.\n"]

    rr, t = D["transp"][c]
    ref = [V[x, 2026, "pnate"] / D["transp"][x][1] for x in D["nome"] if D["transp"].get(x, (0, 0))[1] and V[x, 2026, "pnate"]]
    o += ["## Transporte escolar (PNATE)\n",
          f"{ctx} O PNATE paga por aluno da **zona rural** que usa transporte público, conforme o Censo do ano anterior. Alunos rurais das redes municipal e estadual no município, em 2025: {fmt(rr)}; com transporte público, até {fmt(t)} (aproximação por escola).\n",
          f"- Recebido em 2026: {rs(V[c,2026,'pnate'])}, ou R$ {fmt(V[c,2026,'pnate']/t)} por aluno rural transportado; mediana dos municípios de Alagoas: R$ {fmt(st.median(ref))}. O valor por aluno varia com a área e a distância, então a comparação é só um sinal."]
    if c == 2704302:
        o.append("- A rede é urbana, mas o valor é menor do que o número de alunos rurais transportados sugere: vale conferir com o FNDE se há saldo, pendência ou se os alunos rurais da rede estadual são atendidos por outro repasse.")
    if c == 2705507:
        o.append(f"- **Queda em 2023 e 2024:** de {rs(V[c,2022,'pnate'])} em 2022 para {rs(V[c,2023,'pnate'])} e {rs(V[c,2024,'pnate'])}. Em 2023 só houve pagamento em dezembro. O PNATE também desconta saldo parado; causa não confirmada.")
    if c == 2706307:
        o.append(f"- **Março de 2025:** entraram {rs(D['pnate_mes'][c,2025,3])}, contra {rs(D['pnate_mes'][c,2025,8])} em agosto e {rs(D['pnate_mes'][c,2024,4])} na primeira parcela de 2024: cerca de {rs(D['pnate_mes'][c,2025,8]-D['pnate_mes'][c,2025,3])} a menos. Perguntar à Secretaria se foi desconto por saldo. O Portal da Transparência mostra um total maior para o ano; a diferença não foi explicada.")
    o.append("- Quem registra a residência rural e o transporte é a escola, no Censo: registro errado reduz o repasse.\n")

    an = pd["anual"]
    o += ["## PDDE: dinheiro direto na escola\n", f"{ctx} Pago ao conselho de cada escola, não à prefeitura. Fonte: Portal da Transparência, linhas da rede municipal, sem entidades de educação especial. 2026 até novembro.\n",
          tab(["Ano", "Total", "Conselhos que receberam", "Receberam o PDDE Básico", "Valor do Básico"], [[str(a), rs(num(an[a]["v"])), an[a]["n"], an[a]["b"] if num(an[a]["b"]) else "—", rs(num(an[a]["vb"]))] for a in ANOS if a in an])]
    med = num(an[2026]["v"]) / num(an[2026]["n"])
    o.append(f"- O Censo 2025 tem {pd['grandes']} escolas municipais com mais de 50 alunos, que precisam de conselho próprio para receber. Em 2026 receberam {an[2026]['n']}, em média {rs(round(med, -2))} por escola.")
    o.append("- **Básico** é o recurso regular; os outros (Educação Conectada, sala de recursos, Escola e Comunidade, anos finais) dependem de adesão ou seleção.")
    if pd["falta"]:
        o += ["", f"### Escolas municipais cujo nome não aparece nos pagamentos do PDDE de 2025 e 2026 (comparação de nomes, a conferir)\n", f"{ctx} Comparação do nome do conselho escolar com o nome da escola. **Pode haver erro de nome**, conselho que atende mais de uma escola ou escola nova. Matrículas do Censo 2025. Não é a conta das escolas com pendência no PDDE: essa vem do PDDE Info do FNDE, escola por escola, e está na ficha do município, na seção do PDDE. Para dizer quantas escolas deixaram de receber por pendência e quanto não entrou, vale a ficha.\n"]
        o.append(tab(["Escola", "Matrículas", "Último ano com PDDE (desde 2019)", "Média por ano em que recebeu"], [[s[0], fmt(s[1]), s[2] or "nenhum encontrado", rs(s[3])] for s in sorted(pd["falta"], key=lambda s: (-int(s[2] or 0), -s[1]))]))
        par = [s for s in pd["falta"] if s[2]]
        if par:
            o.append(f"- **{len(par)} já receberam e pararam**: começar por elas, porque o conselho existe e o problema costuma ser de cadastro ou prestação de contas (hipótese). As outras podem ser unidades novas, ainda sem conselho.")
        if pd["sem_par"]:
            o.append("- Conselhos que receberam e não foram ligados a nenhuma escola (podem ser de alguma da lista): " + "; ".join(pd["sem_par"]) + ".")
        o.append("- O que verificar em cada uma: existe conselho com CNPJ ativo, o cadastro no FNDE está atualizado, a prestação de contas anterior foi entregue.")
    else:
        o.append("- Todas as escolas municipais com mais de 50 alunos foram ligadas a um conselho que recebeu em 2025 ou 2026.")
    o.append("")

    o += ["## O que fazer e quando\n", tab(["Quando", "Ação", "Receita que protege"], CALENDARIO),
          "## O que perguntar à Secretaria\n",
          "1. Qual era o saldo da conta da merenda em 31/12 de 2021 a 2025, e qual é hoje?",
          "2. O FNDE comunicou algum desconto ou suspensão? Há prestação de contas pendente?",
          "3. Em que foi aplicado o salário-educação recebido desde 2024?",
          "4. Quais escolas estão com o conselho escolar irregular?\n",
          "## Limites\n",
          "- Os dados mostram o pagamento, **não o motivo** de uma parcela não vir, nem o saldo da conta.",
          "- O esperado da merenda usa a matrícula total do Censo; o cálculo oficial paga valor maior a aluno indígena e quilombola e um adicional para o atendimento especializado, que não entraram na conta.",
          "- O Portal da Transparência traz o salário-educação incompleto em 2025 e 2026; por isso os valores das prefeituras vêm da consulta do FNDE.",
          "- Valores correntes: comparar anos distantes exige corrigir a inflação.\n", FONTES]
    gravar(saida, o)
    print(nome, {a: round(R[a][2], 2) for a in R}, "PDDE falta", len(pd["falta"]), "sem par", pd["sem_par"], "casadas", len(pd["us"]), "/", len(pd["S"]))


def gravar(saida, o):
    t = milhao(re.sub(r"\n{3,}", "\n\n", "\n".join(o)))
    open(saida, "w", encoding="utf-8").write(t.rstrip() + "\n")


def estado(saida):
    D = carregar()
    V, N = D["V"], D["nome"]
    UF = 2700000
    U = {(r["i"], int(r["a"])): num(r["v"]) for r in q("select indicador i, ano_referencia a, valor v from observatorio.contexto_uf where local='AL' and indicador='matriculas_basica_estadual'")}
    ctx = "Contexto: Alagoas."
    S = lambda a, k: sum(V[c, a, k] for c in N)
    baixo = {a: sorted(((razao(D, c, a), c) for c in N if razao(D, c, a)[2] < .8), key=lambda x: x[0][2]) for a in range(2022, 2027)}
    falta = {a: sum(max(0, r[0] - r[1]) for r in (razao(D, c, a) for c in N) if r[2] < .9) for a in range(2022, 2027)}
    o = ["# Alagoas: repasses do FNDE (merenda, salário-educação, transporte, PDDE), Seduc e 102 municípios\n",
         "Contexto: Alagoas, rede estadual (Seduc) e redes dos 102 municípios, de 2019 a 2026. Dinheiro federal da educação que vem **além do Fundeb**. Valores correntes, sem correção pela inflação. Estimativas não são promessa nem previsão.\n",
         "## Resumo para o governo e a Seduc\n",
         f"- **Salário-educação da Seduc:** {mm(V[UF,2023,'se'])} em 2023 e {mm(V[UF,2026,'se'])} em 2026. As prefeituras somadas foram de {mm(S(2023,'se'))} para {mm(S(2026,'se'))}. Desde 2024 a divisão nacional é só por matrícula.",
         f"- **Merenda da Seduc em 2022:** entraram {mm(V[UF,2022,'merenda'])}, contra {mm(V[UF,2021,'merenda'])} em 2021 e {mm(V[UF,2023,'merenda'])} em 2023. São perto de 20 milhões a menos. **Causa não confirmada.**",
         f"- **Municípios com menos de 80% da merenda esperada:** " + ", ".join(f"{len(baixo[a])} em {a}" for a in baixo) + ".",
         f"- **Cada matrícula nova na rede estadual vale cerca de {fmt(V[UF,2026,'se']/U['matriculas_basica_estadual',2025], rs=True)} por ano só de salário-educação**, além do Fundeb e da merenda. A rede estadual tinha {fmt(U['matriculas_basica_estadual',2025])} matrículas em 2025, contra {fmt(U['matriculas_basica_estadual',2024])} em 2024.",
         "- **Prazo:** o saldo da conta da merenda é medido em **31 de dezembro**.\n",
         "## Seduc: quanto entrou\n", f"{ctx} Pagamentos do FNDE à Secretaria de Estado da Educação, em reais correntes. Fonte: {FONTE_LIB}. \"—\" = nenhum pagamento encontrado.\n",
         tab(["Programa"] + [str(a) for a in ANOS], [[n] + [rs(V[UF, a, k]) for a in ANOS] for k, n, _ in PROG if any(V[UF, a, k] for a in ANOS)]),
         "- Em 2022 a Seduc também recebeu 83,2 milhões do programa emergencial de conectividade (Lei 14.172/2021), que não se repetiu.",
         "- O transporte do aluno estadual é pago às prefeituras que o atendem; por isso não aparece na Seduc.", REGRA_SALDO,
         "- A queda da Seduc em 2022 é compatível com essa regra, depois de dois anos de escolas fechadas, mas só o extrato da conta em 31/12/2021 ou o FNDE confirmam.\n",
         "## Os 102 municípios somados\n", f"{ctx} Pagamentos do FNDE às prefeituras e aos fundos municipais de educação, em reais correntes.\n",
         tab(["Programa"] + [str(a) for a in ANOS], [[n] + [rs(S(a, k)) for a in ANOS] for k, n, _ in PROG]),
         "- Obras e equipamentos variam conforme a seleção de projetos e o andamento da obra: não são receita regular.\n",
         "## Merenda: municípios que receberam menos do que o esperado\n",
         f"{ctx} Redes municipais com menos de 80% do valor calculado (matrículas do Censo do ano anterior × valor por dia × 200 dias). Ordem do menor para o maior percentual. **Sinal para verificar, não prova de falha**: matrícula corrigida ou mudança de rede também produz diferença.\n",
         tab(["Ano", "Município", "Esperado", "Recebido", "Recebido ÷ esperado"], [[str(a), N[c], rs(r[0]), rs(r[1]), f"{fmt(100*r[2])}%"] for a in baixo for r, c in baixo[a]]),
         f"- Soma do que faltou nas redes abaixo de 90% do esperado: " + "; ".join(f"{a}: {mm(falta[a])}" for a in falta) + ".",
         "- O apoio da Seduc ou da associação dos municípios que mais rende aqui é simples: aviso em outubro sobre o saldo da conta e acompanhamento das parcelas.\n",
         "## PDDE por rede\n", f"{ctx} Pago aos conselhos escolares. Fonte: Portal da Transparência; a linha sem município é da rede estadual (conferido pelos nomes das escolas). 2026 até novembro.\n"]
    pr = {(int(r["a"]), r["r"]): r for r in q("select ano a, case when coalesce(municipio,'')='' then 'E' else 'M' end r, count(distinct favorecido) n, sum(valor) v from staging.fnde_repasse where escopo='AL' and acao='0515' and nome_favorecido !~* 'pestalozzi|apae|amigos|excepciona' group by 1,2")}
    o += [tab(["Ano", "Rede estadual: conselhos", "Rede estadual: valor", "Redes municipais: conselhos", "Redes municipais: valor"], [[str(a), pr[a, "E"]["n"], rs(num(pr[a, "E"]["v"])), fmt(num(pr[a, "M"]["n"])), rs(num(pr[a, "M"]["v"]))] for a in ANOS]),
          "- A rede estadual tinha 312 escolas com mais de 50 alunos no Censo 2025. Comparar com a coluna de conselhos: a diferença é o que a Seduc pode regularizar (conferir caso a caso).",
          "- Em 2024 parte dos pagamentos a escolas estaduais aparece com o município preenchido, o que aumenta o número da coluna municipal naquele ano.\n",
          "## Salário-educação e merenda por município\n", f"{ctx} Redes municipais, em ordem alfabética. Valores correntes. Percentual da merenda = recebido ÷ esperado.\n",
          tab(["Município", "Salário-educação 2023", "Salário-educação 2026", "Por matrícula 2026", "Merenda 2026", "Merenda 2026, % do esperado", "PNATE 2026"],
              [[N[c], rs(V[c, 2023, "se"]), rs(V[c, 2026, "se"]), rs(se_mat(D, c, 2026)), rs(V[c, 2026, "merenda"]), f"{fmt(100*razao(D, c, 2026)[2])}%", rs(V[c, 2026, "pnate"])] for c in sorted(N, key=lambda c: unicodedata.normalize("NFD", N[c]).encode("ascii", "ignore"))]),
          "## O que fazer e quando\n", tab(["Quando", "Ação", "Receita que protege"], CALENDARIO),
          "## Limites\n", "- Os dados mostram o pagamento, **não o motivo** de uma parcela não vir, nem o saldo da conta.",
          "- O esperado da merenda foi calculado só para as redes municipais; na Seduc, o ensino médio integral tem valor próprio e não foi simulado.",
          "- O Portal da Transparência traz o salário-educação incompleto em 2025 e 2026; por isso os valores vêm da consulta do FNDE.\n", FONTES]
    gravar(saida, o)
    print("falta", {a: round(falta[a] / 1e6, 2) for a in falta})
    for a in baixo: print(a, [(N[c], round(r[2], 2)) for r, c in baixo[a]])
    print("SE/mat fora da faixa:", [(N[c], round(se_mat(D, c, 2026))) for c in N if not 550 < (se_mat(D, c, 2026) or 0) < 750])


if __name__ == "__main__":
    if sys.argv[1] == "municipio":
        municipio(int(sys.argv[2]), sys.argv[3], sys.argv[4])
    else:
        estado(sys.argv[2])
