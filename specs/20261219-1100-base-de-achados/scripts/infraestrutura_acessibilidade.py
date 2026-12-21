#!/usr/bin/env python3
"""Infraestrutura, acessibilidade e espaço para tempo integral, escola a escola (Censo Escolar 2025). Só leitura.

Uso: infraestrutura_acessibilidade.py municipio IBGE "Nome" SAIDA.md | estado SAIDA.md
"Tem espaço" = turmas de creche ao ensino médio (sem EJA) <= salas utilizadas. Conferência: em Maceió, Palmeira e Estado, a mediana é de
1 turma por sala (ou menos) nas escolas de tempo integral e de 1,2 a 2 nas de tempo parcial.
"Sinal firme" = em pelo menos 2 dos 3 Censos anteriores (2022 a 2024) as salas informadas já bastavam para as turmas de 2025; pega saltos de preenchimento (10 para 60 salas).
"""
import re, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import financiamento_retro_perspectiva as fr
from financiamento_potencial import fmt, q
from financiamento_retro_perspectiva import PV, VALM, VMIN, m, tab

G = lambda *c: "+".join(f"coalesce({x},0)" for x in c)
COLS = f"""c.codigo_inep, c.edicao, i.nome, m.nome mun, m.codigo_ibge ibge, c.localizacao, matriculas_total alunos, coalesce(matriculas_educacao_especial,0) esp,
 {G('matriculas_creche','matriculas_pre_escola')} inf, {G('matriculas_anos_iniciais','matriculas_anos_finais')} fund, coalesce(matriculas_ensino_medio,0) med,
 greatest(0,coalesce(matriculas_anos_iniciais,0)-coalesce(matriculas_integral_anos_iniciais,0)) p_ini, greatest(0,coalesce(matriculas_anos_finais,0)-coalesce(matriculas_integral_anos_finais,0)) p_fin,
 greatest(0,coalesce(matriculas_ensino_medio,0)-coalesce(matriculas_integral_ensino_medio,0)) p_med,
 {G('matriculas_integral_creche','matriculas_integral_pre_escola','matriculas_integral_anos_iniciais','matriculas_integral_anos_finais','matriculas_integral_ensino_medio')} integral,
 {G('turmas_creche','turmas_pre_escola','turmas_anos_iniciais','turmas_anos_finais','turmas_ensino_medio')} turmas, coalesce(salas_utilizadas,0) salas, coalesce(salas_climatizadas,0) clim, coalesce(salas_acessiveis,0) aces,
 tem_agua_potavel agua, (coalesce(tem_energia_rede_publica,false) or coalesce(tem_energia_gerador,false) or coalesce(tem_energia_renovavel,false)) energia,
 (coalesce(tem_esgoto_rede_publica,false) or coalesce(tem_esgoto_fossa_septica,false) or coalesce(tem_esgoto_fossa_comum,false)) esgoto, tem_banheiro banheiro,
 tem_banheiro_acessivel ban_ac, tem_rampa rampa, (coalesce(tem_biblioteca,false) or coalesce(tem_sala_leitura,false)) leitura, tem_refeitorio refeitorio, tem_quadra_esportes quadra,
 tem_internet internet, tem_internet_aprendizagem net_ap, tem_sala_atendimento_especial aee, tem_banheiro_infantil ban_inf, tem_parque_infantil parque"""
FROM = "from observatorio.censo_da_instituicao c join observatorio.instituicoes i using(codigo_inep) join observatorio.municipios m on m.id=i.municipio_id where coalesce(matriculas_total,0)>0"
NUM = "integral alunos esp inf fund med p_ini p_fin p_med turmas salas clim aces edicao".split()
BOOL = "agua energia esgoto banheiro ban_ac rampa leitura refeitorio quadra internet net_ap aee ban_inf parque".split()


def ler(cond):
    R = []
    for r in q(f"select {COLS} {FROM} and {cond}"):
        for k in NUM:
            r[k] = int(float(r[k] or 0))
        for k in BOOL:
            r[k] = {"t": True, "f": False}.get(r[k])
        R.append(r)
    return R


def tit(s):
    s = " ".join(w if w in ("CMEI", "CEI", "EJA", "II", "III", "IV", "CAIC") else w.capitalize() for w in s.split())
    s = s.replace("Univertaria", "Universitaria")
    return re.sub(r"\b(De|Da|Do|Das|Dos|E)\b", lambda x: x[0].lower(), s)


# (chave, rótulo, falta?, só conta escolas em que)
ITENS = [("Água potável", lambda e: not e["agua"], None), ("Rampa", lambda e: not e["rampa"], None), ("Banheiro acessível", lambda e: not e["ban_ac"], None),
         ("Nem rampa nem banheiro acessível", lambda e: not e["rampa"] and not e["ban_ac"], None),
         ("Sala de atendimento especializado, onde há aluno da educação especial", lambda e: not e["aee"], lambda e: e["esp"] > 0),
         ("Internet para aprendizagem", lambda e: not e["net_ap"], None), ("Biblioteca ou sala de leitura", lambda e: not e["leitura"], None), ("Refeitório", lambda e: not e["refeitorio"], None),
         ("Quadra, nas escolas de fundamental e médio", lambda e: not e["quadra"], lambda e: e["fund"] + e["med"] > 0), ("Alguma sala climatizada", lambda e: e["clim"] == 0, None),
         ("Banheiro infantil, onde há creche ou pré-escola", lambda e: not e["ban_inf"], lambda e: e["inf"] > 0), ("Parque infantil, onde há creche ou pré-escola", lambda e: not e["parque"], lambda e: e["inf"] > 0)]
FALTAS = [("água potável", ITENS[0]), ("rampa", ITENS[1]), ("banheiro acessível", ITENS[2]), ("sala de atendimento especializado", ITENS[4]), ("internet para aprendizagem", ITENS[5]),
          ("biblioteca ou sala de leitura", ITENS[6]), ("refeitório", ITENS[7]), ("quadra", ITENS[8]), ("sala climatizada", ITENS[9]), ("banheiro infantil", ITENS[10])]
grave = lambda e: not e["agua"] or not e["energia"] or not e["esgoto"] or not e["banheiro"]
inac = lambda e: e["esp"] > 0 and not e["rampa"] and not e["ban_ac"]


def falta(E, it):
    B = [e for e in E if it[2] is None or it[2](e)]
    F = [e for e in B if it[1](e)]
    return len(F), len(B), sum(e["alunos"] for e in F)


pct = lambda a, b: fmt(100 * a / b if b else None, 0, p=True)


def gerar(nome, ctx, E, H, REF, bairro, vaat, est, saida, ant):
    lug = lambda e: e["mun"] if est else bairro.get(e["codigo_inep"], "")
    rot = lambda e: tit(e["nome"]) + (f" ({lug(e)})" if lug(e) else "") + (", zona rural" if e["localizacao"].upper().startswith("RURAL") else "")
    N, A = len(E), sum(e["alunos"] for e in E); S = sum(e["salas"] for e in E); C = sum(e["clim"] for e in E); X = sum(e["aces"] for e in E); T = sum(e["turmas"] for e in E)
    gr = [e for e in E if grave(e)]; ina = sorted((e for e in E if inac(e)), key=lambda e: -e["esp"])
    dif = {k: ((PV[r + " integral"] - PV[r + " parcial"]) * VMIN if vaat else VALM[r + " integral"] - VALM[r + " parcial"]) + (0 if vaat else 200) for k, r in (("p_ini", "anos iniciais"), ("p_fin", "anos finais"), ("p_med", "médio"))}
    parc = lambda e: e["p_ini"] + e["p_fin"] + e["p_med"]
    ganho = lambda e: sum(e[k] * dif[k] for k in dif)
    base = [e for e in E if parc(e) >= 50 and e["salas"] and e["turmas"]]
    todas = sorted((e for e in base if e["turmas"] <= e["salas"]), key=lambda e: -parc(e)); firme = lambda e: sum(s >= e["turmas"] for s in ant.get(e["codigo_inep"], [])) >= 2
    pronta = [e for e in todas if firme(e)]; duv = [e for e in todas if not firme(e)]; quase = [e for e in base if e["salas"] < e["turmas"] <= 1.25 * e["salas"]]
    np_, gp = sum(map(parc, pronta)), sum(map(ganho, pronta)); tp = sum(map(parc, E))
    completa = [e for e in pronta if e["refeitorio"] and (e["leitura"] or e["quadra"])]
    dfc = lambda e: [n for n, it in FALTAS if (it[2] is None or it[2](e)) and it[1](e)]
    pri = sorted(E, key=lambda e: (-grave(e), -inac(e), -len(dfc(e)), -e["alunos"]))
    R = []; it_ = sum(e["integral"] for e in E); fal = round(.35 * A - it_)
    meta = (f" Faltam {fmt(fal)} alunos para chegar a 35% da rede em tempo integral (meta nacional do quinto ano do PNE): " + ("essas escolas bastariam." if np_ >= fal else f"essas escolas cobririam {pct(np_, fal)}.")) if fal > 0 else f" A rede já tem {pct(it_, A)} dos alunos em tempo integral."
    R += [f"# {nome}: infraestrutura, acessibilidade e espaço para tempo integral", "",
          f"Contexto: {ctx}, Censo Escolar de 2025, {N} escolas com {fmt(A)} alunos. Mostra o que falta nas escolas, quais atender primeiro, **quais já têm salas para virar tempo integral** e que dinheiro pode pagar cada obra. O dado é declarado pela escola: conferir no local antes de decidir.", "",
          "## Resumo da infraestrutura", "",
          f"- **Acessibilidade:** {falta(E, ITENS[1])[0]} escolas não têm rampa e {falta(E, ITENS[2])[0]} não têm banheiro acessível. Em {len(ina)}, há alunos da educação especial ({fmt(sum(e['esp'] for e in ina))}) e nenhum dos dois.",
          f"- **Calor:** {fmt(C)} de {fmt(S)} salas são climatizadas ({pct(C, S)}). {falta(E, ITENS[9])[0]} escolas não têm nenhuma.",
          f"- **Falta grave (água potável, energia, esgoto ou banheiro):** " + (f"{len(gr)} escolas, com {fmt(sum(e['alunos'] for e in gr))} alunos. São candidatas à prioridade do novo programa federal, se o dado for confirmado." if gr else "nenhuma escola declarou."),
          (f"- **Espaço para tempo integral sem construir sala:** {len(pronta)} escolas têm uma sala por turma, confirmada em Censos anteriores, e ainda têm {fmt(np_)} alunos em tempo parcial. Se todos passassem a integral, seriam cerca de **{m(gp)} por ano** (estimativa); {len(completa)} delas têm também refeitório e biblioteca, sala de leitura ou quadra.{meta}" if pronta else "- **Tempo integral:** nenhuma escola com 50 ou mais alunos em tempo parcial tem uma sala por turma confirmada em Censos anteriores. " + (f"Em {len(duv)}, as salas só passaram a bastar em 2025: conferir no local. Se existirem, permitiriam passar {fmt(sum(map(parc, duv)))} alunos a tempo integral, cerca de {m(sum(map(ganho, duv)))} por ano." if duv else "Ampliar exige sala nova ou reorganização.")), "",
          f"## O que falta nas escolas: {nome} contra Alagoas e o Brasil", "", f"Contexto: {ctx}, Censo Escolar de 2025. Percentual de escolas **sem** o item. Alagoas e Brasil: redes {'estaduais' if est else 'municipais'}.", "",
          tab(["O que falta", "Escolas sem o item", "Alunos nessas escolas", nome.split(" (")[0].split(",")[0] if not est else "Rede estadual de Alagoas"] + ([] if est else ["Alagoas"]) + ["Brasil"],
              [[it[0], f"{f[0]} de {f[1]}", fmt(f[2]), pct(f[0], f[1])] + ([] if est else [pct(*falta(REF["AL"], it)[:2])]) + [pct(*falta(REF["BR"], it)[:2])] for it in ITENS for f in [falta(E, it)]]
              + [["Salas sem climatização", f"{fmt(S - C)} de {fmt(S)} salas", "—", pct(S - C, S)] + ([] if est else [pct(*sala(REF["AL"], "clim"))]) + [pct(*sala(REF["BR"], "clim"))],
                 ["Salas sem acessibilidade", f"{fmt(S - X)} de {fmt(S)} salas", "—", pct(S - X, S)] + ([] if est else [pct(*sala(REF["AL"], "aces"))]) + [pct(*sala(REF["BR"], "aces"))]]), "",
          "- Escola sem quadra ou refeitório pode usar espaço próximo: o Censo não registra isso.", ""]
    # evolução
    anos = [a for a in (2019, 2021, 2023, 2025) if H.get(a)]
    lin = lambda t, f: [t] + [f(H[a]) for a in anos]
    R += [f"## O que mudou na infraestrutura desde 2019", "", f"Contexto: {ctx}, Censo Escolar. O número de escolas muda entre os anos.", "",
          tab(["Item"] + [str(a) for a in anos], [lin("Escolas", lambda h: str(len(h))), lin("Salas climatizadas", lambda h: f"{fmt(sum(e['clim'] for e in h))} ({pct(sum(e['clim'] for e in h), sum(e['salas'] for e in h))})"),
              lin("Escolas sem rampa", lambda h: str(falta(h, ITENS[1])[0])), lin("Escolas sem banheiro acessível", lambda h: str(falta(h, ITENS[2])[0])), lin("Escolas sem água potável", lambda h: str(falta(h, ITENS[0])[0])),
              lin("Escolas sem internet", lambda h: str(sum(not e["internet"] for e in h))), lin("Escolas sem refeitório", lambda h: str(falta(h, ITENS[7])[0])), lin("Escolas sem biblioteca nem sala de leitura", lambda h: str(falta(h, ITENS[6])[0]))]), ""]
    # espaço
    R += [f"## Quais escolas já têm salas para virar tempo integral", "",
          f"Contexto: {ctx}, Censo Escolar de 2025. Escolas com pelo menos 50 alunos do fundamental{' e do médio' if est else ''} em tempo parcial e **uma sala ou mais por turma** (sem contar EJA). **Sinal firme:** em pelo menos dois dos três Censos anteriores, as salas informadas já bastavam para as turmas de hoje. A receita é o valor a mais por ano se todos esses alunos passassem a integral, com valores de 2026" + (", pelo VAAT." if vaat else ", no Fundeb e na merenda."), ""]
    if pronta:
        lim = 25 if est else 30
        R += [tab(["Escola", "Alunos em tempo parcial", "Turmas", "Salas", "Refeitório", "Biblioteca ou leitura", "Quadra", "Receita a mais por ano"],
                  [[rot(e), fmt(parc(e)), str(e["turmas"]), str(e["salas"])] + ["sim" if e[k] else "não" for k in ("refeitorio", "leitura", "quadra")] + [m(ganho(e))] for e in pronta[:lim]]), "",
              (f"Mostra as {lim} maiores de {len(pronta)}.\n" if len(pronta) > lim else "") + (f"**A conferir antes de contar com elas:** o número de salas só passou a bastar em 2025 ou mudou muito de um Censo para outro, o que pode ser obra ou erro de preenchimento. São {len(duv)} escolas, com {fmt(sum(map(parc, duv)))} alunos em tempo parcial: " + "; ".join(f"{rot(e)}, {fmt(parc(e))} alunos, {e['turmas']} turmas, {e['salas']} salas (em 2024, {ant[e['codigo_inep']][-1] if ant.get(e['codigo_inep']) else 'sem dado'})" for e in duv) + ".\n\n" if duv else "") + f"- **Quanto o sinal firme representa:** {fmt(np_)} de {fmt(tp)} alunos do fundamental{' e do médio' if est else ''} em tempo parcial na rede ({pct(np_, tp)})."]
    else:
        R += ["Nenhuma escola tem sinal firme." + ("" if not duv else " **A conferir:** o número de salas só passou a bastar em 2025: " + "; ".join(f"{rot(e)}, {fmt(parc(e))} alunos em tempo parcial, {e['turmas']} turmas, {e['salas']} salas (em 2024, {ant[e['codigo_inep']][-1] if ant.get(e['codigo_inep']) else 'sem dado'})" for e in duv) + f". Se as salas existirem, seriam cerca de {m(sum(map(ganho, duv)))} por ano.")]
    R += [f"- **Quase com espaço:** outras {len(quase)} escolas, com {fmt(sum(map(parc, quase)))} alunos em tempo parcial, têm até 25% mais turmas que salas: poucas salas novas ou uma reorganização podem bastar." if quase else "- Nenhuma outra escola está perto desse ponto.",
          f"- **Rede inteira:** são {fmt(T)} turmas para {fmt(S)} salas. Para todas terem uma sala por turma, faltariam cerca de {fmt(sum(max(0, e['turmas'] - e['salas']) for e in E))} salas.",
          "- **Por que uma sala por turma:** na escola de dois turnos, a mesma sala serve a duas turmas. Em tempo integral, a turma ocupa a sala o dia todo. Nas redes desta base, as escolas de tempo integral têm em geral uma turma por sala.",
          "- **É um primeiro filtro, não um projeto:** falta conferir no local o tamanho das salas, cozinha, banheiros, equipe e transporte. Sala sobrando pode já ter outro uso. A jornada maior tem custo, que não está nesta conta.",
          "- **Quem paga:** a partir de 2027, no mínimo 8% do Fundeb têm de criar matrícula em tempo integral; o dinheiro vale para custeio e para obra.", ""]
    # prioridade
    n = 20 if N > 30 else 12
    R += ["## Quais escolas atender primeiro", "", f"Contexto: {ctx}, Censo Escolar de 2025. **Critério nosso**, nesta ordem: falta grave; aluno da educação especial sem rampa nem banheiro acessível; número de itens que faltam, entre {len(FALTAS)}; número de alunos.", "",
          tab(["Escola", "Alunos", "Educação especial", "O que falta"], [[rot(e), fmt(e["alunos"]), fmt(e["esp"]) if e["esp"] else "—", "; ".join(dfc(e))] for e in pri[:n]]), "",
          f"Mostra {n} de {N} escolas. O MEC ainda não definiu o que é situação crítica: a lista serve para preparar o pedido, não garante prioridade.", ""]
    if ina:
        R += ["## Escolas com alunos da educação especial e sem rampa nem banheiro acessível", "", f"Contexto: {ctx}, Censo Escolar de 2025. Entre parênteses depois do nome, {'o município' if est else 'o bairro'}; no fim, os alunos da educação especial.", "",
              "; ".join(f"{rot(e)}: {e['esp']}" for e in ina[:40]) + (f"; e outras {len(ina) - 40}" if len(ina) > 40 else "") + ".", "",
              "- A acessibilidade é direito do aluno, não item de conforto. E tem efeito no dinheiro: a matrícula no atendimento especializado soma R$ 8.443 por ano no Fundeb, mas só se o atendimento existir e estiver registrado.", ""]
    R += ["## Que dinheiro pode pagar cada obra", "", "Contexto: Brasil, regras de dezembro de 2026. O detalhe de cada regra está na base de financiamento.", "",
          tab(["Necessidade", "De onde pode vir", "Cuidado"],
              [["Água, esgoto, energia, banheiro", "25% dos impostos; Fundeb (até 30%); Programa Nacional de Infraestrutura Escolar", "o programa dá prioridade a situação crítica, mas ainda não tem regra nem valor"],
               ["Sala, refeitório e quadra para tempo integral", "8% do Fundeb para tempo integral" + ("; 15% do VAAT, que têm de ir para obra e equipamento" if vaat else ""), "a obra precisa estar ligada a matrículas novas em tempo integral"],
               ["Creche e pré-escola", ("parte do VAAT reservada à educação infantil; " if vaat else "") + "Fundeb; obras do FNDE", "seleção e contrapartida, no caso do FNDE"],
               ["Rampa, banheiro acessível, pequenos reparos", "PDDE da escola; 25% dos impostos; Fundeb (até 30%)", "conselho escolar em dia; linha extra depende de adesão"],
               ["Climatização e internet", "Fundeb (até 30%); 25% dos impostos; PDDE", "conferir antes a rede elétrica da escola"]]), "",
          "- **O círculo que interessa:** o novo programa federal vai pagar os níveis mais altos a quem melhorar acesso, aprovação e aprendizagem. São os mesmos resultados que contam no VAAR e no ICMS educacional.",
          "- **Não estimar** quanto viria do programa federal: não há valor nem regra de adesão até 21/12/2026.", "",
          "## Limites dos dados de infraestrutura", "", "- O Censo diz se o item existe, não o estado de conservação, o tamanho nem se funciona.",
          "- Salas utilizadas é o número informado pela escola; em algumas, varia muito de um ano para outro. Se a escola contou a mesma sala duas vezes, uma por turno, o espaço não existe: é a primeira coisa a verificar.", "- Não há custo de obra nesta base.", "- Escola melhor equipada não prova resultado melhor: esta base não faz essa conta aqui.", "",
          "## Fontes", "", "- Inep, Censo Escolar, microdados de 2019 a 2025. Lei 15.388/2026 (PNE), arts. 21 a 27; Lei 14.113/2020; Emenda Constitucional 143/2026; Portaria MEC/MF 11/2026 (valores por matrícula)."]
    fr.gravar(saida, R)
    print({"duvidosas": len(duv), "prontas": len(pronta), "alunos": np_, "ganho": round(gp / 1e6, 1), "completas": len(completa), "quase": len(quase), "inac": len(ina), "graves": len(gr)})


def sala(E, k):
    s = sum(e["salas"] for e in E if e["salas"]); return s - sum(min(e[k], e["salas"]) for e in E), s


if __name__ == "__main__":
    a = sys.argv; est = a[1] == "estado"
    rede = "ESTADUAL" if est else "MUNICIPAL"
    cond = "i.rede='ESTADUAL' and m.uf='AL'" if est else f"i.rede='MUNICIPAL' and m.codigo_ibge={int(a[2])}"
    todos = ler(cond + " and c.edicao in (2019,2021,2023,2025)"); H = {y: [e for e in todos if e["edicao"] == y] for y in (2019, 2021, 2023, 2025)}
    br = ler(f"i.rede='{rede}' and c.edicao=2025 and c.tem_rampa is not null"); REF = {"BR": br, "AL": [e for e in br if e["ibge"].startswith("27")]}
    b = {r["c"]: tit(r["b"]) for r in q("select co_entidade::text c, no_bairro b from staging.tb_unidade_ensino_censo_inep where nu_ano_censo=2025 and no_bairro is not null")}
    ant = {}
    for r in q(f"select c.codigo_inep k, c.edicao a, coalesce(salas_utilizadas,0) s {FROM} and {cond} and c.edicao in (2022,2023,2024) order by 1,2"):
        ant.setdefault(r["k"], []).append(int(r["s"]))
    if est:
        gerar("Rede estadual de Alagoas (Seduc)", "Alagoas, rede estadual (Seduc)", H[2025], H, REF, b, False, True, a[2], ant)
    else:
        assert H[2025][0]["mun"] == a[3], H[2025][0]["mun"]
        gerar(f"{a[3]} (AL)", f"{a[3]}/AL (IBGE {a[2]}), rede municipal", H[2025], H, REF, b, a[2] in ("2705507", "2706307"), False, a[4], ant)
