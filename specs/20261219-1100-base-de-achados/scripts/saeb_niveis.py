#!/usr/bin/env python3
"""Saeb por nível de proficiência (observatorio.saeb_do_municipio) em .md. Só leitura.

Uso:
  saeb_niveis.py municipio IBGE "Nome" SAIDA.md
  saeb_niveis.py estado SAIDA.md
Níveis de 25 pontos; nível 0 é o mais baixo. "Adequado" = corte provisório do Inep para o VAAR (Nota Técnica 2/2026), ver adequado_vaar.py.
O corte do PNE 2026 não está confirmado; níveis 0 a 2 = os três mais baixos, por posição.
"""
import csv, io, statistics, subprocess, sys
from collections import defaultdict
from adequado_vaar import CORTE, INI

SERIES = [(5, "LP", "5º ano, Língua Portuguesa"), (5, "MT", "5º ano, Matemática"), (9, "LP", "9º ano, Língua Portuguesa"),
          (9, "MT", "9º ano, Matemática"), (12, "LP", "3ª série do ensino médio, Língua Portuguesa"), (12, "MT", "3ª série do ensino médio, Matemática")]
REDES = [("municipal", "Municipal"), ("estadual", "Estadual"), ("publica", "Pública (municipal + estadual)")]
ANOS = [2019, 2021, 2023, 2025]


def q(sql):
    out = subprocess.run(["psql", "-d", "edutrilha", "--csv", "-c", sql], capture_output=True, text=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(out)))


def num(s):
    return float(s) if s not in ("", None) else None


def parse_arr(s):
    if not s:
        return []
    return [None if x in ("NULL", "") else float(x) for x in s.strip("{}").split(",")]


def fmt(v, d=1, p=False, sinal=False):
    if v is None:
        return "—"
    t = f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if sinal and v > 0:
        t = "+" + t
    return t + ("%" if p else "")


def carregar(cod):
    D = {}
    for r in q(f"select ano_referencia a, rede, serie, componente, media, niveis from observatorio.saeb_do_municipio where codigo_ibge={int(cod)}"):
        D[(int(r["a"]), r["rede"], int(r["serie"]), r["componente"])] = (num(r["media"]), parse_arr(r["niveis"]))
    return D


def adequado(niv, serie, comp):
    return sum(x or 0 for x in niv[INI[(serie, comp)]:]) if len(niv) > INI[(serie, comp)] else None


def baixos(niv):
    return sum(x or 0 for x in niv[:3]) if len(niv) >= 3 else None


def al_municipal():
    """Médias de todos os municípios de AL (rede municipal), por (ano, série, componente)."""
    M = defaultdict(dict)
    for r in q("select m.codigo_ibge c, s.ano_referencia a, s.serie, s.componente, s.media, s.niveis from observatorio.saeb_do_municipio s join observatorio.municipios m using (codigo_ibge) "
               "where m.uf='AL' and s.rede='municipal' and s.media is not null"):
        niv = parse_arr(r["niveis"])
        M[(int(r["a"]), int(r["serie"]), r["componente"])][int(r["c"])] = (num(r["media"]), baixos(niv), adequado(niv, int(r["serie"]), r["componente"]))
    return M


def cabecalho_como_ler(nome, ibge):
    return ["## Como ler", "",
            f"- Contexto: {nome}/AL (IBGE {ibge}). Fonte: Inep, Saeb 2019, 2021, 2023 e 2025, resultados por município e rede (amostra e censo das redes públicas). Distribuição de alunos pelos níveis de proficiência e média na escala do Saeb.",
            "- **Nível 0 é o mais baixo.** A escala tem 10 níveis (0 a 9) no 5º ano em Língua Portuguesa, 11 (0 a 10) no 5º ano em Matemática, 9 e 10 no 9º ano, 9 e 11 no ensino médio. Níveis de mesmo número em séries diferentes **não são equivalentes**.",
            "- **Cada nível tem 25 pontos.** O nível 0 vai até 125 no 5º ano, até 200 no 9º ano e até 225 no ensino médio (conferido reconstruindo a média dos municípios pela distribuição).",
            "- **\"Adequado\" aqui é o corte que o Inep usa no VAAR** (Nota Técnica 2/2026): Língua Portuguesa acima de 200 (5º ano), 275 (9º) e 300 (médio); Matemática acima de 225, 300 e 350. O próprio Inep o chama de provisório, até publicar a interpretação oficial da escala. **Não está confirmado que o PNE 2026–2036 usará o mesmo corte** nas metas (anos iniciais 70% em 2030 e 90% no fim; finais 60% e 85%; médio 50% e 80%, Lei 15.388/2026): comparar com a meta só com essa ressalva.",
            "- \"Níveis 0 a 2\" são os três mais baixos, por posição; não é o \"abaixo do básico\" oficial.",
            "- A média é a média da escala; a variação entre anos só é comparável na mesma série e componente. 2021 foi ano de pandemia; a participação de cada rede pode ter sido diferente.",
            "- Município pequeno tem poucos alunos avaliados: variações de vários pontos podem ser ruído. Nesta tabela não há o número de alunos avaliados nem a participação; **conferir a participação antes de concluir**: a taxa oficial de 2019, 2023 e 2025 de cada rede está em `…-participacao-saeb-vaar.md`.",
            "- Percentuais por nível somam cerca de 100% (arredondamento do Inep); nível sem alunos aparece como 0,0%. \"—\" é sem dado, nunca zero.", ""]


def tabela_niveis(nome, D, serie, comp, rot):
    out = [f"### {rot}", ""]
    ls = []
    nmax = max((len(D[k][1]) for k in D if k[2] == serie and k[3] == comp), default=0)
    if not nmax:
        return []
    out += [f"Contexto: {nome}/AL, Saeb, {rot}. Percentual de alunos em cada nível (nível 0 = mais baixo).", "",
            "| Rede | Ano | Média | " + " | ".join(f"N{i}" for i in range(nmax)) + " | Níveis 0 a 2 | Adequado (acima de " + str(CORTE[(serie, comp)]) + ") |", "|---|---|---|" + "---|" * nmax + "---|---|"]
    for rede, rl in REDES:
        for a in ANOS:
            k = (a, rede, serie, comp)
            if k not in D:
                continue
            m, niv = D[k]
            niv = niv + [None] * (nmax - len(niv))
            out.append(f"| {rl} | {a} | {fmt(m)} | " + " | ".join(fmt(x, 1) for x in niv) + f" | {fmt(baixos(niv), 1, p=True)} | {fmt(adequado(niv, serie, comp), 1, p=True)} |")
    return out + [""]


def leitura(nome, D, ALM, cod):
    out = ["## Leitura crítica", ""]
    for serie, comp, rot in SERIES:
        for rede, rl in REDES[:2]:
            ks = sorted(a for a in ANOS if (a, rede, serie, comp) in D and D[(a, rede, serie, comp)][0] is not None)
            if len(ks) < 2:
                continue
            a0, a1 = ks[0], ks[-1]
            m0, n0 = D[(a0, rede, serie, comp)]
            m1, n1 = D[(a1, rede, serie, comp)]
            b0, b1 = baixos(n0), baixos(n1)
            linha = f"- **{rot}, rede {rl.lower()}:** média {fmt(m0)} ({a0}) → {fmt(m1)} ({a1}), {fmt(m1 - m0, 1, sinal=True)} pontos"
            if b0 is not None and b1 is not None:
                linha += f"; alunos nos níveis 0 a 2: {fmt(b0, 1, p=True)} → {fmt(b1, 1, p=True)} ({fmt(b1 - b0, 1, sinal=True)} pontos percentuais)"
                d0, d1 = adequado(n0, serie, comp), adequado(n1, serie, comp)
                linha += f"; no adequado: {fmt(d0, 1, p=True)} → {fmt(d1, 1, p=True)} ({fmt(d1 - d0, 1, sinal=True)})"
            # posição entre municípios de AL (rede municipal)
            if rede == "municipal" and (a1, serie, comp) in ALM and cod in ALM[(a1, serie, comp)]:
                col = ALM[(a1, serie, comp)]
                vals = sorted(v[0] for v in col.values())
                pos = 1 + sum(1 for v in vals if v > col[cod][0])
                linha += f". Em {a1}, posição {pos}ª de {len(vals)} municípios de AL com dado (1ª = maior média); mediana dos municípios: {fmt(statistics.median(vals))}"
                # salto fora do padrão
                if (a0, serie, comp) in ALM:
                    comuns = [c for c in ALM[(a1, serie, comp)] if c in ALM[(a0, serie, comp)]]
                    d = sorted(ALM[(a1, serie, comp)][c][0] - ALM[(a0, serie, comp)][c][0] for c in comuns)
                    dm = col[cod][0] - ALM[(a0, serie, comp)][cod][0] if cod in ALM[(a0, serie, comp)] else None
                    if dm is not None and d:
                        linha += f". Variação mediana dos municípios no mesmo período: {fmt(statistics.median(d), 1, sinal=True)} pontos"
                        if abs(dm - statistics.median(d)) > 3 * (statistics.pstdev(d) or 1):
                            linha += " (**o município fica muito fora do padrão; conferir a fonte e a participação antes de citar**)"
            out.append(linha + ".")
    # 2023 -> 2025 salto grande
    for serie, comp, rot in SERIES:
        a, b = (2023, "municipal", serie, comp), (2025, "municipal", serie, comp)
        if a in D and b in D and D[a][0] is not None and D[b][0] is not None and abs(D[b][0] - D[a][0]) > 30:
            out.append(f"- **Alerta:** {rot}, rede municipal, variou {fmt(D[b][0] - D[a][0], 1, sinal=True)} pontos de 2023 para 2025. Alterações dessa grandeza são raras; verificar com o Inep e com a Secretaria (mudança de participação, de critério ou de aplicação) antes de tratar como ganho ou perda de aprendizagem.")
    out += ["", "- Média e distribuição descrevem **o resultado da rede**, não a causa. Para saber quais escolas puxam o resultado, ver os arquivos de escolas e rankings.",
            "- Alunos em níveis baixos nos anos iniciais são o público da recomposição e da alfabetização; no 9º ano e no médio, são o público de reforço e de risco de evasão. A comparação entre redes (municipal e estadual) no mesmo município sugere onde a transição entre redes pesa, mas **são alunos diferentes** (não é a mesma coorte).", ""]
    return out


def municipio(ibge, nome, saida):
    conf = q(f"select nome from observatorio.municipios where codigo_ibge={int(ibge)}")
    if not conf or conf[0]["nome"].lower() != nome.lower():
        sys.exit(f"Código {ibge} é '{conf[0]['nome'] if conf else '?'}', não '{nome}'. Conferir.")
    D, ALM = carregar(ibge), al_municipal()
    R = [f"# {nome} (AL): Saeb por nível de proficiência", "",
         f"Contexto: {nome}/AL (IBGE {ibge}). Quantos alunos estão em cada nível de proficiência do Saeb (Língua Portuguesa e Matemática; 5º ano, 9º ano e 3ª série do ensino médio), por rede, de 2019 a 2025. Complementa o Ideb: mostra **onde os alunos estão na escala**, não só a média. Serve para dimensionar o público de recomposição e acompanhar as metas de aprendizagem do PNE 2026.", ""]
    R += cabecalho_como_ler(nome, ibge)
    R += ["## Distribuição por nível", ""]
    for serie, comp, rot in SERIES:
        R += tabela_niveis(nome, D, serie, comp, rot)
    R += leitura(nome, D, ALM, int(ibge))
    R += ["## Fontes", "", "- Inep, Saeb (resultados por município e rede, 2019 a 2025), carregado em `observatorio.saeb_do_municipio`. Definição dos níveis: Inep, \"Escalas de proficiência do Saeb\" ; corte de adequado: Inep, Nota Técnica 2/2026 (VAAR 2027).", ""]
    open(saida, "w", encoding="utf-8").write("\n".join(R))
    print(saida, len(R), "linhas")


def estado(saida):
    ALM = al_municipal()
    nomes = {int(r["codigo_ibge"]): r["nome"] for r in q("select codigo_ibge, nome from observatorio.municipios where uf='AL'")}
    R = ["# Alagoas: Saeb por nível de proficiência, municípios e rede estadual", "",
         "Contexto: Alagoas (UF 27), 102 municípios, Saeb 2019 a 2025. Distribuição das **médias das redes municipais** entre os municípios e a rede estadual. Não há média ponderada do Estado nesta base (falta o número de alunos avaliados); a mediana dos municípios **não é** a média de Alagoas.", ""]
    R += cabecalho_como_ler("Alagoas", 27)
    R += ["## Médias das redes municipais: o conjunto dos municípios", "",
          "Contexto: Alagoas, rede municipal, média na escala do Saeb por município. Quartis calculados entre os municípios com dado; só descrevem a dispersão.", "",
          "| Série e componente | Ano | Municípios com dado | Mínimo | 1º quartil | Mediana | 3º quartil | Máximo |", "|---|---|---|---|---|---|---|---|"]
    for serie, comp, rot in SERIES[:4]:
        for a in ANOS:
            col = sorted(v[0] for v in ALM.get((a, serie, comp), {}).values())
            if len(col) >= 4:
                qs = statistics.quantiles(col, n=4)
                R.append(f"| {rot} | {a} | {len(col)} | {fmt(col[0])} | {fmt(qs[0])} | {fmt(statistics.median(col))} | {fmt(qs[2])} | {fmt(col[-1])} |")
    R += ["", "## Alunos no nível adequado (corte do VAAR)", "",
          "Contexto: Alagoas, rede municipal, percentual de alunos acima do corte do Inep para o VAAR, por município. A mediana dos municípios não é a média do Estado.", "",
          "| Série e componente | Ano | Municípios com dado | 1º quartil | Mediana | 3º quartil |", "|---|---|---|---|---|---|"]
    for serie, comp, rot in SERIES[:4]:
        for a in ANOS:
            col = [v[2] for v in ALM.get((a, serie, comp), {}).values() if v[2] is not None]
            if len(col) >= 4:
                qs = statistics.quantiles(col, n=4)
                R.append(f"| {rot} | {a} | {len(col)} | {fmt(qs[0], 1, p=True)} | {fmt(statistics.median(col), 1, p=True)} | {fmt(qs[2], 1, p=True)} |")
    R += ["", "- O percentual por município e o que ele vale em receita estão em `AL-receita-por-desempenho.md`.", ""]
    # saltos suspeitos
    R += ["## Variações fora do padrão (rede municipal, 2023 a 2025)", "",
          "Contexto: Alagoas. Municípios cuja média mudou mais de 30 pontos entre 2023 e 2025, no mesmo componente e série. **Não é lista de melhores nem de piores**: são casos a conferir na fonte antes de qualquer conclusão.", "",
          "| Município | Série e componente | 2023 | 2025 | Variação |", "|---|---|---|---|---|"]
    achou = False
    for serie, comp, rot in SERIES[:4]:
        a0, a1 = ALM.get((2023, serie, comp), {}), ALM.get((2025, serie, comp), {})
        for c in sorted(set(a0) & set(a1), key=lambda c: nomes.get(c, "")):
            d = a1[c][0] - a0[c][0]
            if abs(d) > 30:
                achou = True
                R.append(f"| {nomes.get(c, c)} | {rot} | {fmt(a0[c][0])} | {fmt(a1[c][0])} | {fmt(d, 1, sinal=True)} |")
    if not achou:
        R.append("| (nenhum) | | | | |")
    R += ["", "Leitura: quando vários municípios saltam no mesmo sentido, o mais provável é efeito de escala, de participação ou de aplicação, e não de ensino; um salto isolado merece a mesma checagem.", ""]
    open(saida, "w", encoding="utf-8").write("\n".join(R))
    print(saida, len(R), "linhas")


if __name__ == "__main__":
    if sys.argv[1] == "municipio":
        municipio(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        estado(sys.argv[2])
