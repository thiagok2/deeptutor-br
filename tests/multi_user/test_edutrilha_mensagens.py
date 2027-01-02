"""Fale com a equipe (specs/20270102-1410-fale-com-a-equipe): permissões das rotas e o SQL de ``tutor.mensagens``."""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path

import pytest

from deeptutor.edutrilha import papel as papel_mod
from deeptutor.edutrilha.mensagens import repositorio
from deeptutor.edutrilha.papel import ALUNO, GESTOR_REDE, Papel
from tests.multi_user.test_edutrilha_cota_api import _admin  # noqa: F401
from tests.multi_user.test_edutrilha_home_do_docente import _professor
from tests.multi_user.test_edutrilha_login import tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401

BASE = "/api/edutrilha/mensagens"
NOVA = {"tipo": "ERRO", "texto": "  O quiz não abriu.  ", "tela": "/turma/1?aba=pratica#x", "versao": "1.1"}


@pytest.fixture
def gravadas(monkeypatch):
    """Guarda o que as rotas pedem ao repositório."""
    feito: list = []
    monkeypatch.setattr(repositorio, "enviar", lambda **m: feito.append(m) or len(feito))
    monkeypatch.setattr(repositorio, "minhas", lambda conta: feito.append(("minhas", conta)) or [])
    monkeypatch.setattr(repositorio, "nao_lidas", lambda conta: 2)
    monkeypatch.setattr(repositorio, "contar", lambda: {"novas": 5, "total": 9})
    monkeypatch.setattr(repositorio, "marcar_lidas", lambda conta, ate: feito.append(("lidas", conta)))
    monkeypatch.setattr(repositorio, "listar", lambda s, t, a: feito.append((s, t, a)) or [{"id": i} for i in range(31)])
    monkeypatch.setattr(repositorio, "responder", lambda i, texto, por: {"id": i, "resposta": texto} if i == 1 else None)
    monkeypatch.setattr(repositorio, "arquivar", lambda i, sim: {"id": i} if i == 1 else None)
    return feito


def test_professor_escreve_e_o_servidor_diz_quem_e(tutor, catalogo, gravadas):  # noqa: F811
    api = _professor(tutor)
    r = api.post(BASE, json={**NOVA, "nome": "Outra Pessoa", "conta": "x", "rede_nome": "Outra"})
    assert r.status_code == 201
    m = gravadas[0]
    assert m["nome"] == "Maria Silva" and m["conta"] != "x" and m["rede_nome"] != "Outra" and m["perfil"] == "DOCENTE"
    assert m["texto"] == "O quiz não abriu." and m["tela"] == "/turma/1"
    assert api.get(f"{BASE}/aviso").json() == {"numero": 2}
    corpo = api.get(f"{BASE}/minhas").json()
    assert corpo["pode_enviar"] and gravadas[-1] == ("minhas", m["conta"])
    assert api.post(f"{BASE}/minhas/lidas", json={"ate": corpo["lido_em"]}).status_code == 204
    assert gravadas[-1] == ("lidas", m["conta"])


def test_recusa_vazia_longa_tipo_estranho_e_limite(tutor, catalogo, gravadas, monkeypatch):  # noqa: F811
    api = _professor(tutor)
    for ruim in ({"texto": "  "}, {"texto": "a" * 2001}, {"tipo": "SPAM"}):
        assert api.post(BASE, json={**NOVA, **ruim}).status_code == 422
    assert gravadas == []
    monkeypatch.setattr(repositorio, "enviar", lambda **m: None)
    assert api.post(BASE, json=NOVA).status_code == 429


def test_professor_nao_entra_na_area_do_admin(tutor, catalogo, gravadas):  # noqa: F811
    api = _professor(tutor)
    assert api.get(BASE).status_code == 403
    assert api.put(f"{BASE}/1/resposta", json={"texto": "oi"}).status_code == 403
    assert api.put(f"{BASE}/1/arquivo", json={"arquivada": True}).status_code == 403
    assert gravadas == []


def test_aluno_nao_usa(tutor, catalogo, gravadas, monkeypatch):  # noqa: F811
    api = _professor(tutor)
    monkeypatch.setattr(papel_mod, "papel_da_tela", lambda: Papel(ALUNO, "a1", "ALUNO"))
    assert api.post(BASE, json=NOVA).status_code == 403
    assert api.get(f"{BASE}/minhas").status_code == 403
    assert api.get(f"{BASE}/aviso").json() == {"numero": 0}


def test_admin_lista_responde_e_arquiva(tutor, gravadas):  # noqa: F811
    api = _admin()
    corpo = api.get(BASE, params={"situacao": "NOVA", "tipo": "ERRO", "antes_de": 40}).json()
    assert gravadas == [("NOVA", "ERRO", 40)] and len(corpo["mensagens"]) == 30 and corpo["ha_mais"]
    assert api.get(BASE, params={"situacao": "x"}).status_code == 422
    assert api.put(f"{BASE}/1/resposta", json={"texto": " Corrigido. "}).json()["resposta"] == "Corrigido."
    assert api.put(f"{BASE}/1/resposta", json={"texto": " "}).status_code == 422
    assert api.put(f"{BASE}/9/resposta", json={"texto": "oi"}).status_code == 404
    assert api.put(f"{BASE}/1/arquivo", json={"arquivada": True}).status_code == 200
    assert api.get(f"{BASE}/aviso").json() == {"numero": 5}
    assert api.post(BASE, json=NOVA).status_code == 403  # o administrador não escreve para si mesmo


def test_admin_vendo_alguem_le_mas_nao_escreve_nem_apaga_o_aviso(tutor, gravadas, monkeypatch):  # noqa: F811
    api = _admin()
    monkeypatch.setattr(papel_mod, "papel_da_tela", lambda: Papel(GESTOR_REDE, "g1", "GESTOR_REDE"))
    assert api.post(BASE, json=NOVA).status_code == 403
    assert api.get(f"{BASE}/minhas").json()["pode_enviar"] is False
    assert api.post(f"{BASE}/minhas/lidas", json={"ate": "2027-01-02T00:00:00Z"}).status_code == 204
    assert gravadas == [("minhas", "g1")]
    monkeypatch.setattr(papel_mod, "papel_da_tela", lambda: Papel(GESTOR_REDE, None, "GESTOR_REDE", "R1"))
    assert api.get(f"{BASE}/minhas").json()["mensagens"] == []


def test_banco_fora_responde_503_sem_o_texto_no_log(tutor, catalogo, monkeypatch, caplog):  # noqa: F811
    def quebra(**m):
        raise RuntimeError(m["texto"])

    monkeypatch.setattr(repositorio, "enviar", quebra)
    assert _professor(tutor).post(BASE, json=NOVA).status_code == 503
    assert "O quiz não abriu" not in caplog.text


@pytest.mark.skipif(not os.environ.get("EDUTRILHA_TEST_DB_HOST"), reason="sem banco de desenvolvimento do EduTrilha")
def test_sql_de_verdade(monkeypatch):
    """Cria a tabela e faz tudo numa transação que é desfeita no fim: o banco fica como estava."""
    import psycopg

    from deeptutor.edutrilha.pratica import banco

    ddl = Path("specs/20270102-1410-fale-com-a-equipe/mensagens_ddl.sql").read_text("utf-8")
    ddl = ddl.replace("\nbegin;\n", "\n").replace("\ncommit;\n", "\n")
    partes = {k: os.environ[f"EDUTRILHA_TEST_DB_{v}"] for k, v in
              {"host": "HOST", "port": "PORT", "dbname": "NAME", "user": "USER", "password": "PASSWORD"}.items()}
    conn = psycopg.connect(**partes)

    @contextmanager
    def cursor():
        with conn.transaction(), conn.cursor() as cur:
            yield cur

    monkeypatch.setattr(banco, "cursor", cursor)
    monkeypatch.setattr(banco, "transacao", cursor)
    monkeypatch.setattr(repositorio, "LIMITE_POR_DIA", 3)

    def enviar(conta="p1", tipo="ERRO"):
        return repositorio.enviar(conta=conta, nome="P", perfil="DOCENTE", rede_id="", rede_nome="R", escola_nome="E",
                                  tipo=tipo, texto="t", tela="/chat", versao="1.1")

    try:
        conn.execute("create schema if not exists tutor")
        conn.execute("drop table if exists tutor.mensagens")
        conn.execute(ddl)
        a, b, c = enviar(), enviar(tipo="ELOGIO"), enviar()
        assert enviar() is None  # limite do dia, por conta
        d = enviar("p2")
        # Uma mensagem de ontem não conta para o limite de hoje.
        conn.execute("update tutor.mensagens set criada_em = now() - interval '1 day' where id = %s", (a,))
        e = enviar()
        assert e is not None

        assert [m["id"] for m in repositorio.listar(None, None, None)] == [e, d, c, b, a]
        assert [m["id"] for m in repositorio.listar(None, None, c)] == [b, a]
        assert [m["id"] for m in repositorio.listar(None, "ELOGIO", None)] == [b]
        assert [m["id"] for m in repositorio.minhas("p2")] == [d]
        assert repositorio.contar() == {"novas": 5, "total": 5}

        futuro = datetime.now(timezone.utc) + timedelta(hours=1)
        assert repositorio.responder(a, "r1", "adm")["situacao"] == "RESPONDIDA"
        assert (repositorio.nao_lidas("p1"), repositorio.nao_lidas("p2")) == (1, 0)
        repositorio.marcar_lidas("p1", futuro - timedelta(days=1))
        assert repositorio.nao_lidas("p1") == 1  # a resposta chegou depois do que a pessoa viu
        repositorio.marcar_lidas("p1", futuro)
        assert repositorio.nao_lidas("p1") == 0
        repositorio.responder(a, "r1", "adm")
        assert repositorio.nao_lidas("p1") == 0  # mesmo texto não avisa de novo
        repositorio.responder(a, "r2", "adm")
        assert repositorio.nao_lidas("p1") == 1  # corrigida: avisa

        assert repositorio.arquivar(a, True)["situacao"] == "ARQUIVADA"
        assert repositorio.arquivar(b, True)["situacao"] == "ARQUIVADA"
        assert a not in [m["id"] for m in repositorio.listar(None, None, None)]
        assert [m["id"] for m in repositorio.listar("ARQUIVADA", None, None)] == [b, a]
        assert repositorio.contar()["novas"] == 3
        assert repositorio.arquivar(a, False)["situacao"] == "RESPONDIDA"
        assert repositorio.arquivar(b, False)["situacao"] == "NOVA"
        assert repositorio.responder(0, "x", "adm") is None
    finally:
        conn.rollback()
        conn.close()
