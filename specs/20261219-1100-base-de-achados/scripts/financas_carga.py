#!/usr/bin/env python3
"""Base estruturada de finanças da educação, por Estado: Siope (FNDE) e balanço da rede estadual (Siconfi). Serve para qualquer UF.

Uso: financas_carga.py UF PASTA_CACHE [ANO_INI ANO_FIM]      ex.: financas_carga.py AL ~/cache/siope 2019 2025
     financas_carga.py --visao                                só recria a visão
Grava, no banco local "edutrilha" (psql):
  staging.fnde_siope_indicador e staging.fnde_siope_subfuncao   todos os municípios da UF e o Estado (código IBGE de 2 dígitos)
  staging.tesouro_receita_dca                                    só o Estado; os municípios vêm de siconfi_receitas.py
  staging.v_financas_educacao (visão)                            uma linha por ente, ano e indicador, pronta para gerar .md
Troca só as linhas daquela UF e daquele ano; rodar de novo não duplica. O que já foi baixado fica na pasta e não é pedido de novo.
Dado público, sem credencial.
"""
import csv, io, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SIOPE = "https://www.fnde.gov.br/olinda-ide/servico/DADOS_ABERTOS_SIOPE/versao/v1/odata/{r}(Ano_Consulta=@Ano_Consulta,Num_Peri=@Num_Peri,Sig_UF=@Sig_UF)?@Ano_Consulta={a}&@Num_Peri=6&@Sig_UF='{uf}'&$format=json"
DCA = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt/dca?an_exercicio={a}&id_ente={e}&no_anexo=DCA-Anexo%20I-C"
REC = ("Indicadores_Siope", "Despesas_Funcao_Educacao_Siope")
INFANTIL = {"11": "365 - Educação Infantil (Creche)", "12": "365 - Educação Infantil (Pré-Escola)", "13": "TOTAL 365 - Educação Infantil"}  # de 2024 em diante o FNDE manda só "365"
VISAO = """
CREATE OR REPLACE VIEW staging.v_financas_educacao AS
SELECT codigo_ibge, ano_referencia AS ano, m.indicador, i.valor::numeric AS valor, 'percentual' AS unidade, 'Siope/FNDE' AS fonte
  FROM staging.fnde_siope_indicador i
  JOIN (VALUES ('1.1','ensino_pct'),('1.2','fundeb_pessoal_pct'),('1.4','fundeb_nao_aplicado_pct'),('1.5','vaat_capital_pct'),('1.6','vaat_infantil_pct'),('1.7','vaat_infantil_minimo_pct')) m(codigo, indicador) USING (codigo)
 WHERE i.valor IS NOT NULL
UNION ALL
SELECT codigo_ibge, ano_referencia, x.indicador, sum(liquidada)::numeric, 'reais', 'Siope/FNDE'
  FROM staging.fnde_siope_subfuncao s
  CROSS JOIN LATERAL (SELECT CASE
      WHEN subfuncao LIKE '365%Creche%' THEN 'gasto_creche' WHEN subfuncao LIKE '365%Pr_-Escola%' THEN 'gasto_pre_escola'
      WHEN subfuncao LIKE '361%' THEN 'gasto_fundamental' WHEN subfuncao LIKE '362%' THEN 'gasto_medio' WHEN subfuncao LIKE '366%' THEN 'gasto_eja'
      WHEN subfuncao LIKE '367%' THEN 'gasto_especial' WHEN subfuncao LIKE '122%' THEN 'gasto_administracao'
      WHEN subfuncao LIKE '306%' THEN 'gasto_merenda' WHEN subfuncao LIKE '782%' THEN 'gasto_transporte'
      WHEN subfuncao LIKE '995%' THEN 'gasto_precatorio_fundef' END AS indicador) x
 WHERE x.indicador IS NOT NULL GROUP BY 1, 2, 3
UNION ALL
SELECT codigo_ibge, ano_referencia, x.indicador, sum(valor)::numeric, 'reais', 'Siconfi/Tesouro (DCA)'
  FROM staging.tesouro_receita_dca
  CROSS JOIN LATERAL (SELECT CASE
      WHEN cod_conta IN ('RO1.7.5.1.00.0.0','RO1.7.5.8.01.0.0') THEN 'fundeb_cota'
      WHEN cod_conta IN ('RO1.7.1.5.00.0.0','RO1.7.1.8.09.0.0') THEN 'fundeb_complementacao'
      WHEN cod_conta IN ('RO1.7.1.9.56.0.0','RO1.7.1.8.13.0.0') THEN 'precatorio_fundef' END AS indicador) x
 WHERE x.indicador IS NOT NULL AND coluna = 'Receitas Brutas Realizadas' GROUP BY 1, 2, 3
UNION ALL
SELECT codigo_ibge::int, ano_referencia, indicador, valor::numeric, 'matrículas', 'Censo Escolar/Inep'
  FROM observatorio.contexto_municipio WHERE indicador LIKE 'matriculas%municipal';
COMMENT ON VIEW staging.v_financas_educacao IS 'Finanças da educação por ente, ano e indicador (valores da época). Código de 2 dígitos = rede estadual. Criada por financas_carga.py';
"""


def psql(sql, entrada=None):
    r = subprocess.run(["psql", "-d", "edutrilha", "-v", "ON_ERROR_STOP=1", "-qAt", "-1", "-c", sql] if entrada is None else ["psql", "-d", "edutrilha", "-v", "ON_ERROR_STOP=1", "-qAt", "-1", "-f", "-"], input=entrada, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr)
    return r.stdout


def baixar(url, arq):
    if not arq.exists():
        r = subprocess.run(["curl", "-sSf", "-g", "--retry", "3", "--max-time", "300", url], capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
        except ValueError:
            return []
        itens = d.get("value", d.get("items", []))
        if not itens:
            return []
        if d.get("hasMore"):
            raise SystemExit(f"resposta em páginas, não prevista: {url}")
        arq.write_text(json.dumps(itens, ensure_ascii=False))
    v = json.loads(arq.read_text())
    return v["value"] if isinstance(v, dict) else v


num = lambda x: "" if x in (None, "") else float(x)


def trocar(tabela, colunas, linhas, onde):
    """Troca, em uma transação, as linhas do recorte."""
    b = io.StringIO(); csv.writer(b, lineterminator="\n").writerows(linhas)
    psql(None, f"DELETE FROM {tabela} WHERE {onde};\nCOPY {tabela} ({', '.join(colunas)}) FROM STDIN WITH (FORMAT csv);\n{b.getvalue()}\\.\n")


def main():
    if sys.argv[1:] == ["--visao"]:
        return psql(VISAO)
    if len(sys.argv) not in (3, 5):
        raise SystemExit(__doc__)
    uf, pasta = sys.argv[1].upper(), Path(sys.argv[2]).expanduser(); a0, a1 = (int(x) for x in (sys.argv[3:5] or (2019, 2025))); pasta.mkdir(parents=True, exist_ok=True)
    mun = [int(x) for x in psql(f"select codigo_ibge from observatorio.municipios where uf='{uf}'").split()]
    est = mun[0] // 100000; cod = {str(c)[:6]: c for c in mun}; entes = ",".join(map(str, mun + [est]))
    ped = [(r, a) for r in REC for a in range(a0, a1 + 1)] + [("DCA", a) for a in range(a0, a1 + 1)]
    with ThreadPoolExecutor(6) as ex:
        V = dict(zip(ped, ex.map(lambda t: baixar(DCA.format(a=t[1], e=est) if t[0] == "DCA" else SIOPE.format(r=t[0], a=t[1], uf=uf), pasta / f"{t[0]}_{uf}_{t[1]}.json"), ped)))
    ente = lambda x: est if x["TIPO"] == "Estadual" else cod[str(x["COD_MUNI"])]
    for a in range(a0, a1 + 1):
        ind, des, dca = (V[r, a] for r in (*REC, "DCA"))
        if ind and des:
            trocar("staging.fnde_siope_indicador", ["codigo_ibge", "codigo", "nome", "valor", "fonte", "tabela_origem", "ano_referencia"],
                   [(ente(x), x["COD_EXIB"], x["NOM_INDI"], num(x["VAL_INDI"]), "FNDE, SIOPE", REC[0], a) for x in ind], f"ano_referencia={a} and codigo_ibge in ({entes})")
            sub = lambda x: INFANTIL[str(x["NUM_ORDE"])] if x["DES_SUBF"].strip() == "365" else x["DES_SUBF"]
            trocar("staging.fnde_siope_subfuncao", ["codigo_ibge", "subfuncao", "ordem", "empenhada", "liquidada", "paga", "fonte", "tabela_origem", "ano_referencia"],
                   [(ente(x), sub(x), x["NUM_ORDE"], num(x["VAL_DESP_EMPE"]), num(x["VAL_DESP_LIQU"]), num(x["VAL_DESP_PAGA"]), "FNDE, SIOPE", REC[1], a) for x in des], f"ano_referencia={a} and codigo_ibge in ({entes})")
        if dca:
            trocar("staging.tesouro_receita_dca", ["codigo_ibge", "ano_referencia", "cod_conta", "conta", "coluna", "valor", "populacao"],
                   [(est, a, x["cod_conta"], x["conta"], x["coluna"], num(x["valor"]), x.get("populacao")) for x in dca], f"ano_referencia={a} and codigo_ibge={est}")
        print(uf, a, f"Siope: {len({ente(x) for x in ind})} entes; balanço do Estado: {len(dca)} contas" + ("" if ind and des and dca else "  <- INCOMPLETO, rode de novo depois"))
    psql(VISAO)


main()
