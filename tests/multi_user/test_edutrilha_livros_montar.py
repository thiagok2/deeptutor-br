"""Spec 20270102-1141: montador dos livros em .md (D2, D5). Sem banco, rede ou IA."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

import pytest

RAIZ = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("montar_livro", RAIZ / "livros" / "scripts" / "montar_livro.py")
ml = importlib.util.module_from_spec(_spec)
sys.modules["montar_livro"] = ml
_spec.loader.exec_module(ml)

DESCRITOR = """## D1: Localizar

**Erro mais comum.** Copiar outro dado.

**Atividade.** Leia.

- **Insuficiente:** a
- **Básico:** b
- **Proficiente:** c
- **Avançado:** d

*Adaptação:* ler em voz alta.
"""
CAPITULO = f"""# Leitura

Versão preliminar. Abertura.

{DESCRITOR}
> **Atenção:** não corra.
> Segunda linha.

Depois do destaque.

> Citação comum.

```mermaid
flowchart TD
  a --> b
```

{{{{comum: parte}}}}
"""


@pytest.fixture
def pasta(tmp_path: Path) -> Path:
    (tmp_path / "comuns").mkdir()
    (tmp_path / "comuns" / "parte.md").write_text("## Parte comum\n\nTexto comum.\n", encoding="utf-8")
    livro = tmp_path / "livro"
    livro.mkdir()
    (livro / "01-leitura.md").write_text(CAPITULO, encoding="utf-8")
    (livro / "livro.yaml").write_text(
        "id: bk_teste000001\nmarca: teste/lp\ntitulo: Livro\ndescricao: Descrição\ntipo: serie\ncomponente: LP\n"
        "ano: 5º\npalavras: 45\ndescritores: [D1]\ncapitulos: [01-leitura]\n",
        encoding="utf-8",
    )
    return livro


def _ler(pasta: Path):
    return ml.ler_livro(pasta, pasta.parent / "comuns")


def _mudar(pasta: Path, de: str, para: str) -> None:
    arq = pasta / "01-leitura.md"
    texto = arq.read_text(encoding="utf-8")
    assert de in texto
    arq.write_text(texto.replace(de, para), encoding="utf-8")


def _acervo(tmp_path: Path):
    from deeptutor.book.storage import BookStorage
    from deeptutor.services.path_service import PathService

    return BookStorage(path_service=PathService(workspace_root=tmp_path / "dados"))


def test_le_secoes_destaques_figuras_e_partes_comuns(pasta):
    blocos = _ler(pasta).capitulos[0].blocos
    assert [t for t, _ in blocos] == ["texto", "secao", "destaque", "texto", "figura", "secao"]
    assert blocos[1][1]["subsections"][0]["body"].startswith("### D1: Localizar")
    assert blocos[2][1] == {"variant": "common_pitfall", "label": "Atenção", "body": "Não corra.\nSegunda linha."}
    assert "> Citação comum." in blocos[3][1]["content"]
    assert blocos[4][1]["code"]["content"] == "flowchart TD\n  a --> b"
    assert "Texto comum." in blocos[5][1]["subsections"][0]["body"]


def test_livro_certo_passa(pasta):
    assert ml.conferir(_ler(pasta), set()) == []


@pytest.mark.parametrize(
    ("de", "para", "problema"),
    [
        ("Abertura.", "Como no 9º ano.", "sobra do 9º ano"),
        ("*Adaptação:*", "Adaptar:", "D1: falta Adaptação"),
        ("## D1:", "## Outro:", "D1: 0 seções"),
        ("Abertura.", "Veja o D21.", "descritor de outra matriz: D21"),
        ("Abertura.", "EF99LP99", "habilidade fora da base: EF99LP99"),
        ("Versão preliminar. ", "", "versão preliminar"),
        ("Abertura.", "Veja base-x.md", "nome de arquivo"),
        ("Abertura.", "palavra " * 60, "tamanho"),
    ],
)
def test_conferencia_acha_o_problema(pasta, de, para, problema):
    _mudar(pasta, de, para)
    assert any(problema in p for p in ml.conferir(_ler(pasta), set()))


def test_montar_de_novo_troca_o_texto_e_mantem_capa_e_ficha(pasta, tmp_path):
    acervo = _acervo(tmp_path)
    book_id = ml.gravar(_ler(pasta), acervo)
    book = acervo.load_book(book_id)
    book.metadata = {**book.metadata, "edutrilha_capa": {"versao": 1}, "edutrilha_ficha": {"tipo": "serie", "autor": "A"}}
    acervo.save_book(book)
    (acervo.book_root(book_id) / "capa.webp").write_bytes(b"capa")
    antes = [p.id for p in acervo.list_pages(book_id)]

    _mudar(pasta, "Abertura.", "Texto novo.")
    assert ml.gravar(_ler(pasta), acervo) == book_id
    assert acervo.list_book_ids() == [book_id]
    depois = acervo.load_book(book_id)
    assert depois.metadata["edutrilha_capa"] == {"versao": 1}
    assert depois.metadata["edutrilha_ficha"]["autor"] == "A"
    assert (acervo.book_root(book_id) / "capa.webp").read_bytes() == b"capa"
    paginas = acervo.list_pages(book_id)
    assert [p.id for p in paginas] == antes
    assert "Texto novo." in paginas[0].blocks[0].payload["content"]


def test_livro_de_outra_origem_e_recusado(pasta, tmp_path):
    from deeptutor.book.models import Book

    acervo = _acervo(tmp_path)
    acervo.ensure_book_root("bk_teste000001")
    acervo.save_book(Book(id="bk_teste000001", title="Do 9º", metadata={"edutrilha_livro_montado": "questoes-lp-9ano"}))
    with pytest.raises(ValueError, match="não foi montado por este script"):
        ml.gravar(_ler(pasta), acervo)
    assert acervo.load_book("bk_teste000001").title == "Do 9º"


def test_citacao_mantem_as_linhas_e_destaque_comeca_com_maiuscula():
    cap = ml.ler_capitulo("c", "# T\n\n> — Oi?\n> — Oi!\n>\n> Fim.\n\n> **Dica:** use a lousa.\n")
    assert cap.blocos[0][1]["content"] == "> — Oi?  \n> — Oi!\n>\n> Fim."
    assert cap.blocos[1][1]["body"] == "Use a lousa."
    assert ml.ler_capitulo("c", "# T\n\nSão 7 290 e 12 mil.\n").blocos[0][1]["content"] == "São 7\u00a0290 e 12 mil."


def test_nao_importa_cliente_de_ia():
    texto = Path(ml.__file__).read_text(encoding="utf-8")
    assert not any(x in texto for x in ("openai", "anthropic", "services.llm"))
