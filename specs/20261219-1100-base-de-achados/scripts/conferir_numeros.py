"""Confere que a base do gestor tem uma conta só para o VAAR que deixou de entrar.

A fonte da verdade é a conta oficial refeita (plano_de_ganho.perdas, a do Observatório): ela está na ficha da rede
(municipios-al/<rede>-ficha.md) e no plano de ganho da rede. Qualquer outra faixa de "VAAR que deixou de entrar"
nos arquivos da rede, da base comum ou do Estado é uma segunda conta, e o parceiro escolhe uma ao acaso (erro de
22/12/2026: Maceió com R$ 34,9 a 69,4 mi contra R$ 61,7 a 78,6 mi da ficha).

Uso: python3 conferir_numeros.py   (sai com erro e lista cada divergência; sem divergência, "ok")
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

G = Path(__file__).resolve().parents[3] / "conhecimento" / "gestor"
REDES = {"maceio": ("2704302-maceio", "Maceió"), "murici": ("2705507-murici", "Murici"),
         "palmeira": ("2706307-palmeira-dos-indios", "Palmeira dos Índios")}
# "R$ 1,3 mi a R$ 1,8 mi", "entre R$ 61,7 milhões e R$ 78,6 milhões", "34,9 a 69,4 milhões"
FAIXA = re.compile(r"(?:R\$\s*)?(\d+(?:,\d+)?)\s*(?:mi\b|milh(?:ão|ões))?\s*(?:a|e)\s*(?:R\$\s*)?(\d+(?:,\d+)?)\s*(mi\b|milh(?:ão|ões))")
PERDA = re.compile(r"deix(?:ou|aram|a) de (?:entrar|receber)|não recebid|perd(?:a|eu|eram)", re.IGNORECASE)


def num(x: str) -> float:
    return round(float(x.replace(",", ".")), 1)


def faixas(texto: str) -> set[tuple[float, float]]:
    return {(num(a), num(b)) for a, b, _ in FAIXA.findall(texto)}


def frases_de_perda(texto: str):
    """Linhas que falam de VAAR perdido com uma faixa em milhões; vale o VAAR da linha ou do título da seção."""
    secao = ""
    for linha in texto.splitlines():
        if linha.startswith("#"):
            secao = linha
            continue
        if ("VAAR" in linha or "VAAR" in secao) and PERDA.search(linha) and FAIXA.search(linha):
            yield linha


def conferir() -> list[str]:
    erros = []
    for chave, (pre, nome) in REDES.items():
        ficha = (G / "municipios-al" / f"{pre}-ficha.md").read_text(encoding="utf-8")
        plano = (G / chave / f"{pre}-plano-de-ganho.md").read_text(encoding="utf-8")
        oficiais = set()
        for f in list(frases_de_perda(ficha)) + list(frases_de_perda(plano)):
            oficiais |= faixas(f)
        arquivos = sorted((G / chave).glob("*.md"))
        for arq in arquivos:
            if arq.name.endswith("-plano-de-ganho.md"):
                continue
            for frase in frases_de_perda(arq.read_text(encoding="utf-8")):
                for fx in faixas(frase) - oficiais:
                    erros.append(f"{arq.relative_to(G)}: {nome}, VAAR perdido {fx[0]} a {fx[1]} mi não é a conta oficial "
                                 f"({sorted(oficiais)}): {frase[:160]}")
    return erros


if __name__ == "__main__":
    e = conferir()
    print("\n".join(e) if e else "ok: uma conta só para o VAAR perdido nas três redes")
    sys.exit(1 if e else 0)
