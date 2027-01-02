#!/usr/bin/env python3
"""Gera o .md das regiões de um município para o parceiro gestor (spec 20270102-0013, R4).

Uso: python3 md_regioes.py IBGE "Nome" SAIDA.md
Lê só o banco local (psql -d edutrilha, só leitura): as colunas de localização de observatorio.instituicoes (gravadas por
contexto/ibge_bairros.py no sis2tea-backend), observatorio.bairro, comparacao_escola e ideb_da_instituicao. Os números da
tabela por região saem da mesma conta da página de Regiões do Observatório (app/observatorio/regioes.py): escolas em
funcionamento; Ideb da região = média das escolas municipais com Ideb, ponderada pelos alunos.

"O que difere entre as regiões": para cada indicador por escola (rede municipal), teste de permutação sobre os postos
(estatística de Kruskal-Wallis, 5.000 sorteios, semente fixa), só regiões com 3 ou mais escolas com o dado, limite 0,05
dividido pelo número de indicadores testados. Sem pacote novo: Python puro.
"""
import csv, io, os, random, statistics as st, subprocess, sys
from collections import defaultdict

ibge, nome, saida = int(sys.argv[1]), sys.argv[2], sys.argv[3]
AMBIENTE = {**os.environ, "PGOPTIONS": "-c default_transaction_read_only=on"}


def q(sql):
    out = subprocess.run(["psql", "-d", "edutrilha", "--csv", "-c", sql], capture_output=True, text=True, check=True, env=AMBIENTE).stdout
    return list(csv.DictReader(io.StringIO(out)))


def num(v):
    return float(v) if v not in ("", None) else None


def fmt(v, casas=1, pct=False):
    if v is None:
        return "—"
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".") + ("%" if pct else "")


conf = q(f"select nome from observatorio.municipios where codigo_ibge={ibge}")
if not conf or conf[0]["nome"].lower() != nome.lower():
    sys.exit(f"Código {ibge} não é '{nome}'. Conferir.")

# ---- As escolas em funcionamento, com região e indicadores (mesma base de app/observatorio/regioes.py, mais colunas)
E = q(f"""
  with ult as (select etapa, max(edicao) edicao from observatorio.ideb_da_instituicao where ideb is not null and etapa in ('ANOS_INICIAIS','ANOS_FINAIS') group by etapa),
       ideb as (select d.codigo_inep, d.etapa, d.edicao, d.ideb from observatorio.ideb_da_instituicao d join ult using (etapa, edicao) where d.ideb is not null),
       ce as (select distinct on (codigo_inep) * from observatorio.comparacao_escola where codigo_ibge={ibge} order by codigo_inep, edicao desc)
  select i.codigo_inep, i.nome, i.rede, i.bairro, i.codigo_regiao, i.regiao, i.regiao_sigla, ce.alunos, ce.edicao edicao_censo,
         ai.ideb ideb_ai, af.ideb ideb_af, ai.edicao edicao_ai, af.edicao edicao_af, ce.inse_media inse,
         ce.formacao_adequada_anos_iniciais formacao_ai, ce.formacao_adequada_anos_finais formacao_af, ce.regularidade_docente regularidade,
         ce.distorcao_anos_iniciais distorcao_ai, ce.distorcao_anos_finais distorcao_af, ce.indice infraestrutura,
         ce.infra_basico, ce.infra_pedagogico, ce.infra_tecnologia, ce.infra_esporte, ce.infra_acessibilidade,
         ce.alunos_por_turma, ce.alunos_por_professor, ce.tecnicos_apoio_pedagogico_por_100 apoio_pedagogico
    from observatorio.instituicoes i join observatorio.municipios m on m.id = i.municipio_id and m.codigo_ibge = {ibge}
    left join ce on ce.codigo_inep = i.codigo_inep
    left join ideb ai on ai.codigo_inep = i.codigo_inep and ai.etapa = 'ANOS_INICIAIS'
    left join ideb af on af.codigo_inep = i.codigo_inep and af.etapa = 'ANOS_FINAIS'
   where i.situacao_funcionamento = 'EM_ATIVIDADE' order by i.nome""")
B = q(f"select nome, codigo_regiao from observatorio.bairro where codigo_ibge={ibge} and codigo_regiao is not null order by nome")
if not B:
    sys.exit(f"{nome} não tem regiões no IBGE (observatorio.bairro sem subdistrito).")
for e in E:
    for k in list(e):
        if k not in ("codigo_inep", "nome", "rede", "bairro", "codigo_regiao", "regiao", "regiao_sigla"):
            e[k] = num(e[k])

R = {}
for e in E:
    if e["codigo_regiao"] and e["codigo_regiao"] not in R:
        R[e["codigo_regiao"]] = {"nome": e["regiao"], "sigla": e["regiao_sigla"]}
ordem = sorted(R, key=int)
rot = {c: f"{R[c]['nome']} ({R[c]['sigla']})" if R[c]["sigla"] else R[c]["nome"] for c in ordem}
curto = {c: R[c]["sigla"] or R[c]["nome"] for c in ordem}
bairros = defaultdict(list)
for b in B:
    bairros[b["codigo_regiao"]].append(b["nome"])
MUN = [e for e in E if e["rede"] == "MUNICIPAL"]
ed_ideb = int(max(x for e in E for x in (e["edicao_ai"], e["edicao_af"]) if x))
ed_censo = int(max(e["edicao_censo"] for e in E if e["edicao_censo"]))
sem = [e for e in E if not e["codigo_regiao"]]


MINUSCULAS = {"de", "da", "do", "das", "dos", "e"}
SIGLAS = {"cmei": "CMEI", "ii": "II", "iii": "III", "iv": "IV"}


def nome_de(e):
    """'ESCOLA MUNICIPAL JOAO DE SOUZA' -> 'Escola Municipal Joao de Souza' (o Censo grava em maiúsculas)."""
    p = e["nome"].lower().split()
    return " ".join(SIGLAS.get(x, x if (i and x in MINUSCULAS) else x[:1].upper() + x[1:]) for i, x in enumerate(p))


def ponderado(escolas, col):
    com = [e for e in escolas if e[col] is not None and e["alunos"]]
    peso = sum(e["alunos"] for e in com)
    return (sum(e[col] * e["alunos"] for e in com) / peso if peso else None), len(com)


# ---- Teste por indicador
INDICADORES = [  # (coluna, nome, casas, %, maior é "mais")
    ("ideb_ai", "Ideb dos anos iniciais", 1, False), ("ideb_af", "Ideb dos anos finais", 1, False),
    ("inse", "nível socioeconômico dos alunos (INSE, média)", 2, False),
    ("formacao_ai", "professores com formação adequada, anos iniciais", 0, True),
    ("formacao_af", "professores com formação adequada, anos finais", 0, True),
    ("regularidade", "regularidade do corpo docente", 1, False),
    ("distorcao_ai", "distorção idade-série, anos iniciais", 0, True), ("distorcao_af", "distorção idade-série, anos finais", 0, True),
    ("infraestrutura", "índice de infraestrutura (0 a 100)", 0, False), ("infra_basico", "infraestrutura básica (0 a 10)", 1, False),
    ("infra_pedagogico", "infraestrutura pedagógica (0 a 10)", 1, False), ("infra_tecnologia", "tecnologia (0 a 10)", 1, False),
    ("infra_esporte", "esporte (0 a 10)", 1, False), ("infra_acessibilidade", "acessibilidade (0 a 10)", 1, False),
    ("alunos", "tamanho da escola (alunos)", 0, False), ("alunos_por_turma", "alunos por turma", 1, False),
    ("alunos_por_professor", "alunos por professor", 1, False), ("apoio_pedagogico", "profissionais de apoio pedagógico por 100 alunos", 2, False),
]


def postos(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def kw(r, g):
    n = len(r); grupos = defaultdict(list)
    for ri, gi in zip(r, g):
        grupos[gi].append(ri)
    return 12 / (n * (n + 1)) * sum(len(x) * st.mean(x) ** 2 for x in grupos.values()) - 3 * (n + 1)


def eta2(v, g):
    m = st.mean(v); grupos = defaultdict(list)
    for x, gi in zip(v, g):
        grupos[gi].append(x)
    tot = sum((x - m) ** 2 for x in v)
    return sum(len(x) * (st.mean(x) - m) ** 2 for x in grupos.values()) / tot if tot else 0


EXPLICA = {  # o que entra no indicador (glossário do Observatório)
    "infra_basico": "É a parte básica do índice de infraestrutura do EduTrilha: água de rede ou poço, energia de rede, esgoto de rede, coleta de lixo, cozinha e alimentação, como a escola declara ao Censo Escolar.",
    "apoio_pedagogico": "Profissionais de apoio pedagógico (coordenação, orientação, supervisão e afins) que a escola declara ao Censo Escolar, por 100 alunos.",
}
random.seed(20270102)
SORTEIOS = 5000
testes = []
for col, nm, casas, pct in INDICADORES:
    d = [(e[col], e["codigo_regiao"]) for e in MUN if e[col] is not None and e["codigo_regiao"]]
    conta = defaultdict(int)
    for _, g in d:
        conta[g] += 1
    ok = {g for g, c in conta.items() if c >= 3}
    d = [(v, g) for v, g in d if g in ok]
    if len(ok) < 3:
        testes.append({"col": col, "nome": nm, "pulado": f"só {len(ok)} regiões com 3 ou mais escolas com o dado"})
        continue
    v = [x for x, _ in d]; g = [y for _, y in d]; r = postos(v); h0 = kw(r, g); gg = g[:]; acima = 0
    for _ in range(SORTEIOS):
        random.shuffle(gg)
        if kw(r, gg) >= h0 - 1e-12:
            acima += 1
    med = {c: st.median([x for x, y in d if y == c]) for c in ok}
    n = {c: sum(1 for _, y in d if y == c) for c in ok}
    testes.append({"col": col, "nome": nm, "casas": casas, "pct": pct, "p": (acima + 1) / (SORTEIOS + 1), "eta2": eta2(v, g),
                   "med": med, "n": n, "escolas": len(v), "regioes": len(ok)})
feitos = [t for t in testes if "p" in t]
LIMITE = 0.05 / len(feitos)

# ---- Texto
L = [f"# {nome} (AL, IBGE {ibge}): as regiões da cidade e as escolas de cada uma", "",
     f"Uso: conversar com a gestão sobre as regiões de {nome} (\"como está a R5?\", \"em que região fica o bairro X?\", \"o que difere entre as regiões?\"). Contexto: {nome}, regiões administrativas, rede municipal.", "",
     "## Como ler", "",
     f"- Contexto: {nome}, regiões. **Região** é o subdistrito do IBGE (Censo 2022); em {nome} são as {len(ordem)} regiões administrativas, da Primeira à {R[ordem[-1]]['nome']}. A rede chama cada uma por um apelido ({', '.join(curto[c] for c in ordem)}); os dois nomes valem.",
     f"- **Bairro da escola** é o que a escola informa ao Censo Escolar, ligado ao bairro do IBGE pelo nome (com as grafias diferentes juntadas) ou pelo CEP. {len(E) - len(sem)} de {len(E)} escolas em funcionamento ficaram com região" + (f"; sem região: {', '.join(nome_de(e) + ' (' + e['rede'].lower() + ')' for e in sem)}." if sem else "."),
     f"- **Fontes:** bairros e regiões, IBGE (malha de bairros do Censo 2022); escolas, alunos e professores, Censo Escolar {ed_censo} (Inep); Ideb {ed_ideb} por escola (Inep). Números iguais aos da página de Regiões do Observatório.",
     "- **Ideb da região** = média das escolas municipais da região que têm Ideb, ponderada pelos alunos. Entre parênteses, quantas escolas entraram: região com poucas escolas com Ideb (anos finais, principalmente) dá número frágil.",
     "- **Correlação não é causa.** Uma região com número mais alto ou mais baixo não diz o que explica a diferença; a escola pode atender alunos de outros bairros.", "",
     "## As regiões em números", "",
     f"Contexto: {nome}, regiões, rede municipal. Página no Observatório: https://edutrilha.com.br/observatorio/municipio/{ibge}/regioes", "",
     f"| Região | Bairros | Escolas municipais | Todas as escolas | Alunos na rede municipal ({ed_censo}) | Ideb anos iniciais {ed_ideb} | Ideb anos finais {ed_ideb} |",
     "|---|---|---|---|---|---|---|"]


def ideb_txt(escolas, col):
    v, n = ponderado(escolas, col)
    return f"{fmt(v, 2)} ({n})" if v is not None else "— (0)"


for c in ordem:
    todas = [e for e in E if e["codigo_regiao"] == c]; mun = [e for e in todas if e["rede"] == "MUNICIPAL"]
    L.append(f"| {rot[c]} | {len(bairros[c])} | {len(mun)} | {len(todas)} | {fmt(sum(e['alunos'] or 0 for e in mun), 0)} | {ideb_txt(mun, 'ideb_ai')} | {ideb_txt(mun, 'ideb_af')} |")
L.append(f"| **{nome}** | {len(B)} | {len(MUN)} | {len(E)} | {fmt(sum(e['alunos'] or 0 for e in MUN), 0)} | {ideb_txt(MUN, 'ideb_ai')} | {ideb_txt(MUN, 'ideb_af')} |")
maior = max(ordem, key=lambda c: sum(e["alunos"] or 0 for e in MUN if e["codigo_regiao"] == c))
parte = 100 * sum(e["alunos"] or 0 for e in MUN if e["codigo_regiao"] == maior) / sum(e["alunos"] or 0 for e in MUN)
L += ["", f"A {rot[maior]} concentra {fmt(parte, 0)}% dos alunos da rede municipal."]
IDEB_REG = {c: {col: ponderado([e for e in MUN if e["codigo_regiao"] == c], col) for col in ("ideb_ai", "ideb_af")} for c in ordem}
for col, et in (("ideb_ai", "anos iniciais"), ("ideb_af", "anos finais")):
    com = [c for c in ordem if IDEB_REG[c][col][0] is not None]
    firmes = [c for c in com if IDEB_REG[c][col][1] >= 3]
    def diz(c):
        v, n = IDEB_REG[c][col]
        return f"{rot[c]}, {fmt(v, 2)} ({n} {'escola' if n == 1 else 'escolas'})"
    frase = f"Ideb {ed_ideb} nos {et}, por região (rede municipal): menor na {diz(min(com, key=lambda c: IDEB_REG[c][col][0]))}, maior na {diz(max(com, key=lambda c: IDEB_REG[c][col][0]))}"
    if firmes and set(firmes) != set(com):
        frase += f". Contando só as regiões com 3 ou mais escolas com Ideb: menor na {diz(min(firmes, key=lambda c: IDEB_REG[c][col][0]))}, maior na {diz(max(firmes, key=lambda c: IDEB_REG[c][col][0]))}"
    sem_ideb = [curto[c] for c in ordem if c not in com]
    if sem_ideb:
        frase += f". Sem escola municipal com Ideb: {', '.join(sem_ideb)}"
    L += ["", frase + ". Região com 1 ou 2 escolas com Ideb dá número frágil; a diferença entre regiões não passa no teste da seção seguinte."]

L += ["", "## O que difere entre as regiões", "",
      f"Contexto: {nome}, regiões, rede municipal, comparação entre regiões. Para cada indicador por escola, se as regiões diferem mais do que o acaso explicaria (teste de permutação sobre os postos, {fmt(SORTEIOS, 0)} sorteios; só regiões com 3 ou mais escolas com o dado; limite {fmt(LIMITE, 4)}, que é 0,05 dividido pelos {len(feitos)} indicadores testados). A comparação é por mediana das escolas da região.", ""]
passou = sorted([t for t in feitos if t["p"] < LIMITE], key=lambda t: t["p"])
_nada = [t["col"] for t in feitos if t["p"] >= LIMITE]
_iguais = [n for c, n in (("ideb_ai", "o Ideb dos anos iniciais"), ("ideb_af", "o dos anos finais"), ("inse", "o nível socioeconômico dos alunos"),
                          ("infraestrutura", "o índice geral de infraestrutura")) if c in _nada]
if passou:
    L += [f"**Em resumo:** {', '.join(_iguais[:-1])} e {_iguais[-1]} não diferem entre as regiões de {nome}; diferem "
          + " e ".join(t["nome"] for t in passou) + ". Detalhes abaixo.", ""]
def pontas(t, qual):
    """Texto da maior ou menor mediana; com empate, todas as regiões empatadas."""
    alvo = (max if qual == "maior" else min)(t["med"].values())
    cs = [c for c in ordem if c in t["med"] and t["med"][c] == alvo]
    if len(cs) == 1:
        return f"{qual} mediana na {rot[cs[0]]}, {fmt(alvo, t['casas'], t['pct'])} ({t['n'][cs[0]]} escolas)"
    return f"{qual} mediana, {fmt(alvo, t['casas'], t['pct'])}, em {len(cs)} regiões ({', '.join(curto[c] for c in cs)})"


for t in passou:
    p = "p < 0,001" if t["p"] < 0.001 else f"p = {fmt(t['p'], 3)}"
    todas = "; ".join(f"{curto[c]} {fmt(t['med'][c], t['casas'], t['pct'])}" for c in ordem if c in t["med"])
    L.append(f"- **{t['nome'][0].upper() + t['nome'][1:]}: as regiões diferem.** {EXPLICA.get(t['col'], '')} {pontas(t, 'maior')[0].upper() + pontas(t, 'maior')[1:]}; {pontas(t, 'menor')}. A região explica {fmt(100 * t['eta2'], 0)}% da diferença entre escolas ({p}; {t['escolas']} escolas em {t['regioes']} regiões). Mediana por região: {todas}.")
if not passou:
    L.append("- Nenhum indicador passou no teste: as regiões não diferem mais do que o acaso explicaria.")
quase = [t for t in feitos if LIMITE <= t["p"] < 0.05]
if quase:
    L += ["", "**Sinais para acompanhar** (diferença que não passa no limite corrigido; pode ser acaso):"]
    for t in sorted(quase, key=lambda t: t["p"]):
        hi = max(t["med"], key=t["med"].get); lo = min(t["med"], key=t["med"].get)
        L.append(f"- {t['nome'][0].upper() + t['nome'][1:]}: {curto[hi]} {fmt(t['med'][hi], t['casas'], t['pct'])} ({t['n'][hi]} escolas) e {curto[lo]} {fmt(t['med'][lo], t['casas'], t['pct'])} ({t['n'][lo]} escolas); p = {fmt(t['p'], 3)}.")
nada = [t for t in feitos if t["p"] >= 0.05]
if nada:
    L += ["", "**Sem diferença clara entre as regiões:** " + "; ".join(t["nome"] for t in nada) + "."]
    if any(t["col"] == "infra_basico" for t in passou) and any(t["col"] == "infraestrutura" for t in nada):
        L += ["", "Infraestrutura: o índice geral não difere entre as regiões, mas a parte básica (água, energia, esgoto, lixo, cozinha, alimentação) difere, como acima."]
pulados = [t for t in testes if "pulado" in t]
if pulados:
    L += ["", "**Não testado:** " + "; ".join(f"{t['nome']} ({t['pulado']})" for t in pulados) + "."]
L += ["", "Leitura: a diferença entre as escolas de uma mesma região costuma ser maior do que a diferença entre regiões. Para decidir onde agir, olhar a escola dentro da região (seção seguinte) e não só a média da região."]

L += ["", "## Dentro de cada região", "",
      f"Contexto: {nome}, regiões, rede municipal, escolas dentro da região. Por região com 3 ou mais escolas com Ideb na etapa: a mediana da região e as escolas no maior e no menor Ideb. Comparar com as vizinhas é mais justo do que com a cidade inteira.", ""]
def ideb_frase(x, et):
    v, n = x
    return f"sem escola com Ideb nos {et}" if v is None else f"{fmt(v, 2)} nos {et} ({n} {'escola' if n == 1 else 'escolas'})"


IDEB_MUN = {col: ponderado(MUN, col) for col in ("ideb_ai", "ideb_af")}
for c in ordem:
    mun = [e for e in MUN if e["codigo_regiao"] == c]
    partes = []
    for col, et in (("ideb_ai", "anos iniciais"), ("ideb_af", "anos finais")):
        com = sorted([e for e in mun if e[col] is not None], key=lambda e: e[col])
        if len(com) >= 3:
            partes.append(f"{et[0].upper() + et[1:]}: mediana das escolas {fmt(st.median(e[col] for e in com))} em {len(com)} escolas; maior {nome_de(com[-1])} (INEP {com[-1]['codigo_inep']}) {fmt(com[-1][col])}, menor {nome_de(com[0])} (INEP {com[0]['codigo_inep']}) {fmt(com[0][col])}")
        elif com:
            partes.append(f"{et[0].upper() + et[1:]}: só {len(com)} {'escola' if len(com) == 1 else 'escolas'} com Ideb ({', '.join(f'{nome_de(e)} {fmt(e[col])}' for e in com)})")
    ai, af = IDEB_REG[c]["ideb_ai"], IDEB_REG[c]["ideb_af"]
    resumo = (f"{len(mun)} escolas municipais, {fmt(sum(e['alunos'] or 0 for e in mun), 0)} alunos. Ideb {ed_ideb} da região (ponderado pelos alunos): "
              f"{ideb_frase(ai, 'anos iniciais')} e {ideb_frase(af, 'anos finais')}; rede municipal de {nome}: {fmt(IDEB_MUN['ideb_ai'][0], 2)} e {fmt(IDEB_MUN['ideb_af'][0], 2)}.")
    L.append(f"- **{rot[c]}**: {resumo} " + (". ".join(partes) + "." if partes else "Sem escola com Ideb."))

L += ["", "## Bairros e escolas de cada região", "",
      f"Contexto: {nome}, regiões, bairros e escolas municipais. Para responder em que região fica um bairro ou uma escola.", ""]
for c in ordem:
    mun = [e for e in MUN if e["codigo_regiao"] == c]
    L += [f"### {rot[c]}", "", f"Bairros ({len(bairros[c])}): {', '.join(bairros[c])}.", "",
          f"Escolas municipais ({len(mun)}): " + "; ".join(f"{nome_de(e)} (INEP {e['codigo_inep']}, {e['bairro']})" for e in mun) + ".", ""]

open(saida, "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")
print(f"{saida}: {len(ordem)} regiões, {len(E)} escolas ({len(MUN)} municipais), {len(feitos)} indicadores testados, {len(passou)} passaram (limite {LIMITE:.4f})")
for t in sorted(feitos, key=lambda t: t["p"]):
    print(f"  {t['p']:.4f}  eta2 {t['eta2']:.2f}  {t['nome']}")
