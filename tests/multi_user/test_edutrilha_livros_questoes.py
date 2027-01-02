"""Testes do script dos livros de questões (spec 20261228-0851-acervo-dos-livros, tarefa 10).

Sem rede, sem banco e sem LLM: a leitura do banco é trocada por listas em memória.
"""

from __future__ import annotations

import ast
import importlib.util
import sys
from pathlib import Path

import pytest

from deeptutor.book.models import Book, BookStatus, BlockType
from deeptutor.book.storage import BookStorage
from deeptutor.edutrilha.banco_questoes.modelo import Questao
from deeptutor.services.path_service import PathService

RAIZ = Path(__file__).resolve().parents[2]
SCRIPT = RAIZ / "livros" / "scripts" / "questoes_para_livros.py"


@pytest.fixture(scope="module")
def m():
    spec = importlib.util.spec_from_file_location("questoes_para_livros", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses precisa achar o módulo
    spec.loader.exec_module(mod)
    yield mod
    sys.modules.pop(spec.name, None)


@pytest.fixture
def cfg(m):
    return m.carregar_selecao()


PORTAO_OK = {
    "resolver": {"ambiguo": False, "resposta": "A", "outras_corretas": []},
    "fidelidade": {"mesmo_descritor": True, "distratores_ok": True},
}


PALAVRAS = (
    "triângulo", "fração", "gráfico", "porcentagem", "volume", "mapa", "equação", "tabela", "ângulo", "perímetro",
    "decimal", "radical", "sequência", "sistema", "círculo", "área", "escala", "moeda", "litro", "quadrado",
)


def _enunciado(id_: str) -> str:
    """Frase própria de cada id, longe das outras (para não cair como repetida)."""
    n = sum(ord(c) * (i + 7) for i, c in enumerate(id_))
    palavras = [PALAVRAS[(n * (k + 3) + k * k) % len(PALAVRAS)] for k in range(8)]
    return f"{id_}: " + " ".join(palavras) + f" {n % 997}?"


def q(id_, *, origem="EDUTRILHA", nivel=3, enunciado=None, figura=None, portao=None, semente=None, base=None,
      descritor="D1", gabarito="A"):
    return Questao(
        id=id_, origem=origem, componente="MT", ano_avaliado="9º ano", descritor_codigo=descritor,
        enunciado=enunciado or _enunciado(id_),
        alternativas=[f"{_enunciado(id_ + k)[:12]}" for k in "abcd"], gabarito=gabarito, nivel=nivel,
        figura_svg=figura, portao=portao, semente_id=semente, texto_base=base, nota_pedagogica=f"Resolução {id_}",
    )


def itens(m, *questoes, usos=0):
    lista = [m.Item(q=x, usos=usos) for x in questoes]
    for it in lista:
        if it.q.figura_svg:
            it.figura, it.figura_origem = it.q.figura_svg, "banco"
    return lista


# ── Seleção ─────────────────────────────────────────────────────────────────


def test_respeita_o_maximo_por_descritor(m, cfg):
    e = m.escolher("D1", itens(m, *(q(f"Q{i:02d}") for i in range(20))), cfg)
    assert len(e.escolhidas) == cfg["maximo_por_descritor"]


def test_niveis_em_rodizio_e_pagina_em_ordem_crescente(m, cfg):
    cfg = {**cfg, "maximo_por_descritor": 3}
    lista = itens(m, q("A1", nivel=5), q("A2", nivel=5), q("A3", nivel=5), q("B1", nivel=2), q("C1", nivel=8))
    e = m.escolher("D1", lista, cfg)
    assert [it.nivel for it in e.escolhidas] == [2, 5, 8]


def test_repetida_fica_so_a_de_maior_prioridade(m, cfg):
    texto = "Qual é o banco de Davi, que fica mais perto da cantina e mais longe do portão?"
    semente = q("S1", enunciado=texto)
    copia = q("V1", origem="TUTOR_VARIANTE", enunciado=texto, portao=PORTAO_OK)
    copia.alternativas = list(semente.alternativas)
    e = m.escolher("D1", itens(m, copia, semente), cfg)
    assert [it.q.id for it in e.escolhidas] == ["S1"]
    assert e.descartes["repetida"] == ["V1"]


def test_mesmo_texto_base_com_perguntas_diferentes_nao_e_repetida(m, cfg):
    base = "Texto longo compartilhado por várias questões de leitura. " * 30
    a = q("L1", base=base, enunciado="Qual é o tema do texto lido acima, segundo o narrador?")
    b = q("L2", base=base, enunciado="O que significa a palavra destacada no segundo parágrafo?")
    e = m.escolher("D1", itens(m, a, b), cfg)
    assert {it.q.id for it in e.escolhidas} == {"L1", "L2"}


def test_questao_do_tutor_sem_portao_aprovado_fica_fora(m, cfg):
    ruim = dict(PORTAO_OK, resolver={"ambiguo": True, "resposta": "A", "outras_corretas": []})
    lista = itens(m, q("T1", origem="TUTOR_NOVO", portao=ruim), q("T2", origem="TUTOR_NOVO", portao=PORTAO_OK),
                  q("T3", origem="TUTOR_NOVO", portao={**PORTAO_OK, "resolver": {**PORTAO_OK["resolver"], "resposta": "B"}}))
    e = m.escolher("D1", lista, cfg)
    assert [it.q.id for it in e.escolhidas] == ["T2"]
    assert sorted(e.descartes["portão não aprovado"]) == ["T1", "T3"]


def test_variante_igual_a_semente_no_mesmo_nivel_fica_fora(m, cfg):
    semente = q("S1", nivel=4)
    parecida = q("V1", origem="TUTOR_VARIANTE", nivel=4, semente="S1", portao={**PORTAO_OK, "sim_semente": 0.8})
    diferente = q("V2", origem="TUTOR_VARIANTE", nivel=4, semente="S1", portao={**PORTAO_OK, "sim_semente": 0.2})
    e = m.escolher("D1", itens(m, semente, parecida, diferente), cfg)
    assert {it.q.id for it in e.escolhidas} == {"S1", "V2"}
    assert e.descartes["variante igual à semente"] == ["V1"]


def test_metade_com_figura_quando_o_descritor_tem_figura(m, cfg):
    cfg = {**cfg, "maximo_por_descritor": 4}
    lista = itens(m, *(q(f"T{i}", nivel=3) for i in range(6)), q("F1", nivel=3, figura="<svg viewBox='0 0 1 1'/>"),
                  q("F2", nivel=3, figura="<svg viewBox='0 0 1 1'/>"))
    e = m.escolher("D1", lista, cfg)
    assert sum(1 for it in e.escolhidas if it.figura) == 2


def test_resultado_e_sempre_o_mesmo(m, cfg):
    lista = [q(f"Q{i:02d}", nivel=i % 3 + 2) for i in range(15)]
    a = [it.q.id for it in m.escolher("D1", itens(m, *lista), cfg).escolhidas]
    b = [it.q.id for it in m.escolher("D1", itens(m, *reversed(lista)), cfg).escolhidas]
    assert a == b


# ── Figuras ─────────────────────────────────────────────────────────────────


def test_figura_da_pasta_ganha_da_do_banco_e_png_vira_svg(m, cfg, tmp_path, monkeypatch):
    monkeypatch.setattr(m, "RAIZ", tmp_path)
    pasta = tmp_path / cfg["figuras"]["pasta"] / "mt-9ano"
    pasta.mkdir(parents=True)
    (pasta / "P1.svg").write_text("<svg viewBox='0 0 2 2'>pasta</svg>", encoding="utf-8")
    (pasta / "P2.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 8 + (10).to_bytes(4, "big") + (5).to_bytes(4, "big"))
    lista = [m.Item(q=q("P1", figura="<svg viewBox='0 0 1 1'>banco</svg>")), m.Item(q=q("P2")),
             m.Item(q=q("P3", figura="<svg viewBox='0 0 1 1'>banco</svg>")), m.Item(q=q("P4"))]
    m.aplicar_figuras(lista, "MT", "9º ano", cfg)
    assert "pasta" in lista[0].figura and lista[0].figura_origem == "pasta"
    assert lista[1].figura.startswith("<svg") and "data:image/png;base64," in lista[1].figura
    assert 'viewBox="0 0 10 5"' in lista[1].figura
    assert "banco" in lista[2].figura and lista[2].figura_origem == "banco"
    assert lista[3].figura is None


def test_script_nao_importa_cliente_de_llm():
    arvore = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    modulos = set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            modulos |= {a.name for a in no.names}
        elif isinstance(no, ast.ImportFrom) and no.module:
            modulos.add(no.module)
    proibidos = ("openai", "anthropic", "litellm", "deeptutor.services.llm", "deeptutor.agents", "deeptutor.book.blocks")
    assert not [mod for mod in modulos if mod.startswith(proibidos)], modulos


# ── Montagem ────────────────────────────────────────────────────────────────


def test_montar_refaz_so_o_proprio_livro(m, cfg, tmp_path, monkeypatch):
    storage = BookStorage(path_service=PathService(tmp_path / "data"))
    monkeypatch.setattr(m, "_storage", lambda: storage)
    outro = Book(title="Livro de outra pessoa", status=BookStatus.READY, language="pt")
    storage.ensure_book_root(outro.id)
    storage.save_book(outro)

    fig = "<svg viewBox='0 0 1 1'><circle r='1'/></svg>"
    escolha = m.Escolha(descritor="D1", escolhidas=itens(m, q("S1", figura=fig), q("S2")))
    monkeypatch.setattr(m, "selecionar", lambda c, a, cfg=None: ({"D1": escolha}, []))
    monkeypatch.setattr(m, "textos_dos_descritores", lambda c, a: {"D1": "Localizar objeto", "D3": "Triângulos"})
    monkeypatch.setattr(m, "grupos_dos_descritores", lambda c, a: {"D1": "Espaço e forma", "D3": "Espaço e forma"})

    primeiro = m.montar_livro("MT", "9º ano", autor="Ana")
    livro = storage.load_book(primeiro)
    livro.metadata["edutrilha_capa"] = {"versao": 1}
    storage.save_book(livro)
    n_paginas = len(storage.list_pages(primeiro))
    segundo = m.montar_livro("MT", "9º ano")

    ids = set(storage.list_book_ids())
    # Specs/20270102-1141, D2: montar de novo mantém o id (e com ele a publicação), a capa e a ficha, sem sobrar página.
    assert ids == {outro.id, primeiro} and segundo == primeiro
    assert storage.load_book(segundo).metadata["edutrilha_capa"] == {"versao": 1}
    assert storage.load_book(segundo).metadata["edutrilha_ficha"]["autor"] == "Ana"
    assert len(storage.list_pages(segundo)) == n_paginas
    paginas = storage.list_pages(segundo)
    tipos = [b.type for p in paginas for b in p.blocks]
    assert tipos.count(BlockType.QUIZ) == 2
    figura = next(b for p in paginas for b in p.blocks if b.type == BlockType.FIGURE)
    assert figura.payload["code"]["content"] == fig  # a figura é a original, sem mudança
    quiz = next(b for p in paginas for b in p.blocks if b.type == BlockType.QUIZ)
    assert quiz.payload["questions"][0]["correct_answer"] == "A"
    titulos = [c.title for c in storage.load_spine(segundo).chapters]
    assert titulos[0] == "Como usar este livro" and titulos[-1] == "Descritores sem questões no banco"


def test_ficha_do_livro_montado(m):
    """specs/20261228-1540-vitrine-dos-livros, tarefa 3: tipo, componente e ano sempre; autor e revisor só se informados."""
    assert m.ficha_do_livro("MT", "9º ano") == {"tipo": "questoes", "componente": "MT", "ano": "9º"}
    assert m.ficha_do_livro("LP", "5º ano", autor="  Ana  Lima ", revisor="Igor Souza, Bia") == {
        "tipo": "questoes",
        "componente": "LP",
        "ano": "5º",
        "autor": "Ana Lima",
        "revisor": "Igor Souza, Bia",
    }
    from deeptutor.edutrilha.livros.ficha import Ficha

    Ficha(**m.ficha_do_livro("MT", "9º ano", autor="Ana"))  # passa na mesma validação da rota
