"""Base de conhecimento "especialista em oportunidade" de um estado: conhecimento/mercado/<UF>.md.

    .venv/bin/python especialista_mercado.py --uf PE [--compras /caminho/compras_educacao_PE.jsonl]

Só leitura: arquivo do PNCP (fontes/pncp/compras_educacao_<UF>.jsonl; em AL, _v2 quando existir) e banco LOCAL
(DESTINO, padrão postgresql://thiagooliveira@localhost:5432/edutrilha). Nunca o banco do .env.

Perguntas que o .md responde: quem compra o quê (por ano, valor); quem vende para várias redes (concorrentes); o que se vende
(categorias, produtos, preço unitário); quem perdeu dinheiro (VAAR 2023-2027, ICMS educacional); o cruzamento (quem perde,
o que compra) com parâmetros de preço e de como vender. Fato (número com fonte e ano) fica separado de leitura (marcada).

Filtro do que é educação (pedido de 26/12: "não colocar valores de itens não relacionados à educação"), em camadas, cada
uma contada no .md: software de outra área; unidade compradora de outra área ou de ensino superior; objeto que não é
solução (hotel, buffet, aluguel de espaço, show de artista); valor acima de R$ 3.000 por aluno da rede (a conferir).
Pessoa física: o coletor já tira nome e documento; empresa com nome de pessoa (ME/EPP/EIRELI sem palavra de empresa) vira
"empresa individual", sem CNPJ, e o nome some também do objeto.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import statistics
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import psycopg2
from psycopg2.extras import RealDictCursor

SPEC = Path(__file__).resolve().parent.parent
RAIZ = SPEC.parent.parent  # deeptutor-br/
FONTES = RAIZ.parent / "fontes" / "pncp"
SAIDA = RAIZ / "conhecimento" / "mercado"
ANOS = [2023, 2024, 2025, 2026]
POR_ALUNO_MAX = 3000.0

# ---------------------------------------------------------------- pessoa física (mesma regra de compras_solucoes.py)
EMPRESA = re.compile(r"ltda|s\.?/?a\.?$|\bs\.a\b|institut|editora|associa|funda|com[eé]rcio|servi[çc]|market|sport|system|shop|store|center|club|express|distribui|"
                     r"tecnolog|educa|consult|sistema|solu[çc]|inform|livr|gr[áa]fica|software|digital|empresa|centro|cooperat|papelaria|"
                     r"assessoria|\bcia\b|group|grupo|brasil|ensino|escola|cultur|projet|gest|comunica|eventos|treinamento|capacita|\binst\b|pesquis|advogad|universid|faculdade|federal|estadual|municip|prefeitura|autarquia|conselho|sindicato|cons[óo]rcio|par[óo]quia|igreja", re.I)
NOMES_DE_EMPRESA = {"ALFA E BETO"}
CPF = re.compile(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}")


# Mais rígido que compras_solucoes.py (base para conversa, não tela): razão social que começa por iniciais e sobrenome
# ("A MARTINS LTDA", "R N S DE MORAIS GOMES LTDA") ou por prenome comum seguido de sobrenome ("PAULO ... CONSULTORIA") é nome
# de pessoa mesmo com LTDA: vira "empresa individual".
INICIAIS = re.compile(r"^([A-Z](\.\s*|\s+)){1,4}(D[AEO]S?\s+|D[AEO]S?\.?)?\s*[A-ZÀ-Ú]{3,}", re.I)
PRENOMES = set("""ANA ANTONIO ANTÔNIO CARLOS CLAUDIA CLÁUDIA DANIEL DANIELA EDUARDO FABIO FÁBIO FERNANDA FERNANDO FRANCISCO GABRIEL GUSTAVO
JOAO JOÃO JOSE JOSÉ JULIANA LUCAS LUIZ LUIS LUÍS MARCELO MARCOS MARIA MARIANA MATEUS PAULO PEDRO RAFAEL RICARDO RODRIGO SEVERINO
SANDRA SERGIO SÉRGIO TIAGO THIAGO VALDIR VANESSA VITOR VÍTOR JOSEFA RITA RAIMUNDO MANOEL MANUEL GERALDO ADRIANA ALINE AMANDA ANDRE
ANDRÉ BRUNO CAMILA CRISTIANE EDSON ELIANE FELIPE GEOVANE GLEIDSON HELENA IVAN JAQUELINE JEFFERSON JORGE KARLA LEANDRO LEONARDO LUCIANA
LUCIANO MARCIA MÁRCIA MARCIO MÁRCIO MAURICIO MAURÍCIO MIGUEL NATALIA NATÁLIA PATRICIA PATRÍCIA RENATA RENATO ROBERTO ROSANA SAMUEL
SIMONE SILVIA SÍLVIA TATIANA VALERIA VALÉRIA VERA WAGNER WELLINGTON GEORGE ALEXANDRE ALEX ARTHUR CESAR CÉSAR DIEGO EDUARDA
ELIZABETE ERIKA FLAVIO FLÁVIO GILBERTO GILSON HUGO IGOR ISABEL JANAINA JOSIANE KLEBER LAURA LEONARDO LUANA MARIO MÁRIO NELSON OSVALDO
RAQUEL REGINA ROBSON ROSA SEBASTIAO SEBASTIÃO SONIA SÔNIA TERESA THAIS THAÍS VALTER WALTER WILSON EDVALDO ERIVALDO GIVALDO JOSIAS""".split())


def parece_pessoa(nome: str) -> bool:
    n = re.sub(r"\s*[-–]\s*(ME|EPP|EIRELI|MEI)\b\.?", " ", nome.strip(), flags=re.I)
    if INICIAIS.match(n) and not re.match(r"^[A-Z]{2,}\b", n):
        return True
    t = n.upper().split()
    return len(t) >= 3 and t[0] in PRENOMES


def fornecedor_publico(nome: str | None) -> str | None:
    if not nome or nome == "pessoa física":
        return nome
    limpo = re.sub(r"^[\d./-]+\s+", "", nome.strip())
    if parece_pessoa(limpo):
        return "empresa individual"
    fantasia = re.search(r"\(([^)]+)\)", limpo)
    fora = re.sub(r"\([^)]*\)", " ", limpo)
    if limpo.upper() in NOMES_DE_EMPRESA or EMPRESA.search(fora):
        return limpo
    return fantasia.group(1).strip() if fantasia else "empresa individual"


# ---------------------------------------------------------------- filtro do que é educação
UNIDADE_EDU = re.compile(r"educa|ensino|escol|fme\b", re.I)
UNIDADE_SUPERIOR = re.compile(r"ensino superior|faculdade|universi|autarquia educacional do vale|conservat[óo]rio", re.I)
UNIDADE_SAUDE = re.compile(r"sa[úu]de|assist[êe]ncia|social|c[âa]mara municipal|\bc[âa]mara de vereadores", re.I)  # sempre fora
UNIDADE_OUTRA = re.compile(r"obras|infraestrutura|agricult|meio ambiente|turismo|finan[çc]as|fazenda|administra|planejamento|habita|"
                           r"transporte|esporte|cultura|juventude|mulher|governo|gabinete|procuradoria|controladoria|desenvolvimento econ", re.I)
# Unidade de outra área que compra para a rede (Gravatá compra formação pela Secretaria de Finanças): entra se o objeto disser.
PARA_A_REDE = re.compile(r"professor|docente|aluno|estudante|escola|rede (municipal )?de ensino|educa[çc][ãa]o (infantil|b[áa]sica)|"
                         r"ensino fundamental|pedag[óo]g|did[áa]tic|alfabetiza", re.I)
HOSPEDAGEM_TI = re.compile(r"servidor|sistema|software|nuvem|tecnol[óo]g|plataforma|\bsite\b|dados|aplica[çc]", re.I)
OBJETO_FORA = re.compile(r"hotel|hospedagem|hotelaria|coffee|buffet|lanche|refei[çc]|aliment|profissionais da sa[úu]de|agentes comunit|"
                         r"loca[çc][ãa]o d[eo]s? (im[óo]v|espa[çc]o|[áa]rea|audit[óo]rio|centro de conven|sal[ãa]o)|espet[áa]culo|show|"
                         r"banda|atra[çc][ãa]o art|transporte|ve[íi]cul|fardamento|uniforme|camis|tribut[áa]ri|medidas judici|precat[óo]rio|"
                         r"recupera[çc][ãa]o de (cr[ée]dit|receit|valores)|compensa[çc][ãa]o previd|advoca|advogad|jur[íi]dic|energia el[ée]trica", re.I)
# Achado 27/12 em "assessoria, mentoria e cursos": serviço administrativo ou de outra área com verba da educação.
OBJETO_ADMIN = re.compile(r"fotovolt|energia solar|engenharia|veterin|leishman|terreno|inc[êe]ndio|v[íi]deo ?monitora|ornamenta|"
                          r"programa de est[áa]gio|est[áa]gio no munic|agente de integra|processo seletivo simplificado|\bpss\b|cont[áa]be(is|l)|licitat[óo]ri|recursos humanos|"
                          r"e-?social|dctf|reinf|conv[êe]nios|transferegov|simec|programas (educacionais )?federais|presta[çc][ãa]o de contas|"
                          r"execu[çc][ãa]o or[çc]ament|receitas da educa|sustentabilidade econ[ôo]mico|trabalho t[ée]cnico social|gest[ãa]o de seguran[çc]a|"
                          r"pronunciamentos administrativos|pessoa idosa|velhice", re.I)
# Achado 28/12 (BA): serviço administrativo em qualquer categoria (vida funcional, acervo de documentos) e mobiliário.
ADMIN_GERAL = re.compile(r"vida funcional|gest[ãa]o (eletr[ôo]nica )?(de |do )?acervo|gest[ãa]o documental|digitaliza[çc][ãa]o (de|do|dos|das) (documento|acervo|arquivo|processo|pasta)", re.I)
BANCO = re.compile(r"caixa econ[ôo]mica federal|banco do brasil|banco do nordeste|\bbradesco\b|\bita[úu] unibanco\b|\bsantander\b", re.I)
MOBILIARIO = re.compile(r"\b(aquisi[çc][ãa]o|fornecimento) (eventual )?de mobili[áa]rio", re.I)
SOLUCAO_NO_MOBILIARIO = re.compile(r"rob[óo]tic|maker|laborat[óo]rio|kits? (pedag|did[áa]t)|tecnol[óo]gic", re.I)
# Cursos para os alunos (profissionalizante, preparatório, idioma): educação, mas não formação de professor; grupo à parte.
CURSO_ALUNO = re.compile(r"profissionaliz|qualifica[çc][ãa]o profissional|aperfei[çc]oamento profissional para (os )?alunos|capacita[çc][ãa]o profissional|"
                         r"pr[ée]-?vestibular|preparat[óo]rio|prepara[çc][ãa]o para exame|curso t[ée]cnico|forma[çc][ãa]o inicial e continuada|\bfic\b|"
                         r"idioma|interc[âa]mbio|cursos? t[ée]cnicos", re.I)
EDU_OBJETO = re.compile(r"escol|ensino|educa|aluno|estudante|professor|docente|pedag|did[áa]tic|alfabetiza|aprendiza|creche|turma", re.I)

# Agrupamento do mercado para o EduTrilha (plataforma com tutor e banco de questões, formação, material, acompanhamento).
GRUPO = {
    "formação de professores": "formação e acompanhamento",
    "assessoria, mentoria e cursos": "formação e acompanhamento",
    "alfabetização e reforço": "formação e acompanhamento",
    "programa pedagógico": "programa pedagógico (projetos, kits)",
    "sistema de ensino, apostila e livro": "material didático e sistema de ensino",
    "avaliação e simulado": "avaliação, simulado e questões",
    "plataforma e conteúdo digital": "plataforma e conteúdo digital",
    "software: educação": "software de gestão escolar",
    "robótica e tecnologia": "robótica e equipamento",
    "material escolar": "material escolar (consumo)",
}
CONCORRE = ["formação e acompanhamento", "material didático e sistema de ensino", "avaliação, simulado e questões",
            "plataforma e conteúdo digital", "programa pedagógico (projetos, kits)"]

# Produto pela descrição do item (o item de uma compra pedagógica traz muito ruído: papelaria, buffet, equipamento).
PRODUTOS = [
    ("banco de questões, simulado e avaliação", r"banco de quest|simulado|avalia[çc][ãa]o (diagn|extern|da aprend|digital|online|educacional)|caderno de (prova|quest)|saeb"),
    ("plataforma e licença digital", r"licen[çc]a|plataforma|assinatura|acesso (a|à|ao) (plataforma|portal|ambiente)|conte[úu]do digital|aplicativo"),
    ("formação de professores", r"forma[çc][ãa]o (continuada|de prof|docente|pedag)|capacita[çc][ãa]o (de|dos|para) (prof|docen|gestor|coorden)|curso de forma|"
                                r"oficinas? pedag|assessoria pedag|consultoria pedag|acompanhamento pedag|mentoria|tutoria"),
    ("livro didático, apostila e sistema de ensino", r"livro did|apostila|sistema (estruturado )?de ensino|material did[áa]tico|cole[çc][ãa]o did|caderno de ativ|m[óo]dulo did|livro do (aluno|professor)"),
    ("livro paradidático e literatura", r"paradid|literat|liter[áa]ri|acervo|livro"),
    ("kit pedagógico do aluno", r"kit (do aluno|pedag|did|educa|de alfabet)"),
    ("robótica", r"rob[óo]tic"),
]
NAO_PRODUTO = re.compile(r"mesa|lousa|tablet|equipamento|tela |televis|projetor|coffee|buffet|lanche|hosped|hotel|geladeira|computador|notebook|impressora|abra[çc]adeira|percevejo|camisa|"
                         r"mochila|l[áa]pis|apontador|tinta|papel|prendedor|loca[çc][ãa]o|protocolo|agenda", re.I)
UNIDADES = [("aluno", r"^alunos?$|aluno/ano|por aluno"), ("kit", r"^kits?"), ("hora", r"^h(ora)?s?$|^h/?a$|hora|^h\.?a\.?$"),
            ("mês", r"^m[êe]s|mensal"), ("participante", r"professor|participante|cursista|pessoa|inscri"),
            ("licença", r"licen"), ("ano", r"^ano|anual"), ("unidade", r"^u|^1$|^und|^pe[çc]a|^exemplar|^livro")]


def unidade_de(u: str | None) -> str:
    u = (u or "").strip().lower()
    for nome, p in UNIDADES:
        if re.search(p, u):
            return nome
    return "outra"


# ---------------------------------------------------------------- formatação
def reais(v) -> str:
    if v is None:
        return "—"
    v = float(v)
    s = "-" if v < 0 else ""
    v = abs(v)
    if v >= 1e6:
        return s + f"R$ {v / 1e6:,.1f} mi".replace(",", "X").replace(".", ",").replace("X", ".")
    if v >= 1e3:
        return s + f"R$ {v / 1e3:,.0f} mil".replace(",", ".")
    return s + f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def num(v, casas=0) -> str:
    return "—" if v is None else f"{float(v):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(a, b) -> str:
    return "—" if not b else f"{100 * a / b:.0f}%"


def tabela(cab, linhas) -> str:
    out = ["| " + " | ".join(cab) + " |", "|" + "|".join("---" for _ in cab) + "|"]
    out += ["| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in l) + " |" for l in linhas]
    return "\n".join(out) + "\n"


def quartis(v):
    v = sorted(x for x in v if x is not None)
    if not v:
        return None, None, None
    if len(v) < 4:
        return v[0], statistics.median(v), v[-1]
    q = statistics.quantiles(v, n=4)
    return q[0], q[1], q[2]


def sem_disputa(c) -> bool:
    return c["modalidade"] in ("Dispensa", "Inexigibilidade")


# ---------------------------------------------------------------- dados
def ultimo(cur, cod, indicador):
    cur.execute("""SELECT DISTINCT ON (codigo_ibge) codigo_ibge, ano_referencia, valor::float8 v FROM observatorio.contexto_municipio
                   WHERE indicador=%s AND codigo_ibge BETWEEN %s AND %s ORDER BY codigo_ibge, ano_referencia DESC""",
                [indicador, cod * 100000, cod * 100000 + 99999])
    return {r["codigo_ibge"]: (r["ano_referencia"], r["v"]) for r in cur.fetchall()}


def carregar_banco(cur, sigla):
    d = {}
    cur.execute("SELECT codigo_ibge::int c, nome FROM observatorio.ufs WHERE sigla=%s", [sigla])
    r = cur.fetchone()
    d["cod"], d["estado"] = r["c"], r["nome"]
    cod = d["cod"]
    cur.execute("SELECT codigo_ibge, nome FROM observatorio.municipios WHERE uf=%s", [sigla])
    d["nomes"] = {r["codigo_ibge"]: r["nome"] for r in cur.fetchall()}
    for k, ind in [("mat", "matriculas_basica_municipal"), ("pop", "populacao"), ("fundeb", "receita_educacao_fundeb"),
                   ("icms_nota", "icms_nota_educacional"), ("icms_est", "icms_educacional_estimado"),
                   ("icms_parte", "icms_educacional_parte_percentual"), ("icms_passo", "icms_valor_de_um_passo_da_nota"),
                   ("mde", "receita_base_mde")]:
        d[k] = ultimo(cur, cod, ind)
    cur.execute("""SELECT indicador, codigo_ibge, ano_referencia a, valor::float8 v FROM observatorio.contexto_municipio
                   WHERE indicador='icms_nota_educacional' AND codigo_ibge BETWEEN %s AND %s""", [cod * 100000, cod * 100000 + 99999])
    d["icms_hist"] = defaultdict(dict)
    for r in cur.fetchall():
        d["icms_hist"][r["codigo_ibge"]][r["a"]] = r["v"]
    cur.execute("SELECT * FROM observatorio.icms_educacional_regra WHERE uf=%s ORDER BY ano DESC LIMIT 1", [sigla])
    d["regra"] = cur.fetchone()
    cur.execute("""SELECT codigo_ibge, ano, valor::float8 v, previsto, cumpriu_condicoes, falhas, ganhou_aprendizagem, ganhou_permanencia
                   FROM observatorio.vaar_da_rede WHERE codigo_ibge BETWEEN %s AND %s""", [cod * 100000, cod * 100000 + 99999])
    d["vaar"] = defaultdict(dict)
    for r in cur.fetchall():
        d["vaar"][r["codigo_ibge"]][r["ano"]] = dict(r)
    cur.execute("SELECT codigo_ibge, decisao FROM staging.fnde_vaar WHERE uf=%s AND ano_referencia=2027", [sigla])
    d["vaar27"] = {r["codigo_ibge"]: r["decisao"] for r in cur.fetchall()}
    d["ideb"] = {}
    for etapa in ("ANOS_INICIAIS", "ANOS_FINAIS"):
        cur.execute("""SELECT DISTINCT ON (codigo_ibge) codigo_ibge, edicao, ideb::float8 i FROM observatorio.ideb_do_municipio
                       WHERE rede='MUNICIPAL' AND etapa=%s AND ideb IS NOT NULL AND codigo_ibge BETWEEN %s AND %s
                       ORDER BY codigo_ibge, edicao DESC""", [etapa, cod * 100000, cod * 100000 + 99999])
        d["ideb"][etapa] = {r["codigo_ibge"]: (r["edicao"], r["i"]) for r in cur.fetchall()}
    cur.execute("""SELECT etapa, edicao, ideb::float8 i FROM observatorio.ideb_do_territorio WHERE nivel='BRASIL' AND rede='MUNICIPAL' AND ideb IS NOT NULL""")
    d["ideb_br"] = {(r["etapa"], r["edicao"]): r["i"] for r in cur.fetchall()}
    return d


def classificar(c, mat) -> str:
    """'ok' ou o motivo de ficar fora da soma."""
    cat = c.get("categoria") or ""
    if cat.startswith("software:") and cat != "software: educação":
        return "software de outra área (saúde, tributos, folha…)"
    un = f"{c.get('unidade') or ''} {c.get('orgao') or ''}"
    if UNIDADE_SUPERIOR.search(un):
        return "ensino superior, conservatório ou autarquia fora da rede"
    obj = c.get("objeto") or ""
    u = c.get("unidade") or ""
    if not UNIDADE_EDU.search(u) and (UNIDADE_SAUDE.search(u) or (UNIDADE_OUTRA.search(u) and not PARA_A_REDE.search(obj))):
        return "comprado por unidade de outra área (saúde, assistência, cultura…)"
    # "pessoa jurídica" no objeto não é serviço jurídico (Pilar/AL, jornada pedagógica, 27/12)
    fora = OBJETO_FORA.search(re.sub(r"pessoas? jur[íi]dicas?", " ", obj, flags=re.I)) or OBJETO_FORA.search(c.get("fornecedor") or "")
    if fora and not (fora.group(0).lower().startswith("hospedagem") and HOSPEDAGEM_TI.search(obj)):
        return "objeto não é solução educacional (show, hotel, buffet, aluguel, serviço jurídico)"
    if BANCO.search(c.get("fornecedor") or ""):
        return "fornecedor é banco (boleto, cartão, pagamento ou registro errado no PNCP)"
    if ADMIN_GERAL.search(obj):
        return "serviço administrativo ou de outra área (contábil, licitação, RH, convênios, engenharia, energia)"
    if MOBILIARIO.search(obj) and not SOLUCAO_NO_MOBILIARIO.search(obj):
        return "mobiliário (mesa, cadeira, armário): não é solução educacional"
    if cat == "assessoria, mentoria e cursos" and OBJETO_ADMIN.search(obj):
        return "serviço administrativo ou de outra área (contábil, licitação, RH, convênios, engenharia, energia)"
    if not UNIDADE_EDU.search(un) and not EDU_OBJETO.search(obj):
        return "unidade genérica e objeto sem menção à educação"
    if c.get("valor") is None:
        return "sem valor homologado (aberta, sem resultado ou cancelada)"
    m = mat.get(c["codigo_ibge"], (0, None))[1] if c.get("esfera") == "municipal" else None
    if m and c["valor"] / m > POR_ALUNO_MAX:
        return f"valor fora do comum (mais de R$ {POR_ALUNO_MAX:,.0f} por aluno da rede): a conferir".replace(",", ".")
    return "ok"


def limpar_objeto(c, n=170) -> str:
    t = CPF.sub("[CPF]", c.get("objeto") or "")
    t = re.sub(r"\b(autor(a|es|as)?|autoria|organiza[çc][ãa]o|ilustra[çc][ãa]o|ilustrador(a)?)\s*(\(a\))?\s*[:\-]\s*[^,;.|]+", "[autor]", t, flags=re.I)
    t = re.sub(r"\b([Aa]utor(?:a|es|as)?|AUTOR(?:A|ES|AS)?|[Aa]utoria|AUTORIA)\s+(?:(?:d[aeo]s?|D[AEO]S?)\s+)?"
               r"[A-ZÀ-Ú][A-Za-zÀ-ú]+(?:\s+(?:(?:d[aeo]s?|D[AEO]S?|e|E)\s+)?[A-ZÀ-Ú][A-Za-zÀ-ú]+)+", r"\1 [autor]", t)
    bruto = c.get("fornecedor")
    if bruto and fornecedor_publico(bruto) == "empresa individual":
        t = re.sub(re.escape(bruto.strip()), "[empresa individual]", t, flags=re.I)
        base = re.sub(r"\s*[-–]?\s*(ME|EPP|EIRELI|MEI)\.?$", "", bruto.strip(), flags=re.I)
        if len(base) > 8:
            t = re.sub(re.escape(base), "[empresa individual]", t, flags=re.I)
    t = re.sub(r"\s+", " ", t).strip()
    return t[:n] + ("…" if len(t) > n else "")


# ---------------------------------------------------------------- geração
def gerar(d, compras, sigla, arquivo) -> str:
    nomes, mat = d["nomes"], d["mat"]
    for c in compras:
        c["filtro"] = classificar(c, mat)
        c["grupo"] = GRUPO.get(c.get("categoria"), c.get("categoria"))
        if c.get("categoria") == "assessoria, mentoria e cursos" and CURSO_ALUNO.search(c.get("objeto") or ""):
            c["grupo"] = "cursos para alunos (profissionalizante, preparatório)"
        c["pub"] = fornecedor_publico(c.get("fornecedor"))
        c["quem"] = "Secretaria estadual" if c.get("esfera") == "estadual" else nomes.get(c["codigo_ibge"], c.get("municipio"))
    # Achado 28/12 (BA): a mesma compra publicada duas vezes no PNCP (mesma empresa, rede, ano e valor ao centavo, R$ 500 mil
    # ou mais) conta uma vez só; a primeira pelo número de controle fica.
    vistos = set()
    for c in sorted(compras, key=lambda c: c.get("controle") or ""):
        if c["filtro"] != "ok" or not c.get("cnpj") or (c.get("valor") or 0) < 500000:
            continue
        k = (c["cnpj"], c.get("codigo_ibge"), c.get("ano"), round(float(c["valor"]), 2))
        if k in vistos:
            c["filtro"] = "compra repetida no PNCP (mesma empresa, rede, ano e valor): contada uma vez"
        vistos.add(k)
    ok = [c for c in compras if c["filtro"] == "ok" and c.get("ano") in ANOS]
    mun = [c for c in ok if c.get("esfera") == "municipal"]
    est = [c for c in ok if c.get("esfera") == "estadual"]
    hoje = date.today()
    P = []
    w = P.append

    w(f"# Especialista em oportunidade: {d['estado']} ({sigla})\n")
    w(f"> **Base interna da equipe do EduTrilha.** Não é para o gestor da rede. Responde: quem compra o quê, quem vende para várias "
      f"redes (concorrentes), o que se vende e por quanto, quem perdeu dinheiro com o VAAR e o ICMS educacional, e onde o EduTrilha "
      f"cabe e a que preço. Gerado em {hoje:%d/%m/%Y} por `specs/20261225-1800-mercado-pe-se-pb-rn/scripts/especialista_mercado.py "
      f"--uf {sigla}`. Regenerar quando chegar compra nova. Como ler e regras: [README.md](README.md).\n")
    w("**Fato** é número com fonte e ano. **Leitura** (marcada com 💡) é interpretação ou hipótese para conversar, não dado.\n")

    # ------------------------------------------------ 0. cobertura
    w("## 0. Cobertura e filtro\n")
    anos_c = Counter(c.get("ano") for c in compras)
    w(f"- **Compras**: PNCP, arquivo `{arquivo.name}`, {len(compras)} linhas (compra × fornecedor), "
      f"{len({c['codigo_ibge'] for c in compras if c.get('esfera') == 'municipal'})} redes municipais e a secretaria estadual. "
      f"Por ano: " + ", ".join(f"{a}: {anos_c[a]}" for a in sorted(anos_c) if a) + ". "
      "2023 quase não aparece: o PNCP só virou obrigatório para os municípios em 2024. 2026 vai até a data da coleta (dezembro).\n"
      "- **Valor** é o homologado ou contratado, não o pago.\n"
      "- **Fora da coleta**: merenda, transporte escolar, obra, uniforme e limpeza (o coletor não guarda). Compra feita fora do PNCP "
      "(portal próprio, empenho sem processo) também não aparece.\n"
      "- **VAAR**: FNDE, valor de 2023 a 2025, previsto de 2026, habilitação de 2027 com motivo. **ICMS**: portaria do estado "
      "(ver seção 5). **Ideb**: rede municipal, última edição. **Matrículas**: rede municipal, Censo Escolar.\n")
    motivos = Counter(c["filtro"] for c in compras)
    val = defaultdict(float)
    for c in compras:
        val[c["filtro"]] += c.get("valor") or 0
    w("Filtro do que é educação (o que ficou fora da soma, por camada):\n")
    w(tabela(["Camada", "Linhas", "Valor"], [[k, motivos[k], reais(val[k]) if k != "sem valor homologado (aberta, sem resultado ou cancelada)" else "—"]
                                             for k in sorted(motivos, key=lambda k: -val[k])]))
    w(f"**Entram nas contas: {len(ok)} linhas de {ANOS[0]} a {ANOS[-1]}, {reais(sum(c['valor'] for c in ok))}** "
      f"({reais(sum(c['valor'] for c in mun))} das prefeituras e {reais(sum(c['valor'] for c in est))} da secretaria estadual).\n")
    conferir = sorted((c for c in compras if c["filtro"].startswith("valor fora")), key=lambda c: -c["valor"])
    if conferir:
        w("Valores fora do comum (fora da soma; quase sempre erro de digitação, conferir no link):\n")
        w(tabela(["Rede", "Ano", "Valor publicado", "Matrículas", "Objeto", "Link"],
                 [[c["quem"], c["ano"], reais(c["valor"]), num(mat.get(c["codigo_ibge"], (0, None))[1]), limpar_objeto(c, 110), c["link"]] for c in conferir[:15]]))

    # ------------------------------------------------ 1. resumo
    por_ano = {a: sum(c["valor"] for c in mun if c["ano"] == a) for a in ANOS}
    redes_ano = {a: len({c["codigo_ibge"] for c in mun if c["ano"] == a}) for a in ANOS}
    alvo = [c for c in mun if c["grupo"] in CONCORRE]
    w("## 1. Resumo\n")
    w("**Fatos**\n")
    linhas = [f"- Prefeituras de {sigla}, compras de educação no PNCP: " + "; ".join(f"{a}: {reais(por_ano[a])} ({redes_ano[a]} redes)" for a in ANOS) + "."]
    alvo_ano = {a: sum(c["valor"] for c in alvo if c["ano"] == a) for a in ANOS}
    linhas.append(f"- No que o EduTrilha oferece (formação, material didático, avaliação e questões, plataforma, programa pedagógico): "
                  + "; ".join(f"{a}: {reais(alvo_ano[a])}" for a in ANOS) + ".")
    linhas.append(f"- Sem disputa (dispensa ou inexigibilidade): {pct(sum(c['valor'] for c in alvo if sem_disputa(c)), sum(c['valor'] for c in alvo))} "
                  f"do valor nessas categorias.")
    w("\n".join(linhas) + "\n")
    resumo_pos = len(P)  # o resto do resumo entra depois de calcular VAAR e ICMS

    # ------------------------------------------------ 2. quem compra
    w("## 2. Quem compra\n")
    w("### Por esfera e ano\n")
    w(tabela(["Esfera"] + [str(a) for a in ANOS] + ["Total"],
             [["Prefeituras"] + [reais(por_ano[a]) for a in ANOS] + [reais(sum(por_ano.values()))],
              ["Secretaria estadual"] + [reais(sum(c["valor"] for c in est if c["ano"] == a)) for a in ANOS] + [reais(sum(c["valor"] for c in est))]]))
    rede = defaultdict(lambda: defaultdict(float))
    for c in mun:
        rede[c["codigo_ibge"]][c["ano"]] += c["valor"]
    top = sorted(rede, key=lambda k: -sum(rede[k].values()))[:30]
    w("### As 30 redes que mais compraram (2023–2026)\n")
    w(tabela(["Rede", "Matrículas"] + [str(a) for a in ANOS] + ["Total", "R$ por aluno/ano (média 2024–26)"],
             [[nomes.get(k, k), num(mat.get(k, (0, None))[1])] + [reais(rede[k].get(a)) if rede[k].get(a) else "—" for a in ANOS]
              + [reais(sum(rede[k].values())), reais(sum(rede[k].get(a, 0) for a in (2024, 2025, 2026)) / 3 / mat[k][1]) if mat.get(k, (0, 0))[1] else "—"]
              for k in top]))
    nunca = [k for k in nomes if k not in rede]
    w(f"{len(nunca)} de {len(nomes)} redes não têm compra de educação no PNCP de 2023 a 2026 (anexo).\n")
    w("### Secretaria estadual: maiores compras\n")
    w(tabela(["Ano", "Valor", "Tipo", "Fornecedor", "Modalidade", "Objeto"],
             [[c["ano"], reais(c["valor"]), c["grupo"], c["pub"] or "—", c["modalidade"], limpar_objeto(c, 120)]
              for c in sorted(est, key=lambda c: -c["valor"])[:12]]))

    # ------------------------------------------------ 3. concorrentes
    w("## 3. Quem vende para várias redes (concorrentes)\n")
    forn = {}
    for c in ok:
        if not c["pub"] or c["pub"] == "pessoa física":
            continue
        k = (c.get("cnpj") or "")[:8] or c["pub"]
        f = forn.setdefault(k, {"nome": c["pub"], "cnpj": c.get("cnpj"), "v": 0.0, "n": 0, "redes": defaultdict(float), "grupos": defaultdict(float),
                                "anos": set(), "sd": 0.0, "ata": 0, "ind": c["pub"] == "empresa individual"})
        f["v"] += c["valor"]; f["n"] += 1; f["redes"][c["quem"]] += c["valor"]; f["grupos"][c["grupo"]] += c["valor"]; f["anos"].add(c["ano"])
        f["sd"] += c["valor"] if sem_disputa(c) else 0
        f["ata"] += 1 if (c.get("ata_de_registro") or re.search(r"ades[ãa]o", c.get("objeto") or "", re.I)) else 0
    varios = sorted((f for f in forn.values() if len(f["redes"]) >= 2), key=lambda f: (-len(f["redes"]), -f["v"]))
    w(f"**Fato**: {len(forn)} fornecedores com CNPJ venderam; {len(varios)} venderam para 2 redes ou mais. Ordem: número de redes, depois valor. "
      "Empresa com nome de pessoa aparece como \"empresa individual\", sem CNPJ.\n")
    w(tabela(["Fornecedor", "CNPJ", "Redes", "Valor", "Compras", "Anos", "O que vende (valor)", "Sem disputa", "Ata ou adesão", "Maiores clientes"],
             [[f["nome"], "—" if f["ind"] else (f["cnpj"] or "—"), len(f["redes"]), reais(f["v"]), f["n"], f"{min(f['anos'])}–{max(f['anos'])}",
               "; ".join(f"{g} {reais(v)}" for g, v in sorted(f["grupos"].items(), key=lambda kv: -kv[1])[:3]), pct(f["sd"], f["v"]), f["ata"],
               ", ".join(r for r, _ in sorted(f["redes"].items(), key=lambda kv: -kv[1])[:4])]
              for f in varios[:45]]))
    w("### Os maiores por tipo de solução (concorrência direta do EduTrilha)\n")
    for g in CONCORRE:
        rg = defaultdict(set)
        for c in ok:
            if c["grupo"] == g and c["pub"] and c["pub"] != "pessoa física":
                rg[(c.get("cnpj") or "")[:8] or c["pub"]].add(c["quem"])
        fg = sorted(((k, f, f["grupos"].get(g, 0)) for k, f in forn.items() if f["grupos"].get(g)), key=lambda x: -x[2])[:8]
        tot = sum(c["valor"] for c in ok if c["grupo"] == g)
        top3 = sum(v for _, _, v in fg[:3])
        w(f"**{g}** ({reais(tot)}; os 3 maiores têm {pct(top3, tot)}): " + "; ".join(
            f"{f['nome']} {reais(v)} ({len(rg[k])} {'rede' if len(rg[k]) == 1 else 'redes'}: {', '.join(sorted(rg[k])[:3])}{'…' if len(rg[k]) > 3 else ''})"
            for k, f, v in fg) + ".\n")

    # ------------------------------------------------ 4. o que se vende
    w("## 4. O que se vende\n")
    w("### Por tipo de solução e ano (prefeituras)\n")
    grupos = sorted({c["grupo"] for c in mun}, key=lambda g: -sum(c["valor"] for c in mun if c["grupo"] == g))
    linhas = []
    for g in grupos:
        cs = [c for c in mun if c["grupo"] == g]
        va = {a: sum(c["valor"] for c in cs if c["ano"] == a) for a in ANOS}
        tend = "—" if not va[2024] else f"{100 * (va[2026] / va[2024] - 1):+.0f}%"
        r25 = {c["codigo_ibge"] for c in cs if c["ano"] in (2025, 2026)}
        porm = [sum(c["valor"] for c in cs if c["codigo_ibge"] == k and c["ano"] == 2025) / mat[k][1] for k in {c["codigo_ibge"] for c in cs if c["ano"] == 2025} if mat.get(k, (0, 0))[1]]
        linhas.append([("**" + g + "**") if g in CONCORRE else g] + [reais(va[a]) for a in ANOS] + [tend, len(r25), reais(statistics.median(porm)) if porm else "—",
                       pct(sum(c["valor"] for c in cs if sem_disputa(c)), sum(c["valor"] for c in cs))])
    w(tabela(["Tipo (em negrito: o EduTrilha oferece)"] + [str(a) for a in ANOS] + ["2026 contra 2024", "Redes que compraram em 2025–26",
                                                                              "R$ por aluno em 2025 (mediana de quem comprou)", "Sem disputa"], linhas))
    w("### Os 20 maiores contratos (prefeituras e estado)\n")
    w(tabela(["Rede", "Ano", "Valor", "Tipo", "Fornecedor", "Modalidade", "Objeto", "Link"],
             [[c["quem"], c["ano"], reais(c["valor"]), c["grupo"], c["pub"] or "—", c["modalidade"], limpar_objeto(c, 140), c["link"]]
              for c in sorted(ok, key=lambda c: -c["valor"])[:20]]))

    # preço unitário por produto
    w("### Preço unitário por produto (itens das compras que entraram)\n")
    w("Produto lido na descrição de cada item (papelaria, buffet, equipamento e aluguel ficam fora). Quartis do preço unitário homologado: "
      "25% pagaram até o primeiro número, metade até o do meio, 75% até o último. Só combinações com 5 itens ou mais.\n")
    itens = defaultdict(list)
    for c in ok:
        for i in c.get("itens") or []:
            desc = i.get("descricao") or ""
            vu = i.get("valor_unitario")
            if not vu or NAO_PRODUTO.search(desc):
                continue
            for nome, p in PRODUTOS:
                if re.search(p, desc, re.I):
                    itens[(nome, unidade_de(i.get("unidade")))].append((vu, c["quem"], desc[:70]))
                    break
    linhas = []
    for (nome, un), l in sorted(itens.items(), key=lambda kv: (kv[0][0], -len(kv[1]))):
        if len(l) < 5 or un == "outra" or (nome.startswith(("livro", "kit")) and un in ("hora", "mês")):
            continue
        q = quartis([x[0] for x in l])
        ex = sorted(l, key=lambda x: abs(x[0] - q[1]))[0]
        linhas.append([nome, un, len(l), len({x[1] for x in l}), f"{reais(q[0])} / {reais(q[1])} / {reais(q[2])}", ex[2]])
    w(tabela(["Produto", "Unidade", "Itens", "Redes", "Preço unitário (25% / mediana / 75%)", "Exemplo perto da mediana"], linhas))

    # pipeline
    feitas = {(c["quem"], (c.get("objeto") or "")[:60].lower()) for c in ok}
    aberta, vistas = [], set()
    for c in compras:
        if not (c["filtro"].startswith("sem valor") and c.get("ano") == 2026 and (c.get("situacao") or "").startswith("Divulgada")
                and (c.get("valor_estimado") or 0) > 0 and GRUPO.get(c.get("categoria")) in CONCORRE):
            continue
        chave = (c["quem"], (c.get("objeto") or "")[:60].lower())
        if chave in feitas or chave in vistas:  # republicação da mesma compra, ou já homologada noutra linha
            continue
        vistas.add(chave)
        aberta.append(c)
    if aberta:
        w("### Compras de 2026 sem resultado publicado (possível janela)\n")
        w(f"**Fato**: {len(aberta)} compras de 2026 nas categorias do EduTrilha estão no PNCP sem fornecedor nem valor homologado, "
          f"{reais(sum(c['valor_estimado'] for c in aberta))} estimados. Podem estar em andamento, desertas ou só sem atualização: conferir no link.\n")
        w(tabela(["Rede", "Publicada", "Estimado", "Tipo", "Modalidade", "Objeto", "Link"],
                 [[c["quem"], c.get("publicada"), reais(c["valor_estimado"]), GRUPO.get(c["categoria"]), c["modalidade"], limpar_objeto(c, 120), c["link"]]
                  for c in sorted(aberta, key=lambda c: -c["valor_estimado"])[:20]]))

    # ------------------------------------------------ 5. quem perde dinheiro
    w("## 5. Quem perdeu dinheiro\n")
    # VAAR
    w("### 5a. VAAR do Fundeb\n")
    w("O VAAR é a parte do Fundeb paga pela União a quem cumpre condições (I: diretor escolhido por mérito ou consulta; II: 80% dos alunos no "
      "Saeb; III: reduzir a desigualdade de aprendizagem; IV: regime de colaboração com o estado; V: currículo pela BNCC) e melhora "
      "aprendizagem e atendimento. Quem não se habilita fica sem nada no ano.\n")
    vaar = d["vaar"]
    ano_v = [2023, 2024, 2025, 2026, 2027]
    receb = {a: {k: vaar[k][a]["v"] for k in vaar if a in vaar[k] and vaar[k][a]["v"]} for a in ano_v}
    # VAAR por matrícula de quem recebeu, por ano (base da estimativa de perda)
    por_mat = {}
    for a in ano_v:
        l = [v / mat[k][1] for k, v in receb[a].items() if mat.get(k, (0, 0))[1]]
        por_mat[a] = statistics.median(l) if l else None
    por_mat[2027] = por_mat[2026]
    falhas_ano = {a: Counter(f for k in vaar if a in vaar[k] and not receb[a].get(k) for f in (vaar[k][a].get("falhas") or [])) for a in ano_v}
    w("**Fatos** (FNDE):\n")
    w(tabela(["Ano", "Redes que receberam", "Valor", "Redes sem VAAR", "Condição que mais falhou", "VAAR por matrícula de quem recebeu (mediana)"],
             [[f"{a}{' (previsto)' if a == 2026 else ' (habilitação)' if a == 2027 else ''}", len(receb[a]) if a != 2027 else sum(1 for x in d["vaar27"].values() if x.startswith("Habilitado")),
               reais(sum(receb[a].values())) if a != 2027 else "—",
               len(nomes) - (len(receb[a]) if a != 2027 else sum(1 for x in d["vaar27"].values() if x.startswith("Habilitado"))),
               ", ".join(f"{f} ({n})" for f, n in falhas_ano[a].most_common(3)) or "—", reais(por_mat[a])] for a in ano_v]))
    perdas = {}
    for k in nomes:
        m = mat.get(k, (0, None))[1]
        anos_sem = []
        for a in ano_v:
            if a == 2027:
                dec = d["vaar27"].get(k)
                if dec and dec.startswith("Não"):
                    anos_sem.append(a)
            elif not receb[a].get(k):
                anos_sem.append(a)
        teve = [a for a in ano_v[:4] if receb[a].get(k)]
        # perda estimada: anos sem VAAR depois do primeiro ano em que a rede recebeu (perdeu o que já tinha) e anos de 2025 em
        # diante (regra atual, todas as redes concorrem). Conservadora: o último VAAR que a própria rede recebeu antes do ano
        # (ou o primeiro, se o ano é anterior); quem nunca recebeu, mediana por matrícula de quem recebeu no ano × matrículas.
        est_anos = [a for a in anos_sem if (teve and a > min(teve)) or a >= 2025]

        def base(a):
            if teve:
                antes = [x for x in teve if x < a]
                return receb[max(antes) if antes else min(teve)][k]
            return (por_mat[a] or 0) * (m or 0)
        por_ano = {a: base(a) for a in est_anos}
        est = sum(por_ano.values())
        perdeu_o_que_tinha = [a for a in anos_sem if teve and a > min(teve)]
        perdas[k] = {"sem": anos_sem, "teve": teve, "est": est, "est_anos": est_anos, "perdeu": perdeu_o_que_tinha, "por_ano": por_ano}
    w("**Quem perdeu o VAAR que já recebia** (recebeu num ano e ficou sem em ano seguinte). Perda estimada, conservadora: o último VAAR que a "
      "própria rede recebeu, repetido em cada ano sem (o VAAR do estado quase dobrou de 2024 para 2026, então a perda real tende a ser maior). "
      "Quem nunca recebeu: mediana do VAAR por matrícula de quem recebeu no ano × matrículas da rede. 💡 Estimativa, não dado.\n")
    lista = sorted((k for k in nomes if perdas[k]["perdeu"]), key=lambda k: -perdas[k]["est"])

    def motivo(k, a):
        if a == 2027:
            return (d["vaar27"].get(k) or "").replace("Não Habilitado .", "").strip()
        f = (vaar[k].get(a) or {}).get("falhas")
        return ("falhou " + ", ".join(f)) if f else ("sem dado do motivo" if a < 2025 else "não ganhou aprendizagem nem atendimento")
    w(tabela(["Rede", "Matrículas", "2023", "2024", "2025", "2026 (previsto)", "2027", "Por quê (último ano sem)", "Perda estimada 2023–27"],
             [[nomes[k], num(mat.get(k, (0, None))[1])] + [reais(receb[a].get(k)) if receb[a].get(k) else "**sem**" for a in ano_v[:4]]
              + ["não habilitado" if 2027 in perdas[k]["sem"] else "habilitado", motivo(k, perdas[k]["sem"][-1]), reais(perdas[k]["est"])] for k in lista]))
    nunca_v = sorted((k for k in nomes if not perdas[k]["teve"] and mat.get(k, (0, 0))[1]), key=lambda k: -perdas[k]["est"])
    w(f"**Nunca recebeu de 2023 a 2026**: {len(nunca_v)} redes. As 25 maiores pela perda estimada de 2025 a 2027:\n")
    w(tabela(["Rede", "Matrículas", "Por quê em 2025", "Por quê em 2026", "2027", "Perda estimada 2025–27"],
             [[nomes[k], num(mat[k][1]), motivo(k, 2025), motivo(k, 2026), "não habilitado" if 2027 in perdas[k]["sem"] else "habilitado", reais(perdas[k]["est"])]
              for k in nunca_v[:25]]))
    nao27 = sorted((k for k in nomes if 2027 in perdas[k]["sem"]), key=lambda k: nomes[k])
    w(f"**Não habilitadas para 2027** ({len(nao27)}): " + "; ".join(f"{nomes[k]} ({motivo(k, 2027).lower()})" for k in nao27) + ".\n")

    # ICMS
    w("### 5b. ICMS educacional\n")
    regra = d["regra"]
    nota, passo, estim, parte = d["icms_nota"], d["icms_passo"], d["icms_est"], d["icms_parte"]
    gap = {}
    if regra and nota:
        media = sum(v for _, v in nota.values()) / len(nota)
        anos_icms = sorted({a for _, (a, _) in nota.items()})
        w(f"**Regra (fato)**: {regra['lei']}. Índice {regra['indice_nome']} ({regra['indice_sigla']}), {num(regra['parte_da_cota_percentual'])}% da cota "
          f"municipal do ICMS, ano {regra['ano']}. Fonte: {regra['fonte']}. O bolo é fixo: o que uma rede ganha, outra perde. "
          f"Um passo = {regra['passo_rotulo'].replace('a participação', 'participação').replace('se ', '')}.\n")
        for k in nota:
            if k in passo and passo[k][1]:
                gap[k] = max(0.0, (media - nota[k][1]) / float(regra["passo"]) * passo[k][1])
        ordem = sorted(nota, key=lambda k: nota[k][1])
        pos = {k: i + 1 for i, k in enumerate(sorted(nota, key=lambda k: -nota[k][1]))}
        abaixo = [k for k in nota if nota[k][1] < media]
        w(f"**Fatos**: {len(abaixo)} de {len(nota)} redes estão abaixo da média do estado no índice educacional. Se todas chegassem à média, "
          f"entrariam {reais(sum(gap.values()))} por ano nessas redes (dinheiro que hoje vai para as acima da média).\n")
        queda = []
        for k, h in d["icms_hist"].items():
            if len(h) >= 2:
                a0, a1 = min(h), max(h)
                if h[a1] < h[a0]:
                    queda.append((k, a0, a1, h[a0], h[a1]))
        if len(anos_icms) == 1 and not queda:
            w(f"Só há o ano {anos_icms[0]} no banco: não dá para medir queda da nota ainda.\n")
        elif queda:
            w(f"**Nota em queda** ({len(queda)} redes):\n")
            w(tabela(["Rede", "De", "Para", "Nota antes", "Nota depois"], [[nomes.get(k, k), a0, a1, num(x0, 4), num(x1, 4)] for k, a0, a1, x0, x1 in sorted(queda, key=lambda q: q[4] - q[3])[:25]]))
        w("As 30 redes que mais deixam de ganhar (distância até a média do estado, em R$ por ano):\n")
        w(tabela(["Rede", "Matrículas", "Posição no estado", "Índice educacional", "ICMS educacional estimado", "Parte do ICMS da rede que vem da educação",
                  "Valor de um passo/ano", "Deixa de ganhar até a média/ano"],
                 [[nomes.get(k, k), num(mat.get(k, (0, None))[1]), f"{pos[k]}º de {len(nota)}", num(nota[k][1], 4), reais(estim.get(k, (0, None))[1]),
                   f"{num(parte.get(k, (0, None))[1], 1)}%", reais(passo.get(k, (0, None))[1]), reais(gap.get(k))]
                  for k in sorted(gap, key=lambda k: -gap[k])[:30]]))
    else:
        w("Regra do ICMS educacional ainda não carregada para este estado.\n")

    # ------------------------------------------------ 6. cruzamento e preço
    w("## 6. Cruzamento: quem perde, o que compra, e o preço do EduTrilha\n")
    # R$ por aluno/ano no que o EduTrilha oferece, entre as redes que compraram (2024–26)
    gasto_alvo = defaultdict(lambda: defaultdict(float))
    for c in alvo:
        gasto_alvo[c["codigo_ibge"]][c["ano"]] += c["valor"]
    pa = [sum(v.values()) / len([a for a in (2024, 2025, 2026) if v.get(a)]) / mat[k][1] for k, v in gasto_alvo.items()
          if mat.get(k, (0, 0))[1] and any(v.get(a) for a in (2024, 2025, 2026))]
    q1, q2, q3 = quartis(pa)
    disp = [c["valor"] for c in compras if "75, II" in (c.get("amparo") or "") and c.get("ano") == 2026 and c.get("valor") and c["valor"] <= 70000]
    teto = max(disp) if disp else None
    w("**Parâmetros de preço (fatos do próprio mercado)**\n")
    w(f"- Quanto uma rede de {sigla} que compra gasta por aluno por ano no que o EduTrilha oferece (2024–26, média dos anos com compra): "
      f"25% até {reais(q1)}, metade até {reais(q2)}, 75% até {reais(q3)} ({len(pa)} redes).\n"
      f"- Teto da dispensa por valor (Lei 14.133, art. 75, II), maior valor visto em {sigla} em 2026: {reais(teto)}. Abaixo dele a rede compra "
      "direto, com três orçamentos, sem licitação.\n"
      "- Preço unitário de referência por produto: seção 4 (livro, kit, licença, hora de formação, avaliação).\n")
    w("**Como as redes compram o que o EduTrilha oferece (fato)**:\n")
    amp = defaultdict(float)
    for c in alvo:
        a = c.get("amparo") or ""
        k = ("inexigibilidade: notória especialização ou treinamento (art. 74, III)" if "74, III" in a else
             "inexigibilidade: fornecedor exclusivo (art. 74, I)" if "74, I" in a and "74, II" not in a else
             "inexigibilidade: outra" if c["modalidade"] == "Inexigibilidade" else
             "dispensa por valor (art. 75, II)" if "75, II" in a else
             "dispensa: instituição sem fins lucrativos, pesquisa ou ensino (art. 75, XV)" if "75, XV" in a else
             "dispensa: outra" if c["modalidade"] == "Dispensa" else
             ("pregão por ata de registro de preço ou adesão" if (c.get("ata_de_registro") or re.search(r"ades[ãa]o", c.get("objeto") or "", re.I)) else "pregão ou concorrência"))
        amp[k] += c["valor"]
    tot = sum(amp.values())
    w(tabela(["Caminho", "Valor", "Parte"], [[k, reais(v), pct(v, tot)] for k, v in sorted(amp.items(), key=lambda kv: -kv[1])]))

    w("### Lista de oportunidade\n")
    w("Ordem: dinheiro em jogo por ano = VAAR estimado que a rede deixa de receber (média dos anos sem, 2025–27) + o que deixa de ganhar no ICMS "
      "até a média. Não é nota: cada coluna fica visível. Faixa de preço = matrículas × R$ por aluno do mercado (25% a mediana), "
      "só como parâmetro. R$ por aluno que cabe na dispensa = teto da dispensa ÷ matrículas (abaixo disso, compra direta). "
      "💡 Retorno = dinheiro em jogo ÷ preço do meio da faixa.\n")
    linhas = []
    cesta = {}
    for c in mun:
        if c["ano"] in (2024, 2025, 2026):
            cesta.setdefault(c["codigo_ibge"], defaultdict(float))[c["grupo"]] += c["valor"]
    fprin = {}
    for c in alvo:
        if c["ano"] in (2024, 2025, 2026) and c["pub"]:
            fprin.setdefault(c["codigo_ibge"], defaultdict(float))[c["pub"]] += c["valor"]
    jogo = {}
    for k in nomes:
        p = perdas[k]
        anos_v = [a for a in p["est_anos"] if a >= 2025]
        v_ano = sum(p["por_ano"][a] for a in anos_v) / 3
        jogo[k] = (v_ano, gap.get(k, 0.0))
    alvos = sorted((k for k in nomes if sum(jogo[k]) > 0 and mat.get(k, (0, 0))[1]), key=lambda k: -sum(jogo[k]))
    for k in alvos[:60]:
        m = mat[k][1]
        lo, mid = m * (q1 or 0), m * (q2 or 0)
        ib = d["ideb"]["ANOS_INICIAIS"].get(k)
        br = d["ideb_br"].get(("ANOS_INICIAIS", ib[0])) if ib else None
        ideb = f"{num(ib[1], 1)} ({ib[0]}, {'acima' if br and ib[1] > br else 'abaixo' if br and ib[1] < br else 'na média'} do Brasil)" if ib else "—"
        compra = cesta.get(k, {})
        oque = "; ".join(f"{g} {reais(v)}" for g, v in sorted(compra.items(), key=lambda kv: -kv[1])[:3]) or "nada no PNCP"
        fp = fprin.get(k)
        quem = max(fp, key=fp.get) if fp else "—"
        linhas.append([nomes[k], num(m), reais(jogo[k][0]), reais(jogo[k][1]), "sim" if 2027 in perdas[k]["sem"] else "—", ideb, oque, quem,
                       f"{reais(lo)} a {reais(mid)}", reais(teto / m) if teto else "—", (f"{sum(jogo[k]) / mid:.1f}×".replace(".", ",")) if mid else "—"])
    w(tabela(["Rede", "Matrículas", "VAAR perdido/ano (est.)", "ICMS até a média/ano", "Sem VAAR em 2027", "Ideb anos iniciais",
              "O que comprou 2024–26 (maiores)", "Principal fornecedor no que o EduTrilha oferece", "Faixa de preço/ano", "R$ por aluno/ano que cabe na dispensa", "💡 Retorno"], linhas))

    def sd_g(g):
        cs = [c for c in mun if c["grupo"] == g]
        return pct(sum(c["valor"] for c in cs if sem_disputa(c)), sum(c["valor"] for c in cs))

    # ------------------------------------------------ 7. leituras
    w("## 7. Leituras para a conversa 💡\n")
    w("Hipóteses a partir dos fatos acima, para discutir; não são dado.\n")
    w("- **Argumento por tipo de rede**:\n"
      "  - *Perdeu VAAR pela condição III (desigualdade)*: o problema é aprendizagem medida no Saeb, com recorte por raça e nível socioeconômico. "
      "Oferta: diagnóstico com o banco de questões na plataforma + trilha para os alunos que ficaram para trás + formação do professor em cima do resultado.\n"
      "  - *Perdeu pela condição II (participação no Saeb)*: problema de mobilização e de rotina de prova; simulado periódico na plataforma ajuda "
      "a criar a rotina. Condição I (diretor) e V (BNCC) são de gestão e lei: o EduTrilha não resolve sozinho.\n"
      "  - *Abaixo da média no ICMS*: o índice educacional do estado puxa o resultado de aprendizagem; cada passo tem valor em reais por ano "
      "(seção 5b). O argumento é \"a solução se paga com um passo\".\n"
      "  - *Já compra material ou sistema de ensino de um concorrente*: não disputar o livro; oferecer o acompanhamento que mede se o material "
      "chega à sala (diagnóstico, questões, formação), que o pacote fechado não mostra.\n"
      f"- **Como entrar** (caminhos da seção 6): {pct(sum(v for k, v in amp.items() if k.startswith('pregão')), tot)} do dinheiro passa por pregão (dos quais "
      f"{pct(amp.get('pregão por ata de registro de preço ou adesão', 0), tot)} do total por ata de registro de preço ou adesão a ata de outro ente, "
      f"como consórcio ou associação de municípios, inclusive de fora do estado) e {pct(sum(v for k, v in amp.items() if not k.startswith('pregão')), tot)} "
      f"sem disputa. Sem disputa por tipo: formação {sd_g('formação e acompanhamento')}, material didático {sd_g('material didático e sistema de ensino')}, "
      f"avaliação {sd_g('avaliação, simulado e questões')}, plataforma {sd_g('plataforma e conteúdo digital')}. Caminhos: (1) rede pequena, "
      "proposta abaixo do teto da dispensa; (2) formação e acompanhamento por inexigibilidade, com atestados de resultado; (3) ata de registro de "
      "preço numa rede âncora ou num consórcio, que as outras aderem: é como os concorrentes se espalham.\n"
      "- **Posicionamento**: com formação, material didático e banco de questões, o EduTrilha fica parecido com os pacotes no formato; a diferença "
      "está nos recursos que eles não têm: tutor para o professor, dados da própria rede (VAAR, ICMS, Ideb, finanças) no Observatório, e "
      "acompanhamento com resultado medido. Vender a parte medida separada do material evita o \"pacote fechado\" que a rede não consegue avaliar.\n"
      "- **Preço**: os números da seção 6 são o que o mercado paga hoje, não o preço do EduTrilha. Decisão da equipe.\n")

    # ------------------------------------------------ anexo
    w("## Anexo: ficha curta de cada rede\n")
    linhas = []
    for k in sorted(nomes, key=lambda k: nomes[k]):
        ib = d["ideb"]["ANOS_INICIAIS"].get(k)
        fp = fprin.get(k)
        linhas.append([nomes[k], num(mat.get(k, (0, None))[1])] + [reais(rede[k].get(a)) if rede.get(k, {}).get(a) else "—" for a in ANOS]
                      + [max(fp, key=fp.get) if fp else "—",
                         "".join("✓" if receb[a].get(k) else "·" for a in ano_v[:4]) + ("✓" if 2027 not in perdas[k]["sem"] else "·"),
                         reais(jogo[k][0]), reais(gap.get(k)), f"{num(ib[1], 1)} ({ib[0]})" if ib else "—",
                         f"{reais(mat[k][1] * (q1 or 0))} a {reais(mat[k][1] * (q2 or 0))}" if mat.get(k, (0, 0))[1] else "—"])
    w("VAAR: ✓ recebeu (ou, em 2027, habilitada), · sem, na ordem 2023 2024 2025 2026 2027.\n")
    w(tabela(["Rede", "Matrículas"] + [f"Compras {a}" for a in ANOS] + ["Principal fornecedor", "VAAR 23–27", "VAAR perdido/ano (est.)",
                                                                       "ICMS até a média/ano", "Ideb anos iniciais", "Faixa de preço/ano (mercado)"], linhas))

    # resumo: completar com VAAR, ICMS e oportunidade
    extra = [f"- VAAR: em 2025, {len(nomes) - len(receb[2025])} de {len(nomes)} redes ficaram sem; {len(lista)} perderam o VAAR que já recebiam em algum ano "
             f"de 2024 a 2027; {len(nao27)} não estão habilitadas para 2027.",
             (f"- ICMS: {sum(1 for k in gap if gap[k] > 0)} redes abaixo da média do estado no índice educacional, {reais(sum(gap.values()))} por ano em jogo."
              if gap else "- ICMS: regra não carregada."),
             f"- Preço que o mercado paga no que o EduTrilha oferece: mediana {reais(q2)} por aluno por ano; teto da dispensa {reais(teto)}.",
             "", "**Leitura 💡**: " + ", ".join(nomes[k] for k in alvos[:8]) + " são as redes com mais dinheiro em jogo (seção 6). Os fornecedores "
             "presentes em mais redes estão na seção 3.\n"]
    P.insert(resumo_pos, "\n".join(extra) + "\n")
    return "\n".join(P)


def item_principal(c) -> str:
    """O item de maior valor da compra: quantidade × preço unitário, e o que é."""
    its = [i for i in c.get("itens") or [] if i.get("valor_unitario")]
    if not its:
        return "—"
    i = max(its, key=lambda i: (i.get("valor") or (i.get("quantidade") or 0) * i["valor_unitario"]))
    # a descrição livre traz nome de autor de livro: só o tipo de produto lido nela
    desc = i.get("descricao") or ""
    tipo = "equipamento ou consumo" if NAO_PRODUTO.search(desc) else next((n for n, p in PRODUTOS if re.search(p, desc, re.I)), "outro item")
    resto = f" (+{len(its) - 1} itens)" if len(its) > 1 else ""
    return f"{num(i.get('quantidade'))} {unidade_de(i.get('unidade'))} × {reais(i['valor_unitario'])}: {tipo}{resto}"


def contratos(d, compras, sigla) -> str:
    """Catálogo de cada contrato que entrou nas contas, por fornecedor e por rede (pergunta de 26/12: quem contratou o quê,
    quem vendeu para quantas redes, a que preço em cada caso, preço por aluno, qual objeto). Depende de gerar() ter
    anotado filtro, grupo, pub e quem em cada compra."""
    mat = d["mat"]
    ok = [c for c in compras if c.get("filtro") == "ok" and c.get("ano") in ANOS]

    def por_aluno(c):
        m = mat.get(c["codigo_ibge"], (0, None))[1] if c.get("esfera") == "municipal" else None
        return reais(c["valor"] / m) if m else "—"

    def linha(c, primeiro):
        return [primeiro, c["ano"], reais(c["valor"]), por_aluno(c), c["grupo"], item_principal(c), c.get("modalidade") or "—",
                "sim" if (c.get("ata_de_registro") or re.search(r"ades[ãa]o", c.get("objeto") or "", re.I)) else "—",
                limpar_objeto(c, 220), c["link"]]

    P = [f"# Contratos de educação: {d['estado']} ({sigla})\n",
         f"> **Base interna da equipe do EduTrilha.** Cada contrato que entrou nas contas de [{sigla}.md]({sigla}.md) (mesmo filtro do que é "
         f"educação, mesma regra de pessoa física). Gerado em {date.today():%d/%m/%Y} por `especialista_mercado.py --uf {sigla}`.\n",
         "Valor é o homologado ou contratado (não o pago), por fornecedor dentro da compra. R$ por aluno = valor ÷ matrículas da rede "
         "municipal (só prefeituras). Item principal = o item de maior valor da compra, com quantidade × preço unitário homologado. "
         "Ata = registro de preço ou adesão a ata de outro ente.\n",
         f"Total: {len(ok)} contratos, {reais(sum(c['valor'] for c in ok))}.\n"]
    cab = ["Ano", "Valor", "R$ por aluno", "Tipo", "Item principal (qtd × preço unitário)", "Modalidade", "Ata", "Objeto", "Link"]

    P.append("## Por fornecedor\n")
    P.append("Ordem: número de redes atendidas, depois valor. \"empresa individual\" junta só contratos do mesmo CNPJ; o CNPJ não aparece.\n")
    forn = defaultdict(list)
    for c in ok:
        forn[(c.get("cnpj") or "")[:8] or c["pub"] or "sem fornecedor"].append(c)
    for k, cs in sorted(forn.items(), key=lambda kv: (-len({c["quem"] for c in kv[1]}), -sum(c["valor"] for c in kv[1]))):
        nome = cs[0]["pub"] or "sem fornecedor"
        redes = sorted({c["quem"] for c in cs})
        cnpj = "" if nome in ("empresa individual", "pessoa física", "sem fornecedor") or not cs[0].get("cnpj") else f", CNPJ {cs[0]['cnpj']}"
        tipos = Counter()
        for c in cs:
            tipos[c["grupo"]] += c["valor"]
        P.append(f"### {nome}{cnpj}\n")
        P.append(f"{len(redes)} {'rede' if len(redes) == 1 else 'redes'} ({', '.join(redes)}); {len(cs)} contratos; {reais(sum(c['valor'] for c in cs))}; "
                 f"vende: {'; '.join(f'{g} {reais(v)}' for g, v in tipos.most_common())}.\n")
        # Fornecedor e rede em toda linha: um pedaço da tabela recortado pela busca não perde de quem é o contrato (27/12).
        P.append(tabela(["Fornecedor em rede"] + cab, [linha(c, f"{nome} em {c['quem']}") for c in sorted(cs, key=lambda c: (c["quem"], c["ano"], -c["valor"]))]))

    P.append("## Por rede\n")
    rede = defaultdict(list)
    for c in ok:
        rede[c["quem"]].append(c)
    for r, cs in sorted(rede.items(), key=lambda kv: kv[0]):
        k = cs[0]["codigo_ibge"]
        m = mat.get(k, (0, None))[1] if cs[0].get("esfera") == "municipal" else None
        P.append(f"### {r}\n")
        P.append(f"{len(cs)} contratos, {reais(sum(c['valor'] for c in cs))}" + (f", {num(m)} matrículas na rede municipal" if m else "") +
                 f"; {len({c['pub'] for c in cs})} fornecedores.\n")
        P.append(tabela(["Fornecedor em rede"] + cab, [linha(c, f"{c['pub'] or '—'} em {r}") for c in sorted(cs, key=lambda c: (c["ano"], -c["valor"]))]))
    return "\n".join(P)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--uf", required=True)
    p.add_argument("--compras", help="arquivo do PNCP; padrão fontes/pncp/compras_educacao_<UF>[_v2].jsonl")
    a = p.parse_args()
    sigla = a.uf.upper()
    arq = Path(a.compras) if a.compras else next(x for x in (FONTES / f"compras_educacao_{sigla}_v2.jsonl", FONTES / f"compras_educacao_{sigla}.jsonl") if x.exists())
    compras = [json.loads(l) for l in arq.read_text(encoding="utf-8").splitlines() if l.strip()]
    if compras and "esfera" not in compras[0]:
        raise SystemExit(f"{arq.name} é do coletor antigo (sem esfera): esperar a coleta nova")
    destino = os.environ.get("DESTINO", "postgresql://thiagooliveira@localhost:5432/edutrilha")
    if "localhost" not in destino:
        raise SystemExit("só banco local")
    with psycopg2.connect(destino) as con, con.cursor(cursor_factory=RealDictCursor) as cur:
        d = carregar_banco(cur, sigla)
    texto = gerar(d, compras, sigla, arq)
    SAIDA.mkdir(parents=True, exist_ok=True)
    (SAIDA / f"{sigla}.md").write_text(texto, encoding="utf-8")
    print(f"{SAIDA / f'{sigla}.md'} ({len(texto.splitlines())} linhas)")
    cat = contratos(d, compras, sigla)
    (SAIDA / f"{sigla}-contratos.md").write_text(cat, encoding="utf-8")
    print(f"{SAIDA / f'{sigla}-contratos.md'} ({len(cat.splitlines())} linhas, {len(cat.encode()) // 1024} KB)")


if __name__ == "__main__":
    main()
