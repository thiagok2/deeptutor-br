#!/usr/bin/env python3
"""Gera os .md de um município (rede municipal) reaproveitando os scripts de Maceió, que são a fonte única da lógica.

Uso: python3 gerar_municipio.py IBGE "Nome do Município" PREFIXO_SAIDA [SINTESE.md]
  Gera PREFIXO-escolas-municipais.md, PREFIXO-rede-rankings.md e PREFIXO-serie-historica-e-sintese.md
  O texto da síntese é escrito à mão (a partir das tabelas) e passado em SINTESE.md; sem ele, a seção é omitida.
Regra: conferir antes o par código/nome em observatorio.municipios (ver tasks.md, erro de 20/12/2026).
"""
import csv, io, os, subprocess, sys

ibge, nome, prefixo = sys.argv[1], sys.argv[2], sys.argv[3]
sintese = sys.argv[4] if len(sys.argv) > 4 else None
aqui = os.path.dirname(os.path.abspath(__file__))

conf = subprocess.run(["psql", "-d", "edutrilha", "-At", "-c", f"select nome from observatorio.municipios where codigo_ibge={int(ibge)}"], capture_output=True, text=True, check=True).stdout.strip()
if conf.lower() != nome.lower():
    sys.exit(f"Código {ibge} é '{conf}', não '{nome}'. Conferir.")


def patch(src):
    return src.replace("2704302", ibge).replace("Maceió", nome)


def rodar(script, args, edit=None):
    src = open(os.path.join(aqui, script), encoding="utf-8").read()
    if edit:
        src = edit(src)
    sys.argv = [script] + args
    exec(compile(patch(src), script, "exec"), {"__name__": "__main__"})


def sem_sintese(src):
    i = src.index('R += ["## Síntese')
    j = src.index('R += ["## Matrículas')
    bloco = ""
    if sintese:
        bloco = "R += [open(%r, encoding='utf-8').read(), '']\n" % sintese
    return src[:i] + bloco + src[j:]


rodar("escrever_escolas_maceio.py", [f"{prefixo}-escolas-municipais.md", f"{prefixo}-rede-rankings.md"])
rodar("serie_maceio.py", [f"{prefixo}-serie-historica-e-sintese.md"], sem_sintese)
