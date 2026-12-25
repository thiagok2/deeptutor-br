"""Governança estadual nas fichas (spec 20261224-1254, R12; caminho do dado: a tela e o .md dizem o mesmo).

Os números vêm de `governanca.do_estado`, a mesma função da tela Governança estadual: ICMS pela nota contra a nota média,
PDDE travado por pendência e quanto cada rede pode trazer a mais por ano (radar). O saldo do mapa repete a conta da tela
(contasDoMapa.ts): VAAR por ano (recebido menos o que deixou de entrar, meio da faixa) mais o ICMS contra a média, sobre o
gasto com educação. Sem tabela e sem ranking de escola: escola não aparece aqui.
"""
from __future__ import annotations

from secoes_rede import br, curto, pct

RESSALVA = ("Tudo é estimativa do EduTrilha, por ano, contando como se a rede mudasse sozinha: é o tamanho da oportunidade, "
            "não valor garantido.")
FONTES = ("VAAR, Fonte: FNDE. ICMS pela nota, Fonte: Sefaz-AL, Índices de Participação dos Municípios no ICMS. ICMS do último ano "
          "fechado, declarado pela prefeitura ao Tesouro Nacional, Fonte: Siconfi. PDDE, Fonte: FNDE, PDDE Info.")

FAIXAS = ((-4, "perde 4% ou mais"), (-2, "perde de 2% a 4%"), (-0.5, "perde até 2%"), (0.5, "perto de zero"),
          (2, "ganha até 2%"), (4, "ganha de 2% a 4%"), (float("inf"), "ganha 4% ou mais"))


def nota(v: float) -> str:
    return br(v, 3)


def saldo(item: dict | None, dif_icms: float) -> tuple[float, float, float] | None:
    """(saldo, parte do VAAR, porcento do gasto), igual ao mapa da tela. None sem alunos ou sem gasto."""
    if not item or not item.get("alunos") or not item.get("gasto"):
        return None
    vaar = ((item.get("recebido_2025") or 0) + (item.get("recebido_2026") or 0) - ((item.get("perda_min") or 0) + (item.get("perda_max") or 0)) / 2) / 2
    s = vaar + dif_icms
    return s, vaar, 100 * s / item["gasto"]


def faixa(p: float) -> str:
    return next(r for ate, r in FAIXAS if p < ate)


def _ganha(v: float) -> str:
    return f"ganha {curto(abs(v))}" if v >= 0 else f"perde {curto(abs(v))}"


def indices(gov: dict) -> tuple[dict, dict, dict]:
    icms = {i["codigo"]: i for i in (gov.get("icms") or {}).get("itens", [])}
    radar = {r["codigo"]: r for r in gov.get("radar") or []}
    pdde = {m["codigo"]: m for m in (gov.get("pdde") or {}).get("municipios", [])}
    return icms, radar, pdde


def secao_rede(codigo: str, item: dict | None, gov: dict) -> list[str]:
    """Linhas da seção da ficha. Cada linha começa com "- **" para levar o nome do município (base_ampla.com_nome)."""
    icms_i, radar_i, pdde_i = indices(gov)
    ic, rd, pd = icms_i.get(codigo), radar_i.get(codigo), pdde_i.get(codigo)
    g = gov.get("icms") or {}
    out: list[str] = []
    if rd:
        partes = [f"VAAR {curto(rd['vaar'])}" if rd["vaar"] >= 1 else "VAAR nada a recuperar",
                  f"ICMS, se a nota chegar à média, {curto(rd['icms'])}" if rd["icms"] >= 1 else "ICMS nada (a nota já está na média ou acima)",
                  (f"PDDE travado {curto(rd['pdde'])}" if rd["pdde"] >= 1 else "PDDE nada travado") if rd["pdde_com_dado"] else "PDDE sem dado por escola"]
        if rd["total"] >= 1:
            out.append(f"- **Quanto pode entrar a mais por ano:** cerca de {curto(rd['total'])}"
                       + (f", {pct(rd['porcento'], 1)} do que a rede gastou com educação em 2025" if rd.get("porcento") is not None else "")
                       + f". Partes: {'; '.join(partes)}. Por quê: {'; '.join(rd['evidencias'])}. {RESSALVA}")
        else:
            out.append("- **Quanto pode entrar a mais por ano:** pelas contas do EduTrilha, nada a recuperar agora: a rede não deixou de receber "
                       "VAAR, a nota do ICMS está na média ou acima e não há PDDE travado por pendência. O trabalho é manter.")
    if ic and g:
        out.append(f"- **ICMS pela nota, comparado com a média de Alagoas:** nota do IQEAL {nota(ic['iqeal'])} em {g['ano']}"
                   + (" (índice preliminar, ainda pode mudar)" if g.get("preliminar") else "")
                   + f"; a média das prefeituras é {nota(g['media'])}. Com essa nota, a prefeitura {_ganha(ic['diferenca'])} por ano em relação ao que "
                   f"receberia com a nota média. O bolo é fixo: o que uma prefeitura ganha, outra perde. Cada 0,01 de nota vale cerca de "
                   f"{curto(g['valor_de_um_centesimo'])} por ano, o mesmo valor para todas as prefeituras, não importa o tamanho da rede nem da cidade.")
    s = saldo(item, ic["diferenca"] if ic else 0.0)
    if s:
        tot, vaar, p = s
        out.append(f"- **Saldo do resultado no mapa da Governança estadual:** {_ganha(tot)} por ano ({'+' if p >= 0 else '−'}{pct(abs(p), 1)} do gasto com "
                   f"educação, faixa \"{faixa(p)}\"). A conta soma o VAAR por ano ({_ganha(vaar)}: o que recebeu menos o que deixou de "
                   f"receber em 2025 e 2026) e o ICMS contra a nota média. No mapa, azul é quem ganha com o resultado e vermelho, quem perde.")
    if pd and pd["com_pendencia"]:
        out.append(f"- **PDDE travado nas escolas em {pd['ano']}:** {pd['com_pendencia']} de {pd['escolas']} escolas com pendência; "
                   f"{curto(pd['travado'])} previstos que não entraram. Os caixas escolares tinham {curto(pd['saldo_em_conta'])} em conta. "
                   "A lista das escolas e o que fazer estão na seção do PDDE desta ficha.")
    if out:
        out.append(f"- **De onde vêm estes números:** {FONTES} Na tela Governança estadual do Observatório EduTrilha, os mesmos números aparecem no mapa e no radar.")
    return out


def arquivo_estado(gov: dict, uf_nome: str, data: str) -> str:
    """Arquivo do estado: o radar somado, o ICMS município a município e o PDDE por motivo. Município pode ser listado; escola, não."""
    icms_i, _r, _p = indices(gov)
    radar = gov.get("radar") or []
    g, pdde = gov.get("icms") or {}, gov.get("pdde") or {}
    soma = lambda k: sum(r[k] for r in radar)  # noqa: E731
    com = [r for r in radar if r["total"] >= 1]
    l = [f"# {uf_nome}: governança estadual, onde o dinheiro da educação das prefeituras pode crescer",
         f"Dados do banco do Observatório EduTrilha de {data}. Os mesmos números da tela Governança estadual (mapa, radar, ICMS e PDDE). "
         f"{RESSALVA} {FONTES}", "",
         f"## {uf_nome}: quanto as redes municipais podem trazer a mais por ano",
         f"- **{uf_nome}, soma das {len(radar)} redes municipais:** cerca de {curto(soma('total'))} por ano. Do VAAR, {curto(soma('vaar'))}; do ICMS, se cada "
         f"nota abaixo da média chegar à média, {curto(soma('icms'))}; do PDDE travado, {curto(soma('pdde'))} (só onde há PDDE por escola).",
         f"- **{uf_nome}, quantas redes têm dinheiro a recuperar:** {len(com)} de {len(radar)}. As outras recebem o VAAR, têm nota na média ou acima e não têm PDDE travado.", ""]
    l.append(f"## {uf_nome}: dinheiro a recuperar por rede municipal, em reais por ano (ordem alfabética)")
    for r in sorted(com, key=lambda r: r["nome"]):
        l.append(f"- **{r['nome']}, pode entrar a mais por ano:** cerca de {curto(r['total'])}"
                 + (f" ({pct(r['porcento'], 1)} do gasto com educação)" if r.get("porcento") is not None else "")
                 + "; " + ", ".join(f"{rot} {curto(r[k])}" for k, rot in (("vaar", "VAAR"), ("icms", "ICMS até a média"), ("pdde", "PDDE travado")) if r[k] >= 1)
                 + f". Por quê: {'; '.join(r['evidencias'])}.")
    maiores = sorted(com, key=lambda r: -r["total"])[:10]
    prop = sorted((r for r in com if r.get("porcento") is not None), key=lambda r: -r["porcento"])[:10]
    l += ["", f"## {uf_nome}: onde a oportunidade é maior",
          "- **Maiores valores em reais por ano:** " + "; ".join(f"{r['nome']}, {curto(r['total'])}" for r in maiores) + ".",
          "- **Maiores em proporção do gasto com educação (pesa mais na rede pequena):** " + "; ".join(f"{r['nome']}, {pct(r['porcento'], 1)}" for r in prop) + ".", ""]
    if g:
        itens = g["itens"]
        acima = [i for i in itens if i["diferenca"] > 0]
        l += [f"## {uf_nome}: ICMS pela nota da educação, cada prefeitura comparada com a nota média",
              f"- **{uf_nome}, como funciona a comparação:** o Estado reparte uma parte fixa do ICMS das prefeituras pela nota de qualidade da educação (IQEAL). "
              f"Em {g['ano']}{' (índice preliminar)' if g.get('preliminar') else ''}, a nota média é {nota(g['media'])} e cada 0,01 de nota vale cerca de "
              f"{curto(g['valor_de_um_centesimo'])} por ano, o mesmo para todas. A conta: (nota da prefeitura − nota média) × 100 × o valor de 0,01. "
              f"{len(acima)} prefeituras estão acima da média e {len(itens) - len(acima)} abaixo. O que uma ganha, outra perde.", ""]
        for i in itens:
            l.append(f"- **{i['nome']}, ICMS pela nota em {g['ano']}:** nota {nota(i['iqeal'])}; {_ganha(i['diferenca'])} por ano em relação à nota média"
                     + (f"; recebe pela nota cerca de {curto(i['estimado'])}" if i.get("estimado") else "") + ".")
        l.append("")
    if pdde:
        l += [f"## {uf_nome}: PDDE travado por pendência nas escolas municipais ({', '.join(map(str, pdde['anos']))})",
              f"- **{uf_nome}, de onde vem:** FNDE, PDDE Info, nas {len(pdde['municipios'])} prefeituras com PDDE por escola carregado. Uma escola com dois motivos conta nos dois."]
        for m in pdde["motivos"]:
            l.append(f"- **{uf_nome}, motivo \"{m['motivo']}\":** {m['escolas']} escola{'s' if m['escolas'] != 1 else ''}; {curto(m['travado'])} previstos que não entraram.")
        for m in pdde["municipios"]:
            if m["com_pendencia"]:
                l.append(f"- **{m['nome']}, PDDE em {m['ano']}:** {m['com_pendencia']} de {m['escolas']} escolas com pendência; {curto(m['travado'])} travados; "
                         f"{curto(m['saldo_em_conta'])} em conta nos caixas escolares.")
        if pdde.get("como_resolver"):
            l.append(f"- **{uf_nome}, o que destrava o PDDE** (regra do FNDE):")
            l += [f"  - {t}" for t in pdde["como_resolver"]]
    return "\n".join(l).rstrip() + "\n"
