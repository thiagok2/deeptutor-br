#!/usr/bin/env python3
"""Gera AL-estatuto-magisterio.md e AL-lei-placa-ideb.md (spec 20261226-2234, D4) a partir do SAPL da Assembleia de
Alagoas. O .doc é convertido com textutil (macOS); o PDF, com PDFKit (swift, scratchpad/pdf2txt.swift).

Uso: python3 normas_alagoas.py --txt-estatuto n174.txt --txt-placa placa.txt --saida conhecimento/normas/alagoas
"""
import argparse
import datetime as dt
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from baixar_normas import artigos, limpar  # noqa: E402

SAPL = "https://sapl.al.al.leg.br/media/sapl/public/normajuridica/"

ESTATUTO = {
    "50": "Direitos do professor da rede estadual (piso, remuneração pela titulação, formação, entre outros).",
    "67": "Licença para tratamento de saúde é concedida com base em perícia médica, sem perda da remuneração.",
    "68": "Licença por doença (própria ou de pessoa da família) deve ser pedida em até 8 dias da primeira falta, com atestado levado à escola.",
    "71": "Deveres: entre eles, ser assíduo e pontual e contribuir com a proposta pedagógica.",
    "73": "Proibições ao professor (ex.: ausentar-se do serviço sem autorização da chefia imediata).",
    "75": "A falta é contada por dia letivo, hora-aula ou hora-atividade.",
    "76": "Falta sem motivo legal ou doença comprovada desconta 1/100 da remuneração por hora não cumprida; reposição das aulas descaracteriza a falta (§ 2º).",
    "87": "Penalidades: advertência, suspensão, demissão, cassação de aposentadoria e destituição de função.",
    "89": "Advertência é por escrito.",
    "90": "Suspensão: reincidência ou proibições mais graves, até 90 dias.",
    "98": "Inassiduidade habitual: 30 faltas sem justificativa, intercaladas, em 12 meses (pode levar a demissão, conforme o estatuto).",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--txt-estatuto", required=True)
    ap.add_argument("--txt-placa", required=True)
    ap.add_argument("--saida", default="conhecimento/normas/alagoas")
    a = ap.parse_args()
    hoje = dt.date.today().isoformat()
    os.makedirs(a.saida, exist_ok=True)

    t = open(a.txt_estatuto, encoding="utf-8", errors="replace").read()
    t = re.sub(r"Art\.\s*(\d+)\s*o\b", r"Art. \1º", t.replace("°", "º"))
    arts = artigos(limpar(t))
    linhas = [
        "# Estatuto do Magistério Público do Estado de Alagoas (Lei 6.196/2000): faltas, licenças, deveres e penalidades",
        "",
        f"Fonte: {SAPL}2000/174/174_texto_integral.doc (Assembleia Legislativa de Alagoas, SAPL) · consultado em {hoje} · "
        "situação: em vigor (citado no edital da SEDUC de 2026); texto como publicado no SAPL, alterações posteriores não conferidas.",
        "",
        "Vale para o professor da rede estadual de Alagoas. Questões não tratadas aqui seguem o Regime Jurídico Único dos "
        "servidores do Estado (Lei 5.247/1991), que o próprio estatuto cita. O plano de cargos e carreira é a Lei 6.197/2000; "
        "edital da SEDUC de 2026 cita também a Lei 9.125/2023 (plano novo), não conferida.",
        "",
        "Nota: na cópia do SAPL os incisos aparecem sem a numeração (I, II, III...), separados por ponto e vírgula.",
        "",
    ]
    for num, dica in ESTATUTO.items():
        if num not in arts:
            print("faltando", num)
            continue
        linhas += [f"## Estatuto do Magistério AL (Lei 6.196/2000), art. {num}", ""] + [p + "\n" for p in arts[num]]
        linhas += [f"Na escola: {dica}", ""]
    open(os.path.join(a.saida, "AL-estatuto-magisterio.md"), "w").write("\n".join(linhas).rstrip() + "\n")

    p = open(a.txt_placa, encoding="utf-8").read()
    corpo = p[p.find("Art. 1º"):p.find("PALÁCIO")].strip()
    corpo = re.sub(r"\n(?!Art\.)", " ", corpo)
    placa = [
        "# Lei estadual 7.790/2016: a escola afixa a nota do Ideb e avisa os pais",
        "",
        f"Fonte: {SAPL}2016/1177/1177_texto_integral.pdf (Assembleia Legislativa de Alagoas, SAPL) · consultado em {hoje} · "
        "situação: em vigor (sem revogação encontrada)",
        "",
        "Vale para as escolas das redes estadual e municipais de Alagoas e para as particulares.",
        "",
        "## Lei 7.790/2016, texto",
        "",
        corpo.replace("\nArt.", "\n\nArt."),
        "",
        "Na escola: a nota do Ideb da escola fica em lugar visível ao público, e a família recebe a nota atualizada por circular.",
    ]
    open(os.path.join(a.saida, "AL-lei-placa-ideb.md"), "w").write("\n".join(placa) + "\n")
    print("ok")


if __name__ == "__main__":
    main()
