#!/usr/bin/env python3
"""Baixa a receita realizada (DCA, Anexo I-C) do Siconfi/Tesouro para municípios e capitais e grava um CSV; depois carregue com psql \\copy.
Uso: siconfi_receitas.py SAIDA.csv ANO_INI ANO_FIM [CODIGO_IBGE ...]   (sem códigos: os 102 de AL + capitais do Nordeste)
API pública (sem credencial). Uma chamada por município e ano (~1 s). Só leitura na API; o CSV é a cópia bruta (staging).
"""
import csv, json, subprocess, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt/dca"
CAPITAIS_NE = [2111300, 2211001, 2304400, 2507507, 2611606, 2704302, 2408102, 2927408, 2800308]  # São Luís, Teresina, Fortaleza, J.Pessoa, Recife, Maceió, Natal, Salvador, Aracaju


def psql(sql):
    return subprocess.run(["psql", "-d", "edutrilha", "-At", "-c", sql], capture_output=True, text=True, check=True).stdout.split()


def pega(cod, ano, tentativas=4):
    q = urllib.parse.urlencode({"an_exercicio": ano, "id_ente": cod, "no_anexo": "DCA-Anexo I-C"})
    for t in range(tentativas):
        try:
            with urllib.request.urlopen(f"{URL}?{q}", timeout=60) as r:
                d = json.load(r)
            itens = d.get("items", [])
            while d.get("hasMore"):
                q2 = urllib.parse.urlencode({"an_exercicio": ano, "id_ente": cod, "no_anexo": "DCA-Anexo I-C", "offset": len(itens)})
                with urllib.request.urlopen(f"{URL}?{q2}", timeout=60) as r:
                    d = json.load(r)
                itens += d.get("items", [])
            return cod, ano, itens
        except Exception as e:
            time.sleep(2 * (t + 1))
            err = e
    return cod, ano, f"ERRO {err}"


def main():
    saida, a0, a1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    cods = [int(c) for c in sys.argv[4:]] or sorted(set(int(c) for c in psql("select codigo_ibge from observatorio.municipios where uf='AL'")) | set(CAPITAIS_NE))
    tarefas = [(c, a) for c in cods for a in range(a0, a1 + 1)]
    ok = vazio = erro = 0
    with open(saida, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["codigo_ibge", "ano_referencia", "cod_conta", "conta", "coluna", "valor", "populacao"])
        with ThreadPoolExecutor(6) as ex:
            for cod, ano, itens in ex.map(lambda t: pega(*t), tarefas):
                if isinstance(itens, str):
                    erro += 1
                    print(cod, ano, itens, file=sys.stderr)
                    continue
                if not itens:
                    vazio += 1
                    continue
                ok += 1
                for x in itens:
                    w.writerow([cod, ano, x["cod_conta"], x["conta"], x["coluna"], x["valor"], x.get("populacao")])
    print(f"{len(tarefas)} chamadas: {ok} com dado, {vazio} vazias, {erro} com erro -> {saida}")


main()
