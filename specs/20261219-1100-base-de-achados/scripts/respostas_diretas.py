#!/usr/bin/env python3
"""Gera <prefixo>-respostas-diretas.md: as perguntas mais comuns do gestor respondidas em frases, com o número e a ressalva.

Uso (da raiz): python3 specs/20261219-1100-base-de-achados/scripts/respostas_diretas.py
Por que existe: a busca do parceiro acha frases, não tabelas. "Quais as 5 melhores escolas?" trazia blocos de escolas soltas, e não
o ranking. Nada é calculado de novo no banco: tudo sai das tabelas já conferidas dos arquivos de rankings, série histórica e coortes.
Rodar de novo sempre que esses arquivos mudarem.
"""
import re
from pathlib import Path

G = Path(__file__).resolve().parents[3] / "conhecimento" / "gestor"
REDES = [("maceio", "2704302-maceio", "Maceió", "2704302"), ("murici", "2705507-murici", "Murici", "2705507"), ("palmeira", "2706307-palmeira-dos-indios", "Palmeira dos Índios", "2706307")]
CONF = "**Atenção: os resultados de 2025 de Murici mudaram de forma abrupta e estão em confirmação;** não servem para elogiar, comparar nem projetar."


def f(s):
    return float(s.replace("−", "-").replace("+", "").replace(",", ".").rstrip("%"))


def br(x, sinal=False):
    return (("+" if x > 0 else "−" if x < 0 else "") if sinal else "") + f"{abs(x) if sinal else x:.1f}".replace(".", ",")


def secoes(txt, padrao):
    """Linhas de tabela das seções cujo título casa com o padrão."""
    out, dentro = [], False
    for ln in txt.split("\n"):
        if ln.startswith("#"):
            dentro = bool(re.search(padrao, ln))
        elif dentro and ln.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", ln):
            out.append([c.strip() for c in ln.strip("|").split("|")])
    return out


def ranking(txt, etapa, quem):
    vistos, esc = set(), []
    for c in secoes(txt, rf"^### Ranking do Ideb 2025, {etapa}"):
        if c[0].isdigit() and c[1] not in vistos:
            vistos.add(c[1])
            esc.append({"nome": re.sub(r" \(\d+\)$", "", c[1]), "local": c[2], "ideb": f(c[3]), "var": f(c[5]) if re.match(r"^[+−-]?\d", c[5]) else None})
    m = re.search(rf"^### Ranking do Ideb 2025, {etapa}.*de (\d+)$", txt, re.M)
    assert not esc or len(esc) == int(m[1]), (etapa, len(esc), m and m[1])
    return esc


def lista(es, var=False):
    return "; ".join(f"{e['nome']} ({e['local']}), {br(e['var'], True) + (' pontos' if abs(e['var']) >= 2 else ' ponto') if var else 'Ideb ' + br(e['ideb'])}" for e in es)


def corte(es, n, chave, desc):
    """Os n primeiros mais os empatados com o último, para não cortar empate."""
    o = sorted(es, key=lambda e: (-e[chave] if desc else e[chave], e["nome"]))
    return o if len(o) <= n else [e for e in o if (e[chave] >= o[n - 1][chave] if desc else e[chave] <= o[n - 1][chave])]


def por_etapa(txt, etapa, rede, conf, local):
    es = ranking(txt, etapa, rede)
    if not es:
        return []
    n, ids = len(es), sorted(e["ideb"] for e in es)
    med = (ids[(n - 1) // 2] + ids[n // 2]) / 2
    aviso = f"\n- {CONF}" if conf else ""
    r = [f"## Melhores e piores escolas em {etapa} ({rede}, Ideb 2025)", ""]
    if n <= 10:
        r += [f"Só {n} escolas da {rede} têm Ideb divulgado em {etapa} em 2025. **Com tão poucas, não há ranking confiável.** Em ordem de nota: {lista(corte(es, n, 'ideb', True))}.{aviso}", ""]
    else:
        a, b = corte(es, 5, "ideb", True), corte(es, 5, "ideb", False)
        r += [f"São {n} escolas com Ideb divulgado, de {br(ids[0])} a {br(ids[-1])}, com nota do meio (mediana) {br(med)}.", "",
              f"- **As melhores notas, da maior para a menor:** {lista(a)}.", f"- **As piores notas (as mais baixas), da menor para a maior:** {lista(b)}.",
              "- Empates na última posição aparecem todos. Nota mais alta não quer dizer melhor ensino sozinha: escola pequena oscila, e o contexto dos alunos pesa. Lista completa no arquivo de rankings."]
        ordem = sorted((e["ideb"] for e in es), reverse=True)
        if ordem[0] - ordem[1] >= 1:
            r += [f"- **A primeira está {br(ordem[0] - ordem[1])} ponto à frente da segunda.** Diferença desse tamanho deve ser conferida com o Inep antes de virar exemplo."]
        r += [""]
    v = [e for e in es if e["var"] is not None]
    if len(v) > 10:
        r += [f"## Escolas que mais subiram e mais caíram em {etapa} ({rede}, Ideb de 2023 para 2025)", "",
              f"Entre {len(v)} escolas com nota nos dois anos, {sum(e['var'] > 0 for e in v)} subiram, {sum(e['var'] < 0 for e in v)} caíram e {sum(e['var'] == 0 for e in v)} ficaram iguais.", "",
              f"- **Maiores altas:** {lista(corte([e for e in v if e['var'] > 0], 5, 'var', True), True)}.", f"- **Maiores quedas:** {lista(corte([e for e in v if e['var'] < 0], 5, 'var', False), True)}.",
              "- **Os dados não dizem por que uma escola subiu ou caiu.** Só a Secretaria e a escola podem responder: mudou o diretor, a equipe, o número de alunos avaliados, a frequência na prova?", ""]
    return r


def serie(txt, etapa, rede="Municipal"):
    t = secoes(txt, rf"^### Ideb, {etapa}")
    if not t:
        return None
    return {c[0]: dict(zip(t[0][1:], c[1:])) for c in t[1:]}


def copia(pasta, arq, padrao, obrigatorio=True):
    """Copia a linha do arquivo original que casa com o padrão. Nada é redigitado: se o original mudar de texto, o script para."""
    achados = [ln for ln in (G / pasta / arq).read_text(encoding="utf-8").split("\n") if re.search(padrao, ln) and not ln.startswith("|")]
    if len(achados) != 1 and (obrigatorio or achados):
        raise SystemExit(f"{arq}: esperava 1 linha com {padrao!r}, achei {len(achados)}")
    return re.sub(r"^(\d+\.|-) ", "- ", achados[0]) if achados else None


def infra(pasta, pre, nome):
    """Escolas com sala livre para tempo integral, acessibilidade e falta grave, tirado do arquivo de infraestrutura."""
    arq = f"{pre}-infraestrutura-acessibilidade.md"; txt = (G / pasta / arq).read_text(encoding="utf-8")
    R = [f"## Quais escolas de {nome} podem virar tempo integral sem construir sala?", "", copia(pasta, arq, r"^- \*\*(Espaço para tempo integral|Tempo integral:)"), ""]
    t = [c for c in secoes(txt, r"^## Quais escolas já têm salas") if c[0] != "Escola" and len(c) == 8]
    if t:
        R += ["As maiores: " + "; ".join(f"{c[0]}, {c[1]} alunos em tempo parcial, {c[2]} turmas e {c[3]} salas, +{c[7]} por ano" for c in t[:6]) + ".", "",
              "**É um primeiro filtro pelo Censo:** conferir as salas no local, a cozinha, a equipe e o custo antes de decidir.", ""]
    R += [f"## Como está a infraestrutura e a acessibilidade das escolas de {nome}? Quais atender primeiro?", "", *[copia(pasta, arq, p) for p in (r"^- \*\*Acessibilidade:", r"^- \*\*Calor:", r"^- \*\*Falta grave")], ""]
    p = [c for c in secoes(txt, r"^## Quais escolas atender primeiro") if c[0] != "Escola" and len(c) == 4]
    R += ["Primeiras da lista, por critério nosso: " + "; ".join(f"{c[0]}, falta {c[3].replace(';', ',')}" for c in p[:5]) + ".", "- O dado é declarado pela escola: conferir no local.", ""]
    return R


def gastos(pasta, pre, nome):
    """Mínimos legais, custo da creche e precatórios, tirado do arquivo de gastos."""
    arq = f"{pre}-gastos-educacao.md"; c = lambda p, ob=True: copia(pasta, arq, p, ob)
    R = [f"## A {nome if pasta == 'alagoas' else 'rede de ' + nome} cumpre os 25% de ensino e os 70% do Fundeb em salários?", "", c(r"^- \*\*Mínimos legais em 2025"), "- É o que a administração declarou ao Siope, não um parecer do Tribunal de Contas.", ""]
    if pasta != "alagoas":
        R += [f"## Quanto custa uma vaga de creche em {nome}? Ela se paga?", "", c(r"^- \*\*Creche(:|: não dá)"), *[x for x in (c(p, False) for p in (r"^- \*\*O gasto médio mistura", r"^- \*\*O que se sabe é a receita", r"^- \*\*Fica fora da conta")) if x], ""]
    if pasta == "maceio":
        R += ["## Maceió lança o salário dos professores em administração?", "", "**A maior parte, não:** em 2024, 335,2 milhões da folha estavam em ensino fundamental e 72,4 milhões em administração geral.", "", c(r"^- \*\*Creche e pré-escola:"), c(r"^- \*\*O que não se sabe:\*\* 39,7"), ""]
    return R + [f"## {nome[0].upper() + nome[1:]} recebeu precatório do Fundef?", "", c(r"^- \*\*Precatório do Fundef"), *[x for x in [c(r"^- \*\*Explicação provável para o pico", False)] if x], ""]


def dinheiro(pasta, pre, nome, rk):
    """Perguntas de receita e estrutura em que a frase certa existia na base, mas a busca não a trazia (rodada 2)."""
    R, v, rec = [], f"{pre}-participacao-saeb-vaar.md", f"{pre}-receita-por-desempenho.md"
    R += [f"## Como evoluiu o percentual de alunos no nível adequado em {nome}", "", "Nível adequado é medido pela nota da prova do Saeb. **Não é o Ideb.**", "", copia(pasta, rec, r"Conjunto da rede \(oficial do Inep"), ""]
    R += [f"## Participação de {nome} no Saeb de 2025 só no 5º ou só no 9º ano", "", "**Não está publicada por série.** Só existe a taxa do 5º e do 9º ano juntos; não use essa taxa como se fosse a de uma série.", "", copia(pasta, v, r"\*\*A participação oficial é uma só por rede"), ""]
    f = f"{pre}-financiamento-retrospectiva-perspectivas.md"
    R += [f"## Quanto {nome} pode aumentar de receita para a educação? O que ganhou e perdeu? E se perder alunos?", "", "São estimativas por frente, **não um total garantido**. A tabela de cenários (manter, melhorar, piorar) está no arquivo de financiamento, retrospectiva e perspectivas.", "",
          *[copia(pasta, f, p) for p in (r"^- \*\*Maior efeito recente", r"^- \*\*VAAR:\*\* .*(estimativa para 2027|receita nova)", r"^- \*\*ICMS educacional:\*\* cerca de", r"^- \*\*Maior perspectiva", r"^- \*\*Obrigação nova", r"^- \*\*Risco se perder alunos")], ""]
    m = copia(pasta, v, r"Mesmo cumprindo a condicionalidade III", False)
    if m:
        R += [f"## {nome} perdeu dinheiro em 2026 por causa da condicionalidade III?", "", "**Não dá para dizer que perdeu por isso.**", "", m, ""]
    m = copia(pasta, f"{pre}-repasses-fnde.md", r"\*\*Merenda que não entrou:\*\*", False)
    if m:
        R += [f"## Quanto {nome} deixou de receber de merenda (FNDE)", "", m, "- Merenda (FNDE) e VAAR (Fundeb) são dinheiros diferentes: o que não veio de um não se soma nem se explica pelo outro.", ""]
    d = [c for c in secoes((G / pasta / rec).read_text(encoding="utf-8"), r"^### Degraus de acesso") if c[4].replace(".", "").isdigit()]
    if d:
        d.sort(key=lambda c: int(c[4].replace(".", "")))
        R += [f"## Degrau mais perto no índice de educação do ICMS (IQEAL) em {nome}", "", "O índice dá nota por faixa; o degrau mais perto é o que pede menos matrículas:", "",
              *[f"- {c[0]}: hoje {c[1]}, próxima faixa {c[3]}. Faltam cerca de {c[4]} matrículas; ganho estimado de {c[5].lstrip('+')} por ano no ICMS." for c in d], "- O ganho no ICMS é pequeno; o dinheiro maior da vaga nova vem do Fundeb.", ""]
    R += [f"## A desigualdade de renda (Gini) de {nome} mudou de 2010 para 2022?", "", "**Não dá para saber: os dois números não são comparáveis.**", "", copia(pasta, f"{pre}-gestao-desigualdade.md", r"\*\*Gini de 2022, estimativa própria"), ""]
    m = re.search(r"\*\*Unidades de educação infantil \((\d+)\), alunos por turma \(do maior ao menor\):\*\* (.+)", rk)
    if m:
        R += [f"## Creches e CMEIs de {nome} com mais alunos por turma (Censo 2025)", "", f"Entre {m[1]} unidades só de educação infantil, da maior para a menor turma: " + "; ".join(m[2].rstrip(".").split("; ")[:5]) + ".", ""]
    return R


def main():
    ideb = {}
    for pasta, pre, nome, _ in REDES:
        s = (G / pasta / f"{pre}-serie-historica-e-sintese.md").read_text(encoding="utf-8")
        ideb[nome] = {e: serie(s, e)["Municipal"] for e in ("anos iniciais", "anos finais")}
    tres = ["## Ideb das redes municipais de Maceió, Murici e Palmeira dos Índios lado a lado (2025)", ""]
    for e in ("anos iniciais", "anos finais"):
        tres.append(f"- **{e.capitalize()}:** " + "; ".join(f"{n} {ideb[n][e]['2025']} (era {ideb[n][e]['2023']} em 2023)" for n in ideb) + ".")
    tres += [f"- {CONF} Entre as três, a maior nota sem pendência de confirmação é a de Palmeira dos Índios.", "- São notas das redes municipais inteiras, não de uma escola nem da média simples das escolas.", ""]

    for pasta, pre, nome, cod in REDES:
        murici, rede = nome == "Murici", f"rede municipal de {nome}"
        rk = (G / pasta / f"{pre}-rede-rankings.md").read_text(encoding="utf-8")
        se = (G / pasta / f"{pre}-serie-historica-e-sintese.md").read_text(encoding="utf-8")
        co = (G / pasta / f"{pre}-coortes-equidade-demanda.md").read_text(encoding="utf-8")
        R = [f"# {nome} (AL): respostas diretas às perguntas mais comuns do gestor", "",
             f"Contexto: {nome}/AL (IBGE {cod}), rede municipal, dados até 2025. Cada seção responde a uma pergunta em frases, com o número e a ressalva. O detalhe está nos arquivos de rankings, série histórica, coortes e metas.", ""]
        R += [f"## Ideb da rede municipal de {nome}: quanto é em 2025 e como evoluiu", ""]
        for e in ("anos iniciais", "anos finais"):
            t = serie(se, e); m, es = t["Municipal"], t.get("Estadual", {})
            R.append(f"- **{e.capitalize()}, rede municipal:** {m['2025']} em 2025. Série: {m['2019']} (2019), {m['2021']} (2021), {m['2023']} (2023), {m['2025']} (2025)."
                     + (f" Rede estadual na mesma cidade: {es['2025']} em 2025 ({es['2019']} em 2019)." if es.get("2025", "—") != "—" else ""))
        n6 = {e: f(serie(se, e)["Municipal"]["2025"]) for e in ("anos iniciais", "anos finais")}
        R.append(f"- **O Ideb da rede de {nome} bateu 6 em 2025?** " + "; ".join(f"nos {e}, {'sim' if x >= 6 else 'não'} ({br(x)})" for e, x in n6.items()) + ". É a nota da rede inteira; notas de escolas isoladas não respondem a essa pergunta. Não existe um Ideb único que junte as duas etapas.")
        if murici:
            R.append(f"- {CONF}")
        fr = []
        for e in ("anos iniciais", "anos finais"):
            t = serie(se, e); m, es = t["Municipal"]["2025"], t.get("Estadual", {}).get("2025", "—")
            if es != "—":
                d = f(m) - f(es)
                fr.append(f"em {e}, a municipal está {br(abs(d))} ponto {'acima' if d > 0 else 'abaixo'} da estadual" if abs(d) > .01 else f"em {e}, as duas empatam")
        if fr:
            R.append(f"- **A rede municipal está melhor que a estadual?** Pelo Ideb de 2025, {'; '.join(fr)}. As duas atendem públicos e quantidades de alunos diferentes, então a diferença não mede qualidade de gestão.")
        R += ["- O Ideb junta duas coisas: a nota na prova do Saeb e a aprovação. O quanto veio de cada uma está no arquivo de coortes, equidade e demanda.", ""]
        for e in ("anos iniciais", "anos finais"):
            R += por_etapa(rk, e, rede, murici, "bairro")
        b = [c for c in secoes(rk, r"^### Ideb 2025 por bairro, anos iniciais") if c[1].isdigit()]
        if b:
            g = sorted((c for c in b if int(c[1]) >= 3), key=lambda c: -f(c[2]))
            R += [f"## Bairros de {nome} com melhor e pior desempenho (Ideb 2025, anos iniciais)", ""]
            if len(g) >= 4:
                R += [f"**Só {len(g)} dos {len(b)} bairros têm três ou mais escolas com Ideb;** nos outros, a nota do bairro é a nota de uma ou duas escolas e a comparação é frágil.", "",
                      "- **Entre os bairros com três ou mais escolas, da maior para a menor nota do meio (mediana):** " + "; ".join(f"{c[0]} {c[2]} ({c[1]} escolas)" for c in g) + "."]
                p = [c for c in b if int(c[1]) < 3]
                hi, lo = max(p, key=lambda c: f(c[2])), min(p, key=lambda c: f(c[2]))
                R += [f"- Nos bairros com uma ou duas escolas, a nota vai de {lo[2]} ({lo[0]}) a {hi[2]} ({hi[0]}): leia como situação da escola, não do bairro."]
            else:
                R += [f"Quase nenhum bairro tem três ou mais escolas com Ideb ({len(g)} de {len(b)}). **A nota do bairro é, na prática, a nota de uma ou duas escolas, e não dá para apontar o melhor nem o pior bairro.**"]
            R += ["- Em Maceió, a diferença entre escolas do mesmo bairro é bem maior que a diferença entre bairros (arquivo de agregados por bairro).\n- **Regiões administrativas:** as escolas estão identificadas por bairro, não por região administrativa da prefeitura. Não dá para dizer qual região administrativa tem as melhores escolas sem uma tabela da prefeitura que ligue cada bairro à sua região." if nome == "Maceió" else "- O bairro é o informado pela escola ao Censo.", ""]
        elif murici:
            R += ["## Bairros de Murici: não há análise possível", "", "Só 3 das 29 escolas informam o bairro ao Censo. **Não dá para comparar bairros nem dizer qual tem o melhor desempenho.**", ""]
        v = re.search(r"\*\*Vagas para as metas do PNE 2026–2036\.\*\* (.+)", co)
        ct = (G / pasta / f"{pre}-contexto-demografia-financas.md").read_text(encoding="utf-8")
        cb = {}
        for rot in ("Creche, 0 a 3 anos", "Pré-escola, 4 e 5 anos"):
            ls = [[c.strip() for c in ln.strip("|").split("|")] for ln in ct.split("\n") if ln.startswith(f"| {rot} |")]
            if len(ls) != 1:
                raise SystemExit(f"{pre}: esperava 1 linha de {rot!r}, achei {len(ls)}")
            cb[rot[:3]] = ls[0]
        c, p = cb["Cre"], cb["Pré"]
        n = lambda s: int(s.replace(".", ""))
        fora = [f"{n(x[1]) - n(x[2]):,}".replace(",", ".") for x in (c, p)]
        R += [f"## Quantas crianças pequenas estão fora da creche e da pré-escola em {nome}", "",
              f"- **Fora da creche: cerca de {fora[0]} crianças de 0 a 3 anos** ({c[1]} crianças menos {c[2]} matrículas).",
              f"- **Fora da pré-escola: cerca de {fora[1]} crianças de 4 e 5 anos** ({p[1]} menos {p[2]}). Nessa idade a matrícula é obrigatória.",
              "- É aproximação: matrícula de 2025 e população de 2022. Creche não é obrigatória, então estar fora não quer dizer que a família procurou vaga; a fila não está na base.",
              "- Não confundir com as vagas que faltam para chegar a 60%, que são menos.", ""]
        R += [f"## Qual é a cobertura de creche e de pré-escola em {nome} (2025)", "",
              f"- **Creche: {c[3]}** ({c[2]} matrículas de crianças de até 3 anos para {c[1]} crianças de 0 a 3 no Censo 2022).",
              f"- **Pré-escola: {p[3]}** ({p[2]} matrículas de crianças de 4 e 5 anos para {p[1]} crianças dessa idade).",
              "- Valem para todas as redes juntas e contam só crianças na idade certa. Um número maior aparece quando se dividem todas as matrículas da etapa, com crianças de outra idade; esse não serve para comparar com a meta.",
              "- A matrícula é de 2025 e a população é de 2022: é uma aproximação, não a taxa exata.", ""]
        R += [f"## Quantas vagas de creche e de pré-escola faltam em {nome}, no município inteiro", "", v[1], "",
              "A conta por bairro ou por região, quando existe, é parcial e não deve ser somada nem apresentada como o total da cidade.", ""]
        d = {c[0]: c for c in secoes(se, r"^### Distorção idade-série na rede municipal")}
        R += [f"## Atraso escolar (distorção idade-série) na rede municipal de {nome}", "",
              f"Percentual de alunos dois anos ou mais atrasados, **só na rede municipal**, em 2025: ensino fundamental {d['Ensino fundamental'][3]}; anos iniciais {d['Anos iniciais'][3]}; anos finais {d['Anos finais'][3]}. Em 2023: {d['Ensino fundamental'][1]}, {d['Anos iniciais'][1]} e {d['Anos finais'][1]}."
              + (" O valor de 17,2% que aparece em outros lugares é de **todas as redes da cidade juntas** (municipal, estadual, federal e privada); o da rede municipal é 21,0%." if nome == "Maceió" else "") + (f" {CONF}" if murici else ""), ""]
        R += dinheiro(pasta, pre, nome, rk) + gastos(pasta, pre, nome) + infra(pasta, pre, nome)
        R += tres
        (G / pasta / f"{pre}-respostas-diretas.md").write_text("\n".join(R).rstrip() + "\n", encoding="utf-8")

    rk = (G / "alagoas" / "AL-seduc-rede-estadual-rankings.md").read_text(encoding="utf-8")
    se = (G / "alagoas" / "AL-seduc-serie-historica-e-sintese.md").read_text(encoding="utf-8")
    R = ["# Alagoas, rede estadual (Seduc): respostas diretas às perguntas mais comuns do gestor", "",
         "Contexto: Alagoas, rede estadual de ensino (Seduc), dados até 2025. Cada seção responde a uma pergunta em frases, com o número e a ressalva. O detalhe está nos arquivos de rankings, série histórica e coortes da rede estadual.", "",
         "## Ideb da rede estadual de Alagoas: quanto é em 2025 e como evoluiu", ""]
    for e in ("ensino médio", "anos finais", "anos iniciais"):
        t = serie(se, e); m = t["Estadual"]
        R.append(f"- **{e.capitalize()}, rede estadual inteira:** {m['2025']} em 2025. Série: {m['2015']} (2015), {m['2019']} (2019), {m['2021']} (2021), {m['2023']} (2023), {m['2025']} (2025). Rede privada de Alagoas em 2025: {t['Privada']['2025']}.")
    R += ["- São as notas da rede inteira, não de uma escola. O quanto veio da prova e o quanto veio da aprovação está no arquivo de coortes, equidade e demanda.", ""]
    for e in ("ensino médio", "anos finais", "anos iniciais"):
        R += por_etapa(rk, e, "rede estadual de Alagoas", False, "município")
    por = {}
    for x in ranking(rk, "ensino médio", ""):
        por.setdefault(x["local"], []).append(x["ideb"])
    g = sorted(((sum(v) / len(v), k, len(v)) for k, v in por.items() if len(v) >= 3), reverse=True)
    R += ["## Municípios em que o ensino médio estadual vai melhor e pior (Ideb 2025)", "",
          f"Média simples do Ideb das escolas estaduais, só nos {len(g)} municípios com três ou mais escolas com nota no ensino médio.", "",
          "- **Maiores médias:** " + "; ".join(f"{k} {br(m)} ({n} escolas)" for m, k, n in g[:5]) + ".", "- **Menores médias:** " + "; ".join(f"{k} {br(m)} ({n} escolas)" for m, k, n in g[::-1][:5]) + ".",
          "- Grupos pequenos oscilam, e a média das escolas não é o Ideb oficial do município. Os outros municípios têm uma ou duas escolas: leia como situação da escola.", ""]
    R += ["## O ensino médio estadual melhorou por aprendizagem ou por aprovação?", "", copia("alagoas", "AL-seduc-sintese-integrada.md", r"^3\. .*sobretudo de fluxo"), "",
          "## Alagoas vai receber mais ou menos VAAR em 2027?", "", "**A estimativa é de menos no total, mesmo com mais municípios recebendo.**", "", copia("alagoas", "AL-participacao-saeb-vaar.md", r"^- \*\*VAAR de 2027:"),
          copia("alagoas", "AL-receita-por-desempenho.md", r"^- \*\*VAAR:\*\* 19 municípios"), ""]
    R += tres
    R += [""] + [x.replace("de rede estadual", "da rede estadual") if x else x for x in gastos("alagoas", "AL-seduc", "rede estadual de Alagoas") + infra("alagoas", "AL-seduc", "rede estadual de Alagoas")]
    (G / "alagoas" / "AL-seduc-respostas-diretas.md").write_text("\n".join(R).rstrip() + "\n", encoding="utf-8")


main()
