"""Título pelo objetivo, refeito no decorrer da conversa (spec 20270101-2353). Nenhum teste chama o modelo."""

from __future__ import annotations

import asyncio
import inspect
from types import SimpleNamespace

import pytest

from deeptutor.edutrilha import titulos


class LojaFalsa:
    def __init__(self, titulo: str, perguntas: int):
        self.titulo = titulo
        self.mensagens = []
        for i in range(perguntas):
            self.mensagens += [{"role": "user", "content": f"pergunta {i + 1}"}, {"role": "assistant", "content": "ok"}]

    async def get_session(self, sessao):
        return {"title": self.titulo}

    async def get_messages(self, sessao):
        return self.mensagens

    async def update_session_title(self, sessao, titulo):
        self.titulo = titulo
        return True


class RuntimeFalso:
    def __init__(self, loja):
        self.store = loja
        self.eventos = []

    async def _publish_live_event(self, execution, evento):
        self.eventos.append(evento)


@pytest.fixture(autouse=True)
def registro(tmp_path, monkeypatch):
    monkeypatch.setattr(titulos, "_caminho", lambda: tmp_path / "titulos.json")
    chamadas = []

    async def falso(mensagens):
        chamadas.append(len(mensagens))
        return "Metas de alfabetização do PME 2015"

    monkeypatch.setattr(titulos, "titulo_pelo_objetivo", falso)
    return chamadas


def _turno(loja, sessao="s1"):
    rt = RuntimeFalso(loja)
    asyncio.run(titulos.depois_do_turno(rt, None, sessao))
    return rt


def test_quando_renomear():
    assert [n for n in range(1, 31) if titulos.quando_renomear(n)] == [3, 6, 10, 15, 20, 25, 30]


def test_primeiro_turno_guarda_o_titulo_do_upstream_e_o_terceiro_renomeia(registro):
    loja = LojaFalsa("Pergunta sobre o PME", 1)
    _turno(loja)
    assert titulos.ler_registro() == {"s1": "Pergunta sobre o PME"}
    loja.mensagens += [{"role": "user", "content": "p2"}, {"role": "assistant", "content": "ok"}] * 2
    rt = _turno(loja)
    assert loja.titulo == "Metas de alfabetização do PME 2015"
    assert titulos.ler_registro()["s1"] == loja.titulo
    assert rt.eventos and rt.eventos[0].metadata["title"] == loja.titulo
    assert registro == [6]


def test_titulo_dado_a_mao_nunca_e_trocado(registro):
    loja = LojaFalsa("Pergunta sobre o PME", 1)
    _turno(loja)
    loja.titulo = "Minha conversa do PME"  # a pessoa renomeou
    loja.mensagens += [{"role": "user", "content": "p"}, {"role": "assistant", "content": "ok"}] * 2
    _turno(loja)
    assert loja.titulo == "Minha conversa do PME" and registro == []


def test_conversa_anterior_sem_registro_nao_e_mexida_no_turno(registro):
    loja = LojaFalsa("Título antigo", 3)
    _turno(loja)
    assert loja.titulo == "Título antigo" and registro == []


def test_fora_da_regra_nao_chama_o_modelo(registro):
    loja = LojaFalsa("Pergunta sobre o PME", 1)
    _turno(loja)
    loja.mensagens += [{"role": "user", "content": "p2"}, {"role": "assistant", "content": "ok"}]
    _turno(loja)
    assert registro == []


def test_falha_aberta(monkeypatch):
    async def quebra(*a, **k):
        raise RuntimeError("banco fora")

    monkeypatch.setattr(titulos, "decidir", quebra)
    _turno(LojaFalsa("x", 3))  # não levanta


def test_pedido_tira_o_trecho_citado_e_corta():
    mensagens = [
        {"role": "user", "content": "> trecho do documento\n\nExplique esta meta"},
        {"role": "assistant", "content": "A meta diz " + "x" * 2000},
    ]
    texto = titulos.pedido(mensagens)
    assert "trecho do documento" not in texto and "Explique esta meta" in texto
    assert len(texto) < 1200
    assert titulos.perguntas_da_conversa(mensagens) == 1


def test_plano_do_comando_nao_chama_o_modelo_e_pula_exemplos(monkeypatch, registro):
    class Loja(LojaFalsa):
        async def list_sessions(self, limit=50, offset=0, **k):
            return [
                {"session_id": "a", "title": "New conversation", "message_count": 4},
                {"session_id": "ex", "title": "Exemplo", "message_count": 2},
                {"session_id": "vazia", "title": "New conversation", "message_count": 1},
            ]

    loja = Loja("New conversation", 2)
    monkeypatch.setattr("deeptutor.services.session.get_session_store", lambda: loja)
    monkeypatch.setattr(titulos, "_sessoes_de_exemplo", lambda: {"ex"})
    plano = asyncio.run(titulos.renomear_conta("u_teste", aplicar=False))
    assert plano == [("a", "New conversation", "")] and registro == []
    feito = asyncio.run(titulos.renomear_conta("u_teste", aplicar=True))
    assert feito == [("a", "New conversation", "Metas de alfabetização do PME 2015")]
    assert titulos.ler_registro()["a"] == "Metas de alfabetização do PME 2015"


def test_guarda_de_sync_no_executor():
    from deeptutor.services.session.turns import executor

    fonte = inspect.getsource(executor)
    assert "from deeptutor.edutrilha.titulos import depois_do_turno" in fonte
    assert fonte.index("_maybe_generate_session_title(") < fonte.index("_titulo_pelo_objetivo(self, execution, session_id)")
    assert titulos.MARCADOR == "New conversation"
    assert SimpleNamespace  # noqa: B018


# --- Sugestão da próxima pergunta sempre em português (spec 20270101-2353) ---


def test_linha_de_idioma():
    from deeptutor.edutrilha.idioma import LINHA_PT, linha_de_idioma

    assert linha_de_idioma("pt") == LINHA_PT == linha_de_idioma(None) == linha_de_idioma("en")
    assert linha_de_idioma("zh") == ""


def test_guarda_de_sync_nas_sugestoes():
    from deeptutor.services import chat_hints, reading_hints

    for modulo in (chat_hints, reading_hints):
        assert "+ _linha_de_idioma(language)" in inspect.getsource(modulo._call_llm)


def test_todas_passa_pela_pasta_do_admin_uma_vez(monkeypatch):
    import deeptutor.multi_user.identity as identity

    usuarios = {
        "a": {"id": "u_a", "role": "admin"},
        "p": {"id": "u_p", "role": "user"},
        "b": {"id": "u_b", "role": "admin"},
        "s": {"role": "user"},
    }
    monkeypatch.setattr(identity, "load_users", lambda: usuarios)
    assert titulos._contas(True, "") == [("u_a", True), ("u_p", False)]
    assert titulos._contas(False, "u_x") == [("u_x", False)]


def test_titulo_sem_nome_de_pessoa():
    assert "nunca traz nome de pessoa" in titulos._SISTEMA
    assert "name" in titulos.linha_sem_nome()


def test_guarda_de_sync_titulo_sem_nome():
    from deeptutor.services.session.turns import title_service

    fonte = inspect.getsource(title_service.SessionTitleService._maybe_generate_session_title)
    assert "fork (EduTrilha)" in fonte
    assert "sys_prompt += _linha_sem_nome()" in fonte
    assert fonte.index("_linha_sem_nome()") < fonte.index("async def _collect_title")
