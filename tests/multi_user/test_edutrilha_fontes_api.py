"""Página de qualquer arquivo da base (specs/20261226-2359-fonte-em-todas-as-respostas, D3)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from deeptutor.edutrilha.fontes import api as fontes_api
from deeptutor.edutrilha.fontes.pagina import ErroDaPagina, montar
from tests.multi_user.test_edutrilha_home_do_docente import _professor
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401

BASE = "/api/edutrilha/fontes"

MD = """# Murici: escolas

Uso: conversar com a gestão sobre cada unidade.

## Como ler
- Dados do Censo 2025.

## Escola A
Contexto: Murici, rede municipal, escola por escola.
Ideb 2025: 5,1.
"""


def test_montar_separa_e_tira_o_que_e_do_modelo():
    p = montar(MD, "x.md", "2026-12-20")
    assert p["titulo"] == "Murici: escolas"
    assert p["apresentacao"] == "conversar com a gestão sobre cada unidade."
    assert p["origem"] == "- Dados do Censo 2025."
    assert "Contexto:" not in p["corpo"] and "Ideb 2025: 5,1." in p["corpo"]
    assert p["situacao"] == "sem revisão"


def test_montar_recusa_cpf():
    with pytest.raises(ErroDaPagina):
        montar("# X\n\nCPF 123.456.789-09", "x.md")


@pytest.fixture
def bases(tmp_path, monkeypatch):
    a = tmp_path / "a" / "raw"
    b = tmp_path / "b" / "raw"
    c = tmp_path / "c" / "raw"
    for p in (a, b, c):
        p.mkdir(parents=True)
    (a / "BR-ldb.md").write_text("# LDB\n\nTexto.", encoding="utf-8")
    (b / "BR-ldb.md").write_text("# LDB\n\nTexto.", encoding="utf-8")  # base copiada: mesmo conteúdo
    (a / "01-x.md").write_text("# Matemática", encoding="utf-8")
    (c / "01-x.md").write_text("# Português", encoding="utf-8")  # mesmo nome, outro conteúdo
    (tmp_path / "segredo.md").write_text("# fora", encoding="utf-8")
    monkeypatch.setattr(fontes_api, "_pastas_das_bases", lambda: [a, b, c])
    fontes_api._cache.clear()
    return tmp_path


def test_rota_mostra_o_arquivo_da_base(tutor, catalogo, bases):  # noqa: F811
    r = _professor(tutor).get(f"{BASE}/BR-ldb.md")
    assert r.status_code == 200 and r.json()["titulo"] == "LDB"


def test_rota_nao_sai_das_bases(tutor, catalogo, bases):  # noqa: F811
    cliente = _professor(tutor)
    assert cliente.get(f"{BASE}/segredo.md").status_code == 404
    assert cliente.get(f"{BASE}/..%2Fsegredo.md").status_code == 404
    assert cliente.get(f"{BASE}/nao-existe.md").status_code == 404
    assert cliente.get(f"{BASE}/BR-ldb.txt").status_code == 404


def test_rota_recusa_nome_repetido_com_outro_conteudo(tutor, catalogo, bases):  # noqa: F811
    assert _professor(tutor).get(f"{BASE}/01-x.md").status_code == 409


def test_rota_das_fontes_no_manifesto():
    manifesto = json.loads(Path("deeptutor/modules/manifests/server.json").read_text(encoding="utf-8"))
    rotas = {r["reference"]: r.get("options", {}).get("prefix") for r in manifesto["routes"]}
    assert rotas["deeptutor.edutrilha.fontes.api:router"] == BASE


FATIADO = """[m.md › Maceió: Saeb]
Contexto: Maceió/AL (IBGE 2704302). Quantos alunos estão em cada nível.


[m.md › Maceió: Saeb › Como ler]
- Contexto: Fonte: Inep, Saeb.
- Nível 0 é o mais baixo.

[m.md › Maceió: Saeb › Como ler]
- Escala de 0 a 9.

[m.md › Maceió: Saeb › Distribuição › 5º ano]
Contexto: Maceió, 5º ano.
| nível | % |
"""


def test_arquivo_fatiado_vira_md_comum():
    p = montar(FATIADO, "m.md")
    assert p["titulo"] == "Maceió: Saeb"
    assert p["origem"].count("Escala de 0 a 9") == 1 and "Nível 0" in p["origem"]
    assert "## Distribuição" in p["corpo"] and "### 5º ano" in p["corpo"]
    assert "[m.md" not in p["corpo"] and "Contexto: Maceió, 5º ano" not in p["corpo"]
    assert p["corpo"].count("Como ler") == 0
