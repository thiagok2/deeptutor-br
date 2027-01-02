#!/usr/bin/env python3
"""Censo 2022 por bairro (IBGE) × escolas do Censo Escolar: demanda e oferta por bairro e por região, sem depender da Semed.

Uso: bairros_censo.py IBGE "Nome" PASTA_IBGE SAIDA.md
  PASTA_IBGE tem demografia/Agregados_por_bairros_demografia_BR.csv e basico/Agregados_por_bairros_basico_BR.csv (IBGE, FTP Censo 2022,
  Agregados_por_Setores_Censitarios/Agregados_por_Bairro_csv). Os arquivos baixados são dados não confiáveis: este script só os lê como CSV.
Na região: o "subdistrito" do IBGE em Maceió é a Região Administrativa (Primeira a Oitava); onde não há subdistrito, não há seção por região.
Só leitura no banco. O par código/nome do município é conferido em observatorio.municipios.
"""
import csv, io, os, subprocess, sys, unicodedata
from collections import defaultdict


def q(sql):
    out = subprocess.run(["psql", "-d", "edutrilha", "--csv", "-c", sql], capture_output=True, text=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(out)))


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().upper().strip()
    return " ".join(s.replace("-", " ").split())


def fmt(v, d=0, p=False):
    if v is None:
        return "—"
    return f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".") + ("%" if p else "")


# Correspondência bairro da escola (Censo Escolar) → bairro do IBGE, só onde o nome difere. Conferidas em 02/01/2027 (spec 20270102-0013); a lista completa,
# usada pela localização das escolas, está em sis2tea-backend/scripts/observatorio/contexto/ibge_bairros.py (VARIACOES).
CORRESP = {
    "2704302": {
        "TABULEIRO": "TABULEIRO DO MARTINS", "BENEDITO BENTES I": "BENEDITO BENTES", "BENEDITO BENTES II": "BENEDITO BENTES",
        "TRAPICHE": "TRAPICHE DA BARRA", "CIDADE UNIVERTARIA": "CIDADE UNIVERSITARIA", "ANTARES I": "ANTARES", "CH DA JAQUEIRA": "CHA DA JAQUEIRA",
    },
    "2706307": {},
}


def ler_ibge(pasta, ibge):
    def csvrows(rel):
        return list(csv.reader(open(os.path.join(pasta, rel), encoding="latin-1"), delimiter=";"))
    dem, bas = csvrows("demo/Agregados_por_bairros_demografia_BR.csv"), csvrows("basico/Agregados_por_bairros_basico_BR.csv")
    hd, hb = dem[0], bas[0]
    B = {}
    for r in bas[1:]:
        if r[hb.index("CD_MUN")] == ibge:
            B[r[0]] = {"nome": r[1], "regiao": r[hb.index("NM_SUBDIST")], "area": r[hb.index("AREA_KM2")]}
    for r in dem[1:]:
        if r[0] in B:
            B[r[0]]["pop"] = num(r[hd.index("V01006")])
            B[r[0]]["g"] = {k: num(r[hd.index(c)]) for k, c in (("0_4", "V01031"), ("5_9", "V01032"), ("10_14", "V01033"), ("15_19", "V01034"), ("20_24", "V01035"))}
    return B


def num(s):
    try:
        return float(s.replace(",", "."))
    except ValueError:
        return None  # "X" = dado protegido


def fatores(ibge):
    """Parte de 0 a 3 dentro de 0 a 4, de 4 e 5 dentro de 0 a 4 mais 5 a 9, etc., pelas idades simples do município (Censo 2022)."""
    A = {}
    for r in q(f"select indicador, valor from observatorio.contexto_municipio where codigo_ibge={int(ibge)} and ano_referencia=2022 and indicador like 'populacao_idade_%'"):
        A[r["indicador"]] = float(r["valor"])
    idade = lambda i: A["populacao_idade_menos_de_1_ano"] if i == 0 else A["populacao_idade_1_ano"] if i == 1 else A[f"populacao_idade_{i}_anos"]
    s = lambda a, b: sum(idade(i) for i in range(a, b + 1))
    return {"c03": s(0, 3) / s(0, 4), "a4": idade(4) / s(0, 4), "a5": idade(5) / s(5, 9), "p1517": s(15, 17) / s(15, 19), "f514": None}


def main(ibge, nome, pasta, saida):
    conf = q(f"select nome from observatorio.municipios where codigo_ibge={int(ibge)}")
    if not conf or conf[0]["nome"].lower() != nome.lower():
        sys.exit(f"Código {ibge} é '{conf[0]['nome'] if conf else '?'}', não '{nome}'. Conferir.")
    B = ler_ibge(pasta, ibge)
    if not B:
        sys.exit(f"{nome}: o IBGE não define bairros para este município; usar distrito ou localização (urbana/rural).")
    F = fatores(ibge)
    POP = [float(q(f"select valor from observatorio.contexto_municipio where codigo_ibge={int(ibge)} and ano_referencia=2022 and indicador='populacao_faixa_{k}_anos'")[0]["valor"]) for k in ("0_a_3", "4_a_5")]
    por_nome = {norm(b["nome"]): cod for cod, b in B.items()}
    ed = int(q("select max(edicao) m from observatorio.censo_da_instituicao")[0]["m"])
    E = q(f"""select c.codigo_inep, u.no_entidade nome, u.tp_dependencia dep, u.no_bairro bairro, coalesce(c.matriculas_creche,0) cr, coalesce(c.matriculas_pre_escola,0) pre, coalesce(c.matriculas_idade_0_3,0) i03,
              coalesce(c.matriculas_anos_iniciais,0) ini, coalesce(c.matriculas_anos_finais,0) fin, coalesce(c.matriculas_ensino_medio,0) med, coalesce(c.matriculas_total,0) tot
              from observatorio.censo_da_instituicao c join staging.tb_unidade_ensino_censo_inep u on u.co_entidade = c.codigo_inep::bigint and u.nu_ano_censo = c.edicao
              where c.edicao={ed} and u.co_municipio={int(ibge)} and u.tp_situacao_funcionamento=1""")
    # A cobertura conta criança pela idade, como o indicador do município (Sinopse do Inep). Por escola, o Censo dá as crianças de até 3 anos, com pequena
    # diferença no total; e não dá a idade só da pré-escola. As duas são ajustadas para a soma das escolas bater com o total oficial por idade.
    of = {r["indicador"]: float(r["valor"]) for r in q(f"select indicador, valor from observatorio.contexto_municipio where codigo_ibge={int(ibge)} and ano_referencia={ed} and indicador in ('matriculas_creche_ate_3_anos','matriculas_pre_escola_4_a_5_anos')")}
    of_cr, of_pre = of["matriculas_creche_ate_3_anos"], of["matriculas_pre_escola_4_a_5_anos"]
    f_i, f_p = of_cr / sum(float(e["i03"]) for e in E), of_pre / sum(float(e["pre"]) for e in E)
    for e in E:
        e["cr_id"], e["pre_id"] = float(e["i03"]) * f_i, float(e["pre"]) * f_p
    corr = {norm(k): norm(v) for k, v in CORRESP.get(ibge, {}).items()}
    ag = defaultdict(lambda: defaultdict(float))
    sem, via_corr = [], 0
    for e in E:
        b = norm(e["bairro"])
        cod = por_nome.get(b)
        if cod is None and b in corr:
            cod, via_corr = por_nome.get(corr[b]), via_corr + 1
        if cod is None:
            sem.append(e)
            continue
        a = ag[cod]
        a["escolas"] += 1
        for k in ("cr", "pre", "cr_id", "pre_id", "ini", "fin", "med", "tot"):
            a[k] += float(e[k])
        if e["dep"] == "3":
            a["cr_mun"] += float(e["cr"])
            a["pre_mun"] += float(e["pre"])
    n_mat = lambda L, k: sum(float(x[k]) for x in L)

    def est(b):
        g = b["g"]
        if g["0_4"] is None or g["5_9"] is None:
            return None, None
        return g["0_4"] * F["c03"], g["0_4"] * F["a4"] + g["5_9"] * F["a5"]

    ctx = f"{nome}/AL (IBGE {ibge})"
    fraca = len(sem) / max(len(E), 1) > 0.10
    regs = sorted({b["regiao"] for b in B.values() if b["regiao"]})
    R = [f"# {nome} (AL): Censo 2022 por bairro e vagas de creche e pré-escola por bairro", "",
         f"Contexto: {ctx}. População por bairro do Censo 2022 (IBGE) cruzada com as escolas e matrículas do Censo Escolar {ed} (Inep), para ver **onde estão as crianças e onde está a oferta**, sem depender de uma lista de bairros da Secretaria. Serve para localizar o déficit de creche e pré-escola e orientar a expansão.", "",
         "## Como ler", "",
         f"- Contexto: {ctx}. **Bairro** é o do IBGE (Censo 2022); a escola é ligada ao bairro pelo nome que a própria escola informa ao Censo Escolar. {len(E) - len(sem)} de {len(E)} escolas em funcionamento foram ligadas a um bairro do IBGE ({via_corr} por correspondência de nome, conferidas em 02/01/2027 com a lista das regiões da Secretaria e os bairros do IBGE); {len(sem)} ficaram sem bairro e aparecem à parte.",
         ] + ([f"- **ATENÇÃO, ligação fraca:** {len(sem)} de {len(E)} escolas em funcionamento ({fmt(100 * len(sem) / len(E), 0, p=True)}) não informam bairro (ou informam \"área rural\") e ficam fora dos números de bairro; entre elas há escolas de educação infantil urbanas. **Os números por bairro abaixo estão subestimados e razões como 199% no Centro são efeito disso.** Use o município inteiro e as faixas de idade; para localizar a oferta falta o endereço (CEP e número) cruzado com os endereços do Censo 2022 (CNEFE)."] if fraca else []) + [
         "- O IBGE publica a população em **grupos de cinco anos** por bairro. As faixas de creche (0 a 3 anos) e pré-escola (4 e 5 anos) aqui são **estimativas**: aplicam-se ao bairro as proporções de idade simples do município inteiro (0 a 3 = {}% de 0 a 4 anos; 4 anos = {}% de 0 a 4; 5 anos = {}% de 5 a 9). Em bairro pequeno a estimativa oscila.".format(fmt(100 * F["c03"], 1), fmt(100 * F["a4"], 1), fmt(100 * F["a5"], 1)),
         "- **Matrículas na creche e na pré-escola** são todas as da etapa, de todas as redes, inclusive alunos de outras idades; a rede municipal aparece à parte. **A cobertura e o \"Faltam\" contam só crianças na idade certa** (até 3 anos na creche, 4 e 5 na pré-escola), como o indicador do município, por isso não são a divisão direta das colunas.",
         f"- No município inteiro a cobertura é de **{fmt(100 * of_cr / POP[0], 1, p=True)} na creche e {fmt(100 * of_pre / POP[1], 1, p=True)} na pré-escola**. Os bairros são ajustados para somar esse total: na creche, crianças de até 3 anos de cada escola × {fmt(f_i, 3)}; na pré-escola, matrículas × {fmt(f_p, 3)} (o Censo por escola não separa a idade só da pré-escola, então ali a cobertura do bairro é aproximada).",
         "- **A criança pode estudar em outro bairro.** Razão acima de 100% quer dizer que a escola atende também outros bairros; razão baixa não prova falta de vaga naquele bairro. Para decidir onde abrir vagas, ler pela **região** (quando houver) e pelos bairros vizinhos.",
         "- O Censo 2022 retrata o momento da contagem. Áreas esvaziadas depois ou antes (por exemplo, bairros afetados pelo afundamento do solo em Maceió) têm população diferente da de hoje.",
         "- Dado protegido pelo IBGE aparece como \"—\". Bairro sem escola em funcionamento aparece com zero escolas, não com falta de dado.", ""]
    # Região
    if regs:
        R += ["## Por região (subdistrito do IBGE)", "",
              f"Contexto: {ctx}. Em Maceió o subdistrito do IBGE coincide com as oito regiões administrativas (Primeira a Oitava). Agrega bairros sem precisar de lista da Prefeitura.", "",
              "| Região | Bairros | População | 0 a 3 (est.) | 4 e 5 (est.) | Escolas | Matr. creche | Matr. pré-escola | Cobertura creche | Cobertura pré | Faltam p/ 60% na creche | Faltam p/ pré universal |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for rg in regs:
            cods = [c for c, b in B.items() if b["regiao"] == rg]
            pop = sum(B[c]["pop"] or 0 for c in cods)
            c03 = sum((est(B[c])[0] or 0) for c in cods)
            p45 = sum((est(B[c])[1] or 0) for c in cods)
            cr, pre = sum(ag[c]["cr"] for c in cods), sum(ag[c]["pre"] for c in cods)
            ci, pi = sum(ag[c]["cr_id"] for c in cods), sum(ag[c]["pre_id"] for c in cods)
            R.append(f"| {rg} | {len(cods)} | {fmt(pop)} | {fmt(c03)} | {fmt(p45)} | {fmt(sum(ag[c]['escolas'] for c in cods))} | {fmt(cr)} | {fmt(pre)} | {fmt(100 * ci / c03 if c03 else None, 0, p=True)} | {fmt(100 * pi / p45 if p45 else None, 0, p=True)} | {fmt(max(0.6 * c03 - ci, 0))} | {fmt(max(p45 - pi, 0))} |")
        R += [""]
    # Bairros
    R += ["## Por bairro", "",
          f"Contexto: {ctx}. Ordem alfabética (não é ranking de desempenho). Crianças estimadas como explicado em \"Como ler\"; \"Faltam\" = quantas matrículas a mais seriam necessárias para 60% de cobertura na creche (meta do PNE 2026–2036 para o país, aqui só referência) e 100% na pré-escola, **se todas as crianças estudassem no próprio bairro**.", "",
          "| Bairro | Região | População | Hab./km² | 0 a 3 (est.) | 4 e 5 (est.) | Escolas | Matr. creche (rede municipal) | Matr. pré (rede municipal) | Cobertura creche | Cobertura pré | Faltam p/ 60% na creche | Faltam p/ pré universal |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    linhas = []
    for cod in sorted(B, key=lambda c: norm(B[c]["nome"])):
        b, a = B[cod], ag[cod]
        c03, p45 = est(b)
        dens = (b["pop"] / float(b["area"].replace(",", "."))) if b["pop"] and b["area"] not in ("", ".") else None
        r_cr = 100 * a["cr_id"] / c03 if c03 else None
        r_pre = 100 * a["pre_id"] / p45 if p45 else None
        f_cr = max(0.6 * c03 - a["cr_id"], 0) if c03 is not None else None
        f_pre = max(p45 - a["pre_id"], 0) if p45 is not None else None
        linhas.append((b["nome"], f_cr, f_pre))
        R.append(f"| {b['nome']} | {b['regiao'] or '—'} | {fmt(b['pop'])} | {fmt(dens)} | {fmt(c03)} | {fmt(p45)} | {fmt(a['escolas'])} | {fmt(a['cr'])} ({fmt(a['cr_mun'])}) | {fmt(a['pre'])} ({fmt(a['pre_mun'])}) | {fmt(r_cr, 0, p=True)} | {fmt(r_pre, 0, p=True)} | {fmt(f_cr)} | {fmt(f_pre)} |")
    R += [""]
    # Leitura
    tot_pop = sum(b["pop"] or 0 for b in B.values())
    tot_c03 = sum((est(b)[0] or 0) for b in B.values())
    tot_cr = sum(a["cr"] for a in ag.values()) + n_mat(sem, "cr")
    R += ["## Leitura crítica", ""]
    R.append(f"- Soma dos bairros do IBGE (só a parte do município com bairros definidos; zona rural e povoados ficam fora, e dado protegido não entra): {fmt(tot_pop)} moradores, cerca de {fmt(tot_c03)} crianças de 0 a 3 anos (estimativa) e {fmt(tot_cr)} matrículas em creche, das quais {fmt(of_cr)} de crianças de até 3 anos (todas as redes, incluindo escolas sem bairro ligado).")
    if fraca:
        R.append("- Com a ligação fraca entre escola e bairro, **não se lista déficit por bairro neste município**; ver o aviso no início.")
    else:
        R.append("- **Onde está a maior parte do déficit absoluto de creche** (para 60%, se a criança estudasse no próprio bairro): " + ", ".join(f"{n} ({fmt(v)})" for n, v, _ in sorted(linhas, key=lambda x: -(x[1] or 0))[:8]) + ". É onde a **demanda** é maior em relação à oferta no bairro; não é lista de desempenho, e o déficit real pode estar em bairros vizinhos.")
        R.append("- Bairros com **muitas matrículas e poucas crianças estimadas** (razão alta) são polos de oferta: atraem crianças de outros bairros. Expandir só no polo reforça o deslocamento; expandir onde há criança e pouca escola reduz.")
    R += ["- Esta análise **não usa a localização exata da escola nem da criança**. Com os endereços das escolas cruzados com o CNEFE e os setores censitários do IBGE seria possível medir a distância; hoje o arquivo só liga escola a bairro pelo nome informado ao Censo Escolar.", ""]
    if sem:
        R += ["## Escolas sem bairro ligado", "",
              f"Contexto: {ctx}. Escolas em funcionamento cujo bairro informado ao Censo Escolar não existe entre os bairros do IBGE e não tem correspondência confirmada; entram nos totais do município, não nos de bairro.", "",
              "| Escola | Bairro informado | Matr. creche | Matr. pré-escola | Matr. total |", "|---|---|---|---|---|"]
        for e in sorted(sem, key=lambda e: e["nome"]):
            R.append(f"| {e['nome']} | {e['bairro'] or '—'} | {fmt(float(e['cr']))} | {fmt(float(e['pre']))} | {fmt(float(e['tot']))} |")
        R += [""]
    if CORRESP.get(ibge):
        R += ["## Correspondências de nome usadas", "", "| Bairro informado pela escola | Bairro do IBGE |", "|---|---|"] + [f"| {k.title()} | {v.title()} |" for k, v in CORRESP[ibge].items()] + ["", "Grafias diferentes do mesmo bairro, conferidas em 02/01/2027 (spec 20270102-0013). A localização das escolas no Observatório usa as mesmas correspondências e ainda liga pelo CEP a escola cujo bairro não tem nome do IBGE; lá a Escola Municipal Tradutor João Sampaio fica em Petrópolis.", ""]
    R += ["## Fontes", "", "- IBGE, Censo Demográfico 2022, Agregados por Setores Censitários, arquivos por bairro (demografia e básico); Inep, Censo Escolar (matrículas e bairro informado pela escola). Ver `AL-metodologia-fontes-e-limites.md`.", ""]
    open(saida, "w", encoding="utf-8").write("\n".join(R))
    print(saida, len(R), "linhas;", len(E), "escolas;", len(sem), "sem bairro")


if __name__ == "__main__":
    main(*sys.argv[1:5])
