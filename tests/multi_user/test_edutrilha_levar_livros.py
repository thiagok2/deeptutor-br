"""Script que leva livros à produção (specs/20261228-0008-livros-publicados, D1, tarefa 10). Nunca chama ssh de verdade."""

from __future__ import annotations

import importlib.util
import io
import json
import sys
import tarfile
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
SCRIPT = RAIZ / "livros" / "scripts" / "levar_livros_prod.py"


@pytest.fixture(scope="module")
def mod():
    spec = importlib.util.spec_from_file_location("levar_livros_prod", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    sys.modules["levar_livros_prod"] = m
    spec.loader.exec_module(m)
    return m


@pytest.fixture(autouse=True)
def nunca_a_producao(mod, monkeypatch):
    """Trava de segurança: mesmo que um simulador falhe, o ssh iria para um servidor que não existe."""
    monkeypatch.setattr(mod, "SERVIDOR", "servidor-de-teste-inexistente.invalid")
    monkeypatch.setattr(mod, "CONTEINER", "conteiner-de-teste")

    def recusa(*_a, **_k):
        raise AssertionError("teste tentou rodar comando de verdade")

    monkeypatch.setattr(mod.subprocess, "run", recusa)


MAC = "/Users/alguem/desenv/deeptutor-br/data/knowledge_bases/matematica-9ano/raw/MAT9-02.md"


def _acervo(tmp_path: Path, *, extra_em_pagina: str = "") -> Path:
    livro = tmp_path / "acervo" / "book_bk_abc123"
    (livro / "pages").mkdir(parents=True, exist_ok=True)
    (livro / "manifest.json").write_text(json.dumps({"id": "bk_abc123", "status": "ready"}))
    (livro / "progress.json").write_text("{}")
    (livro / "capa.webp").write_bytes(b"RIFF....WEBP")
    pagina = {"blocks": [{"metadata": {"sources": [{"kind": "kb", "ref": MAC}]}}], "extra": extra_em_pagina}
    (livro / "pages" / "pg_1.json").write_text(json.dumps(pagina))
    (livro / "exploration.json").write_text(json.dumps({"refs": [MAC, MAC]}))
    return tmp_path / "acervo"


def test_pacote_sem_progresso_e_com_caminhos_da_producao(mod, tmp_path):
    p = mod.empacotar("bk_abc123", tmp_path / "saida", acervo=_acervo(tmp_path))
    assert p.deixados == ["progress.json"] and p.trocas == 3
    assert not (p.pasta / "progress.json").exists() and (p.pasta / "capa.webp").exists()
    pagina = (p.pasta / "pages" / "pg_1.json").read_text()
    assert "/Users/" not in pagina and "/app/data/knowledge_bases/matematica-9ano/raw/MAT9-02.md" in pagina


def test_para_se_sobrar_caminho_do_mac(mod, tmp_path):
    acervo = _acervo(tmp_path, extra_em_pagina="/Users/alguem/Desktop/outra.png")
    with pytest.raises(mod.Parada, match="Sobrou caminho do Mac"):
        mod.empacotar("bk_abc123", tmp_path / "saida", acervo=acervo)


def test_recusa_id_invalido_e_livro_ausente(mod, tmp_path):
    with pytest.raises(mod.Parada, match="inválido"):
        mod.empacotar("../etc", tmp_path, acervo=_acervo(tmp_path))
    with pytest.raises(mod.Parada, match="não encontrado"):
        mod.empacotar("bk_zzzzzz", tmp_path / "s", acervo=_acervo(tmp_path))


def test_plano_nao_envia_nada(mod, tmp_path, monkeypatch, capsys):
    chamadas: list[str] = []

    class Resposta:
        returncode = 0
        stdout = b"book_bk_outro1\n"
        stderr = b""

    def falso(cmd, **kw):
        chamadas.append(cmd[-1])
        return Resposta()

    monkeypatch.setattr(mod, "ACERVO_LOCAL", _acervo(tmp_path))
    monkeypatch.setattr(mod.subprocess, "run", falso)
    assert mod.main(["bk_abc123"]) == 0
    saida = capsys.readouterr().out
    assert "Plano apenas: nada foi enviado" in saida and "→ copiar" in saida
    assert len(chamadas) == 1 and "ls -1" in chamadas[0]  # só a leitura do que existe lá
    assert not any("tar xzf" in c or "backups" in c for c in chamadas)


def test_executar_guarda_copia_antes_e_envia_o_tar(mod, tmp_path, monkeypatch):
    chamadas: list[tuple[str, bytes | None]] = []
    lista = iter([b"", b"book_bk_abc123\n"])

    class Resposta:
        def __init__(self, out=b""):
            self.returncode, self.stdout, self.stderr = 0, out, b""

    def falso(cmd, input=None, **kw):
        chamadas.append((cmd[-1], input))
        return Resposta(next(lista) if "ls -1" in cmd[-1] else b"")

    monkeypatch.setattr(mod, "ACERVO_LOCAL", _acervo(tmp_path))
    monkeypatch.setattr(mod.subprocess, "run", falso)
    assert mod.main(["bk_abc123", "--executar"]) == 0
    comandos = [c for c, _ in chamadas]
    i_copia = next(i for i, c in enumerate(comandos) if "backups/livros-" in c)
    i_envio = next(i for i, c in enumerate(comandos) if "tar xzf" in c)
    assert i_copia < i_envio
    with tarfile.open(fileobj=io.BytesIO(chamadas[i_envio][1]), mode="r:gz") as tar:
        nomes = tar.getnames()
    assert "book_bk_abc123/manifest.json" in nomes and "book_bk_abc123/progress.json" not in nomes


def test_nao_sobrescreve_sem_substituir(mod, tmp_path, monkeypatch, capsys):
    class Resposta:
        returncode, stdout, stderr = 0, b"book_bk_abc123\n", b""

    chamadas: list[str] = []
    monkeypatch.setattr(mod, "ACERVO_LOCAL", _acervo(tmp_path))
    monkeypatch.setattr(mod.subprocess, "run", lambda cmd, **kw: (chamadas.append(cmd[-1]), Resposta())[1])
    assert mod.main(["bk_abc123", "--executar"]) == 0
    assert "Nada a enviar." in capsys.readouterr().out
    assert not any("tar xzf" in c for c in chamadas)
