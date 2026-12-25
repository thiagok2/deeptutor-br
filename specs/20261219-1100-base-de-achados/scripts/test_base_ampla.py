"""Testes do gerador da base ampla (base_ampla.py).

  PYTHONPATH=<sis2tea-backend>:. <backend>/.venv/bin/python -m pytest -q test_base_ampla.py
Os testes com banco usam o banco local (postgresql://localhost/edutrilha) e só leem.
"""
import os
import re

import pytest

import base_ampla as ba
import bloco_escola as be
import fontes_ficha
import secoes_rede as sr

BANCO = os.environ.get("BASE_AMPLA_BANCO", "postgresql://localhost/edutrilha")


def _rede(nome="Vazia", m=None, item=None, alunos=None):
    return {"codigo": "2799999", "nome": nome, "uf": "AL", "item": item, "m": m or {k: None for k, *_ in ba.INDICADORES},
            "alunos": alunos, "populacao": None, "a_conferir": None, "parecidos": [], "series": {}, "maior_alavanca": None}


def test_rede_sem_nenhum_dado_nao_quebra_e_diz_que_nao_se_sabe():
    """Município sem nada no banco: a ficha sai, sem 'None', sem zero inventado, e diz que não se sabe."""
    outra = _rede("Outra", m={**{k: None for k, *_ in ba.INDICADORES}, "ideb_ai": 6.0, "renda": 700.0}, alunos=1000)
    vazia = _rede()
    est = ba.Estado([vazia, outra])
    c = {"linhas": {}, "series": {}, "ideb": [], "extras": [], "porte": {}}
    texto = ba.ficha(vazia, c, {}, None, est, "22/12/2026", "Alagoas", {}, {}, {}, {})
    assert not re.search(r"\bNone\b|\bnan\b", texto)  # palavra inteira: "Financiamento" tem "nan"
    assert "não se sabe" in texto.lower()
    assert "R$ 0" not in texto and " 0%" not in texto


def test_etapa_que_a_rede_nao_tem_e_nao_se_aplica():
    r = _rede(alunos=500)
    r["series"] = {"matriculas_anos_finais_municipal": {2025: 0.0}, "matriculas_anos_iniciais_municipal": {2025: 500.0}}
    linhas = " ".join(ba.nao_se_sabe(r))
    assert "Não se aplica" in linhas and "Ideb anos finais" in linhas
    assert "Não se sabe" in linhas and "Ideb anos iniciais" in linhas


def _ideb(ideb, nota, rend, lp=None, mt=None, motivo=None):
    return {"ideb": ideb, "nota": nota, "rendimento": rend, "portugues": lp, "matematica": mt, "motivo": motivo}


def test_ideb_antigo_de_escola_vira_historico():
    r = _rede("Teste")
    escolas = {"1": {"nome": "ESCOLA A", "ideb": {}}}
    extra = {"1": {"ideb": {"ANOS_FINAIS": {2017: _ideb(4.0, 4.2, 0.95), 2019: _ideb(4.2, 4.4, 0.95)},
                            "ANOS_INICIAIS": {2023: _ideb(5.0, 5.2, 0.96), 2025: _ideb(5.5, 5.6, 0.98)}}}}
    censo = {"1": {"nome": "ESCOLA A", "edicao": 2025, "etapas": "AI", "alunos": 100, "turmas": 5, "alunos_por_turma": 20.0, "professores": 6,
                   "inse_nivel": 3, "localizacao": "URBANA"}}
    texto = "\n".join(ba.escolas_secao(r, {}, escolas, censo, extra))
    assert "Só histórico: no Censo de 2025 a escola não oferece mais os anos finais" in texto
    assert "anos iniciais:** 2019: a escola não tinha a etapa · 2021: a escola não tinha a etapa · 2023: 5,0" in texto
    assert "### [Escola A](https://edutrilha.com.br/observatorio/escola/1) (Teste, Inep 1)" in texto


# ---------------------------------------------------------------- bloco da escola (spec 20261224-1100, D3)

def test_p1_toda_etapa_com_ideb_mostra_as_quatro_edicoes_com_o_motivo():
    linhas = {2019: _ideb(4.0, 4.78, 0.83, 177.7, 187.6), 2021: _ideb(None, None, None), 2023: _ideb(None, None, None, motivo="ND"),
              2025: _ideb(5.9, 6.01, 0.99, 208.8, 222.5)}
    t = be.edicoes_txt(linhas)
    assert [x.split(":")[0] for x in t.split(" · ")] == ["2019", "2021", "2023", "2025"]
    assert "2021: sem nota divulgada" in t and "2023: não divulgado pelo Inep por participantes insuficientes no Saeb" in t
    assert "2025: 5,9 (aprendizagem 6,01 × aprovação 99%; português 208,8; matemática 222,5)" in t
    assert be.edicoes_txt({2025: _ideb(5.0, 5.1, 0.98)}).startswith("2019: a escola não tinha a etapa · 2021: a escola não tinha a etapa")


def test_trajetoria_por_regra_fixa_e_a_mesma_conta_do_observatorio():
    padre = {2019: _ideb(4.0, 4.78, 0.83), 2021: _ideb(None, None, None), 2023: _ideb(6.0, 6.33, 0.94), 2025: _ideb(5.9, 6.01, 0.99)}
    # Pela divisão do cartão "O que puxou o Ideb": nota 1,23 × 0,91 = 1,12 contra aprovação 0,16 × 5,40 = 0,86.
    assert be.trajetoria(padre) == "subiu 1,9 desde 2019, pela aprendizagem; estável no último ciclo (2023 a 2025)."
    queda = {2023: _ideb(5.2, 5.45, 0.96), 2025: _ideb(4.3, 4.56, 0.94)}
    assert be.trajetoria(queda) == "caiu 0,9 no último ciclo (2023 a 2025), pela aprendizagem: queda grande."
    assert be.trajetoria({2025: _ideb(5.0, 5.1, 0.98)}) is None


def test_faixas_do_saeb_pela_distancia_do_corte():
    assert be.faixa_saeb(208.8, 200) == "já no adequado"
    assert be.faixa_saeb(222.5, 225) == "faltam 2,5, perto de chegar"
    assert be.faixa_saeb(210, 225) == "faltam 15,0, no caminho"
    assert be.faixa_saeb(236.3, 300) == "faltam 63,7, muito atrás"


def test_fluxo_mostra_a_serie_que_destoa_da_etapa():
    rend = {2023: {"ANOS_FINAIS": {"aprovacao": 96.0, "reprovacao": 2.4, "abandono": 1.6}},
            2025: {"ANOS_FINAIS": {"aprovacao": 94.1, "reprovacao": 2.1, "abandono": 3.8}}}
    aprov = {("ANOS_FINAIS", 2025): {0: 94.1, 1: 97.0, 3: 84.0}}
    t = be.fluxo(rend, aprov, [("ANOS_FINAIS", "anos finais")])
    assert "anos finais: aprovação 94,1%, reprovação 2,1%, abandono 3,8% (abandono em 2023: 1,6%)" in t
    assert "8º ano com 84,0%" in t and "6º ano" not in t


def test_cmei_tem_itens_infantis_e_nao_tem_laboratorio():
    c = {"edicao": 2025, "matriculas_anos_iniciais": 0, "matriculas_anos_finais": 0, "matriculas_creche": 80, "tem_banheiro": True,
         "tem_parque_infantil": True, "tem_sala_repouso": False, "tem_laboratorio_ciencias": False, "tem_quadra_esportes": False,
         "tem_conselho_escolar": True, "tem_gremio_estudantil": False}
    t = be.escola_txt(c)
    assert "parque infantil" in t and "sala de repouso" in t
    assert "laboratório" not in t and "quadra" not in t and "grêmio" not in t and "computador" not in t
    assert be.perfil(c | {"alunos": 80}, {}, {}, None).startswith("- **Perfil (Censo 2025):** creche;")


def test_nome_da_escola_com_siglas_e_romanos():
    assert ba.nome_escola("CMEI MARIA DA SILVA II") == "CMEI Maria da Silva II"
    assert ba.nome_escola("EMEIF JOSE DOS SANTOS") == "EMEIF Jose dos Santos"


def test_fonte_mapeada_ganha_link_e_a_outra_fica_como_esta():
    t = fontes_ficha.linkar("- a. Fonte: Siope.\n- b. Fonte: MDS.\n- c. Fonte: Inep, taxas de transição.")
    assert "Fonte: [Siope](https://www.gov.br/fnde/pt-br/assuntos/sistemas/siope)." in t
    assert "Fonte: MDS." in t and "[Inep, taxas de transição](https://www.gov.br/inep/" in t
    for rotulo in fontes_ficha.FONTE_LINK:  # toda chave do mapa existe na lista oficial
        assert fontes_ficha.url(rotulo), rotulo


def test_aviso_do_saeb_vem_antes_da_participacao():
    ctx = {"saeb_publicas_5ef_participacao_percentual": {2023: 96.1}, "saeb_publicas_5ef_escolas_abaixo_80": {2023: 2.0},
           "saeb_publicas_5ef_escolas_avaliadas": {2023: 118.0}}
    linhas = sr.saeb_rede_txt({}, ctx)
    assert "o Saeb não separa rede municipal de estadual" in linhas[0] and "96,1%" not in linhas[0]
    assert "2023: 96,1% dos alunos, 2 de 118 escolas abaixo de 80%" in linhas[1]


def test_vaar_diz_a_condicao_que_falhou_e_o_ano_ainda_nao_pago():
    v = {"disponivel": True, "anos": [{"ano": 2025, "situacao": "zerada", "falhas": ["III"], "mudanca": -0.36, "valor": 0},
                                     {"ano": 2027, "situacao": "dois", "falhas": None, "mudanca": 0.34, "valor": None}]}
    t = "\n".join(sr.vaar_condicoes(v))
    assert "VAAR de 2025, condições:** zerada por uma condição, sem melhorar a aprendizagem; não cumpriu a condição III (reduzir a desigualdade de aprendizagem); aprendizagem caiu 0,36" in t
    assert "VAAR de 2027, condições:** vai receber pelos dois resultados" in t


def test_dinheiro_uniao_e_rede_e_valor_a_conferir():
    d = {"entra": [], "outros": [], "vai": [{"nome": "Gasto com creche", "unidade": "R$", "valores": [
        {"ano": 2024, "valor": 7_500_000.0, "a_conferir": "valor redondo (R$ 7.500.000)"}, {"ano": 2025, "valor": 16_300_000.0, "a_conferir": None}]}],
         "uniao_rede": [{"area": "transporte", "programa": "PNATE", "anos": [{"ano": 2025, "uniao": 35_000.0, "rede": 95_400_000.0,
                                                                            "proprio": 95_365_000.0, "proprio_percentual": 100.0}]}],
         "falta": None, "cuidado": "c."}
    t = "\n".join(sr.dinheiro_txt(d))
    assert "Gasto com creche: 2024: R$ 7,5 mi · 2025: R$ 16,3 mi; a conferir: 2024, valor redondo, R$ 7.500.000." in t
    assert "a União mandou R$ 35 mil e a rede declarou R$ 95,4 mi: R$ 95,4 mi saíram do caixa da prefeitura (100%)" in t


def test_escola_fechada_vai_para_a_lista_curta():
    r = _rede("Teste")
    censo = {"1": {"nome": "ESCOLA VELHA", "edicao": 2019, "etapas": "AI", "alunos": 50, "turmas": 2, "alunos_por_turma": 25.0, "professores": 2,
                   "inse_nivel": None, "localizacao": "RURAL"}}
    texto = "\n".join(ba.escolas_secao(r, {}, {}, censo))
    assert "### " not in texto and "Escola Velha" in texto and "não aparecem no Censo" in texto


@pytest.fixture(scope="module")
def murici(tmp_path_factory):
    from app.observatorio import db
    db.configurar(BANCO)
    saida = tmp_path_factory.mktemp("base")
    import sys
    antes = sys.argv
    sys.argv = ["base_ampla", "--saida", str(saida), "--banco", BANCO]
    try:
        ba.main()
        primeira = {p: open(p, encoding="utf-8").read() for p in map(str, saida.rglob("*.md"))}
        ba.main()
        segunda = {p: open(p, encoding="utf-8").read() for p in map(str, saida.rglob("*.md"))}
    finally:
        sys.argv = antes
    return saida, primeira, segunda


def test_rodar_de_novo_nao_muda_nada(murici):
    _, primeira, segunda = murici
    assert len(primeira) == 108 and primeira == segunda  # 102 fichas + 6 do estado (caixa e compras desde 25/12)


def test_numeros_de_murici_batem_com_a_api(murici):
    from app.observatorio import comparar, plano
    saida, _, _ = murici
    texto = open(saida / "municipios-al" / "2705507-murici-ficha.md", encoding="utf-8").read()
    c = comparar.do_municipio({"codigo_ibge": 2705507, "nome": "Murici", "uf": "AL"})
    assert ba.reais(c["linhas"]["gasto_por_aluno"]["valor"]) in texto
    assert ba.aviso_conferir(c["a_conferir"]) in texto  # o aviso do backend, reescrito para não soar como elogio
    assert "não é prova de qualidade" in texto
    assert "sem posição no estado até ser conferido" in texto
    assert "https://edutrilha.com.br/observatorio/municipio/2705507/plano" in texto  # links das telas do município  # resultado a conferir não ganha lugar no ranking
    assert "se destaca" not in texto or "Ideb anos iniciais, 9,2" not in texto
    p = plano.da_rede(2705507, "Murici", "AL")
    for a in p["alavancas"]:
        assert a["fala"].replace(" " + ba.RESSALVA, "") in texto  # a ressalva vai uma vez por seção (B2)
    # roteiro da tela (spec 20261225-1630, R1): as partes na ordem do Panorama da rede, cada uma com o link da âncora
    roteiro = ["Início: como está a rede", "1.1 Como está o Ideb", "1.2 Como está o Ideb", "2.1 O que ajuda a explicar o Ideb",
               "3.1 O impacto no dinheiro", "3.3 O impacto no dinheiro: quanto entra", "3.4 O impacto no dinheiro: onde vai",
               "3.5 O impacto no dinheiro: as regras", "3.6 O impacto no dinheiro: quanto dá para ganhar",
               "para aprofundar: perguntas que o gestor faz", "para aprofundar: o que não se sabe", "cada escola da rede"]
    lugares = [texto.find(f"## Murici: {t}") for t in roteiro]
    assert all(x >= 0 for x in lugares), [t for t, x in zip(roteiro, lugares) if x < 0]
    assert lugares == sorted(lugares)
    inicio = texto[lugares[0]:lugares[1]]
    assert "PDDE nas escolas municipais" in inicio and "paga pessoas" in inicio  # números principais do último ano (R1)
    assert "0,0%" not in inicio.split("paga pessoas")[1].split("\n")[0]  # matriz sem pessoal é "sem dado", não zero
    for ancora in ("ideb", "explica", "dinheiro"):
        assert f"https://edutrilha.com.br/observatorio/municipio/2705507/plano#{ancora}" in texto


def _escolas(texto: str) -> str:
    esc = texto.split(": cada escola da rede\n", 1)[1] if ": cada escola da rede\n" in texto else ""
    return esc.split(": de onde vêm os números desta ficha\n", 1)[0]  # a seção das fontes (R13) vem depois das escolas


def test_p2_ideb_mostrado_e_aprendizagem_vezes_aprovacao(murici):
    _, primeira, _ = murici
    achados = 0
    for texto in primeira.values():
        for ideb, nota, aprov in re.findall(r"(\d+,\d) \(aprendizagem (\d+,\d+) × aprovação (\d+)%", _escolas(texto)):
            achados += 1
            assert abs(float(nota.replace(",", ".")) * int(aprov) / 100 - float(ideb.replace(",", "."))) <= 0.1, (ideb, nota, aprov)
    assert achados > 1000


def test_p3_p4_legenda_diz_o_que_e_do_edutrilha_e_escola_nao_tem_microdado(murici):
    _, primeira, _ = murici
    texto = next(t for c, t in primeira.items() if c.endswith("2704302-maceio-ficha.md"))
    legenda = texto.split(": como ler o bloco de cada escola\n", 1)[1].split("\n## ", 1)[0]
    for item in ("Trajetória (regra do EduTrilha)", "Faixas (do EduTrilha)", "A conferir (regra do EduTrilha)"):
        assert item in legenda
    for texto in primeira.values():  # P4: nada dos microdados do Saeb (participação, questionários) por escola
        esc = _escolas(texto)
        assert "microdados" not in esc and "respostas)" not in esc and "abaixo de 80%" not in esc


def test_p6_fonte_mapeada_sempre_tem_link(murici):
    _, primeira, _ = murici
    for caminho, texto in primeira.items():
        for rotulo in re.findall(r"Fonte: (?!\[)([^.;\n\[]+)", texto):
            assert rotulo.strip() not in fontes_ficha.FONTE_LINK, (caminho, rotulo)


def test_aviso_do_saeb_sempre_que_a_participacao_aparece(murici):
    _, primeira, _ = murici
    vistos = 0
    for caminho, texto in primeira.items():
        for linha in texto.splitlines():
            if "articipação no Saeb, escolas públicas" in linha:
                vistos += 1
                assert linha.index("não separa rede municipal de estadual") < linha.index("Fonte:"), caminho
    assert vistos >= 100


def test_maceio_nao_tem_aviso_e_nenhuma_ficha_tem_defeito(murici):
    saida, primeira, _ = murici
    maceio = open(saida / "municipios-al" / "2704302-maceio-ficha.md", encoding="utf-8").read()
    assert "A conferir: Ideb" not in maceio
    for caminho, texto in primeira.items():
        assert not re.search(r"\bNone\b|\bnan\b|\binf\b|\{|\}", texto), caminho
        assert "|---" not in texto, caminho  # sem tabela: o pedaço cortado perderia o cabeçalho


def test_dinheiro_por_tipo_e_por_fonte():
    linha = lambda nome, v: {"nome": nome, "unidade": "R$", "valores": [{"ano": 2025, "valor": v, "a_conferir": None}]}
    t = "\n".join(sr.dinheiro_txt({"entra": [], "vai": [], "outros": [], "uniao_rede": [],
                                   "por_tipo": [linha("Despesa com educação: pessoal", 383_600_000.0)],
                                   "por_fonte": [linha("Despesa com educação paga com o Fundeb", 356_100_000.0)]}))
    assert "Despesa com educação por tipo, pela contabilidade enviada ao Tesouro, de 2021 a 2025:** Fonte: Siconfi" in t
    assert "Despesa com educação: pessoal: 2025: R$ 383,6 mi." in t
    assert "Com que dinheiro a educação foi paga (fonte de recurso)" in t


def test_pdde_da_escola_pago_devido_e_suspensao_sem_saldo():
    import bloco_escola as be

    pdde = {2024: [{"programa": "PDDE Básico", "devido": 16_890.0, "pago": 8_445.0}],
            2025: [{"programa": "PDDE Básico", "devido": 16_890.0, "pago": 16_890.0}, {"programa": "Escola das Adolescências", "devido": 13_000.0, "pago": 13_000.0}]}
    pdde[2020] = [{"programa": "PDDE", "devido": 3_720.0, "pago": None}]
    t = be.pdde_txt(pdde, {2024: {"saldo_em_conta": None, "prestacao_suspensa": False}, 2025: {"saldo_em_conta": 1_000.5, "prestacao_suspensa": True,
                                                                                              "pendencias": "prestação de contas do caixa escolar pendente"}})
    assert "2020: não informado (R$ 3,7 mil previstos)" in t
    assert "2024: R$ 16,9 mil" not in t and "2024: R$ 8,4 mil (R$ 8,4 mil devidos e não pagos); 2025: R$ 29,9 mil." in t
    assert "Em 2025: Escola das Adolescências e PDDE Básico." in t
    assert "Saldo em conta" not in t  # varia muito, sobretudo no fim do ano (25/12)
    assert "Em 2025, o PDDE Info apontava: prestação de contas do caixa escolar pendente; com pendência" in t
    assert be.pdde_txt({}, {}) is None


def test_linha_do_tempo_na_ficha_com_fonte_e_certeza():
    itens = [{"data": "2015-11-23", "ano": 2015, "tema": "plano", "texto": "PME aprovado pela Lei nº 6.493.", "fonte": "Diário Oficial",
              "link": "https://exemplo.org/a", "certeza": "confirmado"},
             {"data": None, "ano": 2024, "tema": "programa", "texto": "Adesão ao tempo integral", "fonte": "Secretaria", "link": None, "certeza": "informado"}]
    t = "\n".join(sr.linha_do_tempo_txt(itens))
    assert "- **23/11/2015 (plano):** PME aprovado pela Lei nº 6.493. Fonte: [Diário Oficial](https://exemplo.org/a); confirmado." in t
    assert "- **2024 (programa):** Adesão ao tempo integral. Fonte: Secretaria; informado pela rede." in t
    assert t.startswith("- **Cuidado ao ler:** Texto livre") and sr.linha_do_tempo_txt([]) == []


def test_cobertura_vem_antes_dos_numeros_na_ficha():
    d = {"cobertura": {"despesa": ["Total de referência: R$ 776,0 mi.", "Por tipo: 100% desse total."], "fora": ["O que a rede estadual gasta."],
                       "receita": ["ICMS educacional não aparece separado."]}}
    t = sr.cobertura_txt(d)
    assert t[0] == "- **Atenção, o que estes números cobrem:** Total de referência: R$ 776,0 mi. Por tipo: 100% desse total."
    assert t[1].startswith("- **Fica fora desse total:**") and "ICMS educacional" in t[2]
    assert sr.cobertura_txt({}) == []


def test_pdde_na_rede_vem_com_a_explicacao():
    d = {"entra": [{"indicador": "pdde_repasse_rede_municipal", "nome": "PDDE pago aos caixas escolares das escolas municipais", "unidade": "R$",
                    "valores": [{"ano": 2025, "valor": 2_050_000.0, "a_conferir": None}]}], "vai": [], "outros": [], "uniao_rede": []}
    t = "\n".join(sr.dinheiro_txt(d))
    assert "PDDE pago aos caixas escolares das escolas municipais: 2025: R$ 2,0 mi." in t
    assert "- **O que é o PDDE:** Programa Dinheiro Direto na Escola" in t and "pendência suspende o repasse" in t


def test_pdde_nas_escolas_da_rede_na_ficha():
    d = {"ano": 2025, "itens": [{"nome": "ESCOLA A", "pago": 20_000.0, "devido": 20_000.0, "suspensa": False},
                                {"nome": "ESCOLA B", "pago": 0.0, "devido": 8_000.0, "suspensa": True,
                                 "pendencias": "prestação de contas do caixa escolar pendente; mandato do dirigente do caixa escolar vencido"}],
         "motivos": ["prestação de contas pendente", "mandato vencido"]}
    t = "\n".join(sr.pdde_escolas_txt(d))
    assert "PDDE nas escolas municipais em 2025:** R$ 20 mil pagos a 1 de 2 escolas; R$ 8 mil previstos e não pagos." in t
    assert "em 2025: prestação de contas do caixa escolar pendente (1):** Escola B. Juntas receberam R$ 0 de R$ 8 mil previstos." in t
    assert "mandato do dirigente do caixa escolar vencido (1):** Escola B." in t and "Maiores valores" not in t
    assert "Tipos de pendência que impedem a escola de receber o PDDE, e o que fazer** (regra do FNDE)" in t
    assert "\n  - prestação de contas pendente\n  - mandato vencido" in t
    assert sr.pdde_escolas_txt({}) == []


def test_impostos_um_a_um_viram_link_para_o_observatorio():
    """Pedido de 25/12: imposto não depende de resultado; a ficha aponta a tela em vez de listar."""
    d = {"entra": [], "vai": [], "outros": [], "uniao_rede": [],
         "de_onde": [{"indicador": "receita_imposto_iss", "nome": "Receita: ISS", "unidade": "R$",
                      "valores": [{"ano": 2025, "valor": 610_300_000.0, "a_conferir": None}]}]}
    t = "\n".join(sr.dinheiro_txt(d, "2704302"))
    assert "Receita: ISS" not in t
    assert "observatorio/municipio/2704302/financiamento#secao-receita_msc" in t


def test_compras_de_educacao_na_ficha():
    item = lambda cat, v, **k: {"ano": 2025, "categoria": cat, "valor": v, "objeto": "AQUISIÇÃO DE LIVROS", "modalidade": "Pregão",
                                "fornecedor": "EDITORA X LTDA", "a_conferir": None, **k}
    d = {"itens": [item("sistema de ensino, apostila e livro", 2_000_000.0), item("software: saúde", 900_000.0),
                   item("formação de professores", 500_000.0, a_conferir="Valor fora do comum.")], "cuidado": "Valor homologado."}
    t = "\n".join(sr.compras_txt(d, "2702306"))
    assert "R$ 2,0 mi no total" in t and "software: saúde" not in t
    assert "fornecedor EDITORA X LTDA" in t and "Aquisição de livros" in t
    assert "valor a conferir (fora da soma):** 1" in t and "2702306/plano#agindo" in t
    assert sr.compras_txt({"itens": []}, "1") == []


def test_dinheiro_que_depende_de_resultado_abre_a_secao():
    d = {"cobertura": {"despesa": ["Total."], "fora": ["Estadual."], "receita": ["Impostos."],
                       "resultado": ["Prêmio do Fundeb por melhorar (VAAR): a rede recebeu R$ 2,0 mi em 2025."],
                       "travado": ["PDDE: 27 escolas com pendência em 2025 deixaram de receber R$ 455 mil."]}}
    t = sr.cobertura_txt(d)
    assert t[0].startswith("- **Dinheiro que depende de resultado** (já está dentro do Fundeb e do ICMS")
    assert t[1] == "  - Prêmio do Fundeb por melhorar (VAAR): a rede recebeu R$ 2,0 mi em 2025." and t[2].startswith("  - Como funciona: o VAAR")
    assert "Fonte: Sefaz-AL, Índices de Participação dos Municípios no ICMS" in t[3]
    assert t[4] == "- **Dinheiro travado ou que deixou de entrar:**" and "27 escolas" in t[5]
    assert t[6].startswith("- **Atenção, o que estes números cobrem:**") and "BR-cada-receita-como-gastar.md" in t[-1]


def test_r13_toda_fonte_da_ficha_diz_quem_produz_e_de_onde_tiramos(murici):
    """Spec 20261224-1254, R13: a seção do fim lista cada fonte citada; rótulo sem entrada em ORIGEM_ROTULO falha aqui."""
    _, primeira, _ = murici
    for caminho, texto in primeira.items():
        if not caminho.endswith("-ficha.md"):
            continue
        sem = [r for r in fontes_ficha.rotulos(texto) if r not in fontes_ficha.ORIGEM_ROTULO]
        assert sem == [], (caminho, sem)
        fim = texto.split(": de onde vêm os números desta ficha\n", 1)[1]
        assert "quem produz o dado: a prefeitura, que declara os gastos com educação ao FNDE. De onde o EduTrilha tirou: dados abertos do SIOPE" in fim


def test_governanca_na_ficha_repete_a_conta_da_tela():
    """Spec 20261224-1254, R12 e caminho do dado: radar, ICMS contra a média, saldo do mapa e PDDE travado, como na tela."""
    import governanca_ficha as gf
    gov = {"icms": {"ano": 2027, "preliminar": True, "media": 0.5, "valor_de_um_centesimo": 70000.0,
                    "itens": [{"codigo": "2799999", "nome": "Vazia", "iqeal": 0.45, "estimado": 1_000_000.0, "diferenca": -350000.0},
                              {"codigo": "2799998", "nome": "Outra", "iqeal": 0.55, "estimado": 2_000_000.0, "diferenca": 350000.0}]},
           "pdde": {"anos": [2025], "motivos": [{"motivo": "sem caixa escolar", "escolas": 1, "travado": 8000.0}], "como_resolver": ["Resolve criando o caixa."],
                    "municipios": [{"codigo": "2799999", "nome": "Vazia", "ano": 2025, "escolas": 10, "com_pendencia": 1, "travado": 8000.0}]},
           "radar": [{"codigo": "2799999", "nome": "Vazia", "alunos": 1000, "gasto": 10_000_000.0, "vaar": 500000.0, "icms": 350000.0, "pdde": 8000.0,
                      "pdde_com_dado": True, "total": 858000.0, "porcento": 8.58, "evidencias": ["deixou de receber VAAR em 2025 e 2026"]},
                     {"codigo": "2799998", "nome": "Outra", "alunos": 900, "gasto": 9_000_000.0, "vaar": 0.0, "icms": 0.0, "pdde": 0.0,
                      "pdde_com_dado": False, "total": 0.0, "porcento": 0.0, "evidencias": []}]}
    item = {"alunos": 1000, "gasto": 10_000_000.0, "recebido_2025": 0.0, "recebido_2026": 0.0, "perda_min": 800_000.0, "perda_max": 1_200_000.0}
    linhas = gf.secao_rede("2799999", item, gov)
    texto = "\n".join(linhas)
    assert all(l.startswith("- **") for l in linhas)
    assert "cerca de R$ 858 mil, 8,6% do que a rede gastou" in texto
    assert "perde R$ 350 mil por ano em relação ao que receberia com a nota média" in texto
    # saldo do mapa: VAAR por ano = (0 + 0 − 1.000.000) / 2 = −500 mil; mais −350 mil do ICMS = −850 mil, −8,5% do gasto
    assert "perde R$ 850 mil por ano (−8,5% do gasto com educação, faixa \"perde 4% ou mais\")" in texto
    assert "1 de 10 escolas com pendência" in texto and "em conta" not in texto
    outra = "\n".join(gf.secao_rede("2799998", None, gov))
    assert "nada a recuperar agora" in outra and "ganha R$ 350 mil" in outra
    estado = gf.arquivo_estado(gov, "Alagoas", "24/12/2026")
    assert "1 de 2" in estado and "**Vazia, pode entrar a mais por ano:**" in estado and "**Outra, pode entrar" not in estado
    assert "motivo \"sem caixa escolar\":** 1 escola;" in estado
    assert "dinheiro livre" not in estado + texto and "None" not in estado + texto and "|" not in estado + texto


def test_arquivo_do_estado_soma_pdde_repassado_e_compras_em_ordem_alfabetica():
    """Pedido de 25/12: o repasse é o principal; saldo em conta não entra (varia muito, sobretudo no fim do ano)."""
    rede = lambda nome, pago, devido: {"nome": nome, "codigo": "1", "compras": {"itens": []},  # noqa: E731
                                       "pdde": {"ano": 2025, "itens": [{"nome": "E", "pago": pago, "devido": devido, "saldo": 99_000.0}]}}
    t = sr.estado_pdde_e_compras([rede("Zé Doca", 5_000.0, 8_000.0), rede("Água Branca", 2_000.0, 2_000.0)], "Alagoas", "25/12/2026")
    assert t.index("Água Branca, PDDE") < t.index("Zé Doca, PDDE")
    assert "R$ 7.000 pagos de R$ 10.000 previstos" in t or "R$ 7 mil pagos de R$ 10 mil previstos" in t
    assert "Zé Doca, PDDE em 2025:** R$ 5" in t and "previstos não entraram" in t
    assert "saldo" not in t.lower() and "em conta" not in t


def test_ficha_nao_usa_saldo_em_conta_do_pdde():
    d = {"ano": 2025, "itens": [{"nome": "ESCOLA A", "pago": 9_000.0, "devido": 9_000.0, "saldo": 34_000.0, "suspensa": False}]}
    t = "\n".join(sr.pdde_escolas_txt(d))
    assert "saldo" not in t.lower() and "parado" not in t
