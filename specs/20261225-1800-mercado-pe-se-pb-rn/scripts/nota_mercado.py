"""Nota interna de mercado de um estado (spec 20261225-1800, tarefa 17, design §8): gera notas/<UF>-mercado.md a partir do banco.

    DESTINO=postgresql://usuario@localhost:5432/edutrilha python nota_mercado.py --uf PE

Só leitura. Seções: 1) retorno da melhoria (regra do ICMS e valor de um passo nos 10 maiores municípios); 2) quem gasta com
tecnologia (MSC); 3) quem vende o quê (PNCP: fornecedores, categorias, preço unitário de referência); 4) potencial, lista cruzada
sem nota única: cada coluna fica visível. Fornecedor pessoa física já vem sem nome do observatorio.
"""
from __future__ import annotations

import argparse
import os
from datetime import date
from pathlib import Path

import psycopg2
from psycopg2.extras import RealDictCursor

AQUI = Path(__file__).resolve().parent.parent
TECNOLOGIA = ("software: educação", "plataforma e conteúdo digital", "robótica e tecnologia")


def reais(v) -> str:
    if v is None:
        return "—"
    v = float(v)
    if abs(v) >= 1e6:
        return f"R$ {v / 1e6:,.1f} mi".replace(",", "X").replace(".", ",").replace("X", ".")
    if abs(v) >= 1e3:
        return f"R$ {v / 1e3:,.0f} mil".replace(",", ".")
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def num(v, casas=0) -> str:
    return "—" if v is None else f"{float(v):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def ultimo(cur, uf_codigo: int, indicador: str) -> dict[int, tuple]:
    cur.execute("""SELECT DISTINCT ON (codigo_ibge) codigo_ibge, ano_referencia, valor::float8 FROM observatorio.contexto_municipio
                    WHERE indicador = %s AND codigo_ibge BETWEEN %s AND %s ORDER BY codigo_ibge, ano_referencia DESC""",
                [indicador, uf_codigo * 100000, uf_codigo * 100000 + 99999])
    return {r["codigo_ibge"]: (r["ano_referencia"], r["valor"]) for r in cur.fetchall()}


def tabela(cab: list[str], linhas: list[list]) -> str:
    out = ["| " + " | ".join(cab) + " |", "|" + "|".join("---" for _ in cab) + "|"]
    out += ["| " + " | ".join(str(c).replace("|", "/") for c in l) + " |" for l in linhas]
    return "\n".join(out)


def gerar(cur, sigla: str) -> str:
    cur.execute("SELECT codigo_ibge::int AS c, nome FROM observatorio.ufs WHERE sigla = %s", [sigla])
    uf = cur.fetchone()
    cod, estado = uf["c"], uf["nome"]
    cur.execute("SELECT codigo_ibge, nome FROM observatorio.municipios WHERE uf = %s", [sigla])
    nomes = {r["codigo_ibge"]: r["nome"] for r in cur.fetchall()}
    pop = ultimo(cur, cod, "populacao")
    mat = ultimo(cur, cod, "matriculas_basica_municipal")
    partes = [f"# Mercado de educação e tecnologia: {estado}\n",
              f"> **Nota interna para a equipe do EduTrilha.** Dados públicos reunidos para saber quem compra e quem vende soluções de "
              f"educação e tecnologia às redes de {sigla}, e onde há retorno. Não é para o gestor da rede. Gerado em "
              f"{date.today():%d/%m/%Y} por `scripts/nota_mercado.py --uf {sigla}` (spec 20261225-1800).\n"]

    # 1. Retorno da melhoria
    cur.execute("""SELECT * FROM observatorio.icms_educacional_regra WHERE uf = %s ORDER BY ano DESC LIMIT 1""", [sigla])
    regra = cur.fetchone()
    partes.append("## 1. Retorno da melhoria: o ICMS educacional\n")
    if regra:
        passo = ultimo(cur, cod, "icms_valor_de_um_passo_da_nota")
        estimado = ultimo(cur, cod, "icms_educacional_estimado")
        partes.append(f"Lei: {regra['lei']}. Índice: {regra['indice_nome']} ({regra['indice_sigla']}), {num(regra['parte_da_cota_percentual'])}% da cota "
                      f"municipal do ICMS, ano de aplicação {regra['ano']}{' (preliminar)' if regra['preliminar'] else ''}. "
                      f"O bolo é fixo: o que um município ganha, outro perde. Fonte: {regra['fonte']}.\n")
        maiores = sorted(pop, key=lambda c: -pop[c][1])[:10]
        partes.append(f"Se {regra['passo_rotulo']}, quanto o município ganha por ano (10 maiores pela população):\n")
        partes.append(tabela(["Município", "População", "ICMS educacional estimado", "Valor de um passo"],
                             [[nomes.get(c, c), num(pop[c][1]), reais(estimado.get(c, (0, None))[1]), reais(passo.get(c, (0, None))[1])] for c in maiores]) + "\n")
    else:
        partes.append("Regra do ICMS educacional ainda não carregada para este estado.\n")

    # 2. Tecnologia
    tec = ultimo(cur, cod, "despesa_educacao_tecnologia")
    pct = ultimo(cur, cod, "despesa_educacao_tecnologia_percentual")
    partes.append("## 2. Quem gasta com tecnologia na educação\n")
    partes.append("Elemento 40 (serviços de tecnologia da informação) da despesa liquidada da educação, na Matriz de Saldos Contábeis "
                  "enviada ao Tesouro, último ano de cada município.\n")
    cur.execute("""SELECT DISTINCT ON (indicador) indicador, ano_referencia, valor::float8 FROM observatorio.contexto_uf WHERE local = %s
                    AND indicador IN ('despesa_educacao_tecnologia', 'despesa_educacao_tecnologia_percentual') ORDER BY indicador, ano_referencia DESC""", [sigla])
    est = {r["indicador"]: r for r in cur.fetchall()}
    if est:
        v, p = est.get("despesa_educacao_tecnologia"), est.get("despesa_educacao_tecnologia_percentual")
        da_educacao = f" ({num(p['valor'], 2)}% da educação)" if p else ""
        partes.append(f"Secretaria estadual: {reais(v['valor'] if v else 0)} em {(v or p)['ano_referencia']}{da_educacao}.\n")
    com_gasto = sorted((c for c in pct if tec.get(c, (0, 0))[1]), key=lambda c: -tec[c][1])
    partes.append(f"{len(com_gasto)} de {len(pct)} municípios com a matriz no Tesouro gastaram com tecnologia, {reais(sum(tec[c][1] for c in com_gasto))} somados.\n")
    partes.append(tabela(["Município", "Ano", "Gasto com tecnologia", "% da educação"],
                         [[nomes.get(c, c), tec[c][0], reais(tec[c][1]), f"{num(pct.get(c, (0, None))[1], 2)}%"] for c in com_gasto]) + "\n")

    # 3. Quem vende o quê
    partes.append("## 3. Quem vende o quê (PNCP)\n")
    cur.execute("""SELECT c.*, coalesce(m.nome, 'Secretaria estadual') AS quem FROM observatorio.compras_solucoes c
                     LEFT JOIN observatorio.municipios m ON m.codigo_ibge = c.codigo_ibge WHERE c.uf = %s""", [sigla])
    compras = [dict(r) for r in cur.fetchall()]
    if not compras:
        partes.append("Compras do PNCP ainda não carregadas para este estado.\n")
    else:
        def fora(x):  # mesmo corte da tela: mais de R$ 3.000 por aluno numa compra é quase sempre erro de digitação
            m = mat.get(x["codigo_ibge"], (0, None))[1]
            return x["esfera"] == "municipal" and m and x["valor"] and float(x["valor"]) / m > 3000
        validas = [x for x in compras if not fora(x)]
        partes.append(f"{len(compras)} compras (compra e fornecedor) de {min(x['ano'] for x in compras)} a {max(x['ano'] for x in compras)}, "
                      f"{reais(sum(float(x['valor'] or 0) for x in validas))}; {len(compras) - len(validas)} com valor fora do comum, fora das somas. "
                      "Valor homologado ou contratado, não o pago.\n")
        cats: dict[str, list] = {}
        for x in validas:
            cats.setdefault(x["categoria"], []).append(x)
        partes.append("### Por tipo de solução\n")
        partes.append(tabela(["Tipo", "Valor", "Compras", "Compradores"],
                             [[k, reais(sum(float(x["valor"] or 0) for x in v)), len(v), len({x["codigo_ibge"] for x in v})]
                              for k, v in sorted(cats.items(), key=lambda kv: -sum(float(x["valor"] or 0) for x in kv[1]))]) + "\n")
        forn: dict[str, dict] = {}
        for x in validas:
            if not x["fornecedor"] or x["fornecedor"] == "pessoa física":
                continue
            f = forn.setdefault(x["cnpj"] or x["fornecedor"], {"nome": x["fornecedor"], "valor": 0.0, "n": 0, "quem": set(), "cats": set()})
            f["valor"] += float(x["valor"] or 0); f["n"] += 1; f["quem"].add(x["quem"]); f["cats"].add(x["categoria"])
        partes.append("### Fornecedores (os 30 maiores pelo valor)\n")
        partes.append(tabela(["Fornecedor", "CNPJ", "Valor", "Compras", "Compradores", "O que vende"],
                             [[f["nome"], k if k != f["nome"] else "—", reais(f["valor"]), f["n"], ", ".join(sorted(f["quem"])), "; ".join(sorted(f["cats"]))]
                              for k, f in sorted(forn.items(), key=lambda kv: -kv[1]["valor"])[:30]]) + "\n")
        precos = []
        for x in validas:
            for i in x["itens"] or []:
                if i.get("valor_unitario") and i.get("quantidade"):
                    precos.append([x["categoria"], (i.get("descricao") or "—")[:90], reais(i["valor_unitario"]), f"{num(i['quantidade'])} {i.get('unidade') or ''}".strip(),
                                   x["quem"], x["ano"]])
        partes.append("### Preço unitário de referência (itens de tecnologia, até 40)\n")
        tec_precos = [p for p in precos if p[0] in TECNOLOGIA][:40]
        partes.append(tabela(["Tipo", "Item", "Preço unitário", "Quantidade", "Comprador", "Ano"], tec_precos) + "\n" if tec_precos else "Sem item de tecnologia com preço unitário.\n")

    # 4. Potencial
    partes.append("## 4. Potencial: a lista cruzada\n")
    partes.append("Cada coluna fica visível; não há nota única nem ranking. Ideb: anos iniciais, rede municipal, última edição do município, "
                  "contra a rede municipal do Brasil na mesma edição. ICMS até a média: quanto entraria por ano se o índice chegasse à média "
                  "do estado (zero para quem já está acima). Em ordem de nome.\n")
    cur.execute("""SELECT DISTINCT ON (codigo_ibge) codigo_ibge, edicao, ideb::float8 FROM observatorio.ideb_do_municipio
                    WHERE rede = 'MUNICIPAL' AND etapa = 'ANOS_INICIAIS' AND ideb IS NOT NULL AND codigo_ibge BETWEEN %s AND %s
                    ORDER BY codigo_ibge, edicao DESC""", [cod * 100000, cod * 100000 + 99999])
    ideb = {r["codigo_ibge"]: (r["edicao"], r["ideb"]) for r in cur.fetchall()}
    cur.execute("""SELECT edicao, ideb::float8 FROM observatorio.ideb_do_territorio WHERE nivel = 'BRASIL' AND rede = 'MUNICIPAL'
                    AND etapa = 'ANOS_INICIAIS' AND ideb IS NOT NULL""")
    brasil = {r["edicao"]: r["ideb"] for r in cur.fetchall()}
    nota = ultimo(cur, cod, "icms_nota_educacional")
    passo = ultimo(cur, cod, "icms_valor_de_um_passo_da_nota")
    media = sum(v for _, v in nota.values()) / len(nota) if nota else None
    n_compras: dict[int, int] = {}
    for x in compras:
        n_compras[x["codigo_ibge"]] = n_compras.get(x["codigo_ibge"], 0) + 1
    linhas = []
    for c in sorted(nomes, key=lambda c: nomes[c]):
        ate_media = None
        if regra and c in nota and c in passo and media is not None:
            ate_media = max(0.0, (media - nota[c][1]) / float(regra["passo"]) * passo[c][1])
        i = ideb.get(c)
        contra = "—" if not i or i[0] not in brasil else ("acima" if i[1] > brasil[i[0]] else "na média" if i[1] == brasil[i[0]] else "abaixo")
        linhas.append([nomes[c], num(mat.get(c, (0, None))[1]), reais(tec.get(c, (0, 0))[1]) if c in pct else "não enviou",
                       n_compras.get(c, 0) if compras else "—", f"{num(i[1], 1)} ({i[0]})" if i else "—", contra, reais(ate_media)])
    partes.append(tabela(["Município", "Matrículas da rede", "Gasto com tecnologia", "Compras no PNCP", "Ideb", "Contra o Brasil", "ICMS até a média"], linhas) + "\n")
    return "\n".join(partes)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--uf", required=True)
    a = p.parse_args()
    sigla = a.uf.upper()
    with psycopg2.connect(os.environ["DESTINO"]) as con, con.cursor(cursor_factory=RealDictCursor) as cur:
        texto = gerar(cur, sigla)
    saida = AQUI / "notas" / f"{sigla}-mercado.md"
    saida.parent.mkdir(exist_ok=True)
    saida.write_text(texto, encoding="utf-8")
    print(f"{saida} ({len(texto.splitlines())} linhas)")


if __name__ == "__main__":
    main()
