"""Rede do gestor e parceiro do gestor (spec 20261220-1500-parceiros-gestor). Sem rede ou erro: nega."""

from __future__ import annotations

from uuid import uuid4

from deeptutor.edutrilha.gestor import RedeDoGestor, consultas, parceiros_do_gestor, redes_do_gestor


def _rede(funcao="GESTOR_REDE", esfera="MUNICIPAL", ibge="2704302", uf="AL", escola=""):
    return RedeDoGestor(funcao=funcao, rede_id="r", rede_nome="x", esfera=esfera, uf=uf, codigo_ibge=ibge, escola_id=escola)


def test_gestor_de_rede_municipal_vai_ao_parceiro_do_municipio_pelo_codigo_ibge():
    assert parceiros_do_gestor([_rede(ibge="2704302")]) == ["parceiro-do-gestor-maceio"]
    assert parceiros_do_gestor([_rede(ibge="2705507")]) == ["parceiro-do-gestor-murici"]
    assert parceiros_do_gestor([_rede(ibge="2706307")]) == ["parceiro-do-gestor-palmeira-dos-indios"]


def test_rede_estadual_vai_ao_parceiro_de_alagoas_e_gestor_de_escola_conta_igual():
    assert parceiros_do_gestor([_rede(esfera="ESTADUAL", ibge="")]) == ["parceiro-do-gestor-alagoas"]
    assert parceiros_do_gestor([_rede(funcao="GESTOR_ESCOLAR", escola="e1")]) == ["parceiro-do-gestor-maceio"]


def test_rede_sem_parceiro_ou_sem_codigo_nao_tem_parceiro():
    assert parceiros_do_gestor([_rede(ibge="2700102")]) == []  # Água Branca, fora dos lotes
    assert parceiros_do_gestor([_rede(ibge="2707701")]) == ["parceiro-do-gestor-rio-largo"]  # leve, lote 1
    assert parceiros_do_gestor([_rede(ibge="")]) == []  # nunca por nome
    assert parceiros_do_gestor([_rede(esfera="ESTADUAL", uf="SP", ibge="")]) == []
    assert parceiros_do_gestor([]) == []


def test_docente_e_outras_funcoes_nao_ganham_parceiro_do_gestor():
    for funcao in ("DOCENTE", "ADMINISTRADOR", "RESPONSAVEL"):
        assert parceiros_do_gestor([_rede(funcao=funcao)]) == []


def test_varios_vinculos_dao_todos_os_parceiros_sem_repetir():
    redes = [_rede(funcao="GESTOR_ESCOLAR", escola="e1"), _rede(funcao="GESTOR_ESCOLAR", escola="e2"), _rede(esfera="ESTADUAL", ibge="", funcao="GESTOR_ESCOLAR", escola="e3")]
    assert parceiros_do_gestor(redes) == ["parceiro-do-gestor-maceio", "parceiro-do-gestor-alagoas"]


def test_sem_banco_configurado_ou_sem_pessoa_a_lista_e_vazia(monkeypatch):
    for nome in ("EDUTRILHA_DATABASE_URL", "EDUTRILHA_DB_HOST", "EDUTRILHA_DB_USER", "EDUTRILHA_DB_NAME", "EDUTRILHA_DB_PASSWORD"):
        monkeypatch.delenv(nome, raising=False)
    assert redes_do_gestor("11111111-1111-1111-1111-111111111111") == []
    monkeypatch.setenv("EDUTRILHA_DATABASE_URL", "postgresql://invalido.invalid/x")
    assert redes_do_gestor("") == []
    assert redes_do_gestor("11111111-1111-1111-1111-111111111111") == []  # banco inalcançável: nega, não levanta


def test_a_consulta_le_as_tabelas_direto_sem_dado_pessoal():
    sql = consultas.GESTOR_REDES.lower()
    assert "identidade.vinculos_escola" in sql and "identidade.redes" in sql
    assert "tutor_leitura" not in sql  # sem visões
    for proibido in ("cpf", "email", "telefone", "password", "nome_exibicao", "u.nome"):
        assert proibido not in sql
    assert "= any(%s)" in sql


# --- I0: liberação no login e rota direta -----------------------------------------------------------------------
from types import SimpleNamespace  # noqa: E402

import pytest  # noqa: E402
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: E402,F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: E402,F401

from deeptutor.edutrilha.contexto import ligacao  # noqa: E402
from deeptutor.edutrilha.gestor import acesso  # noqa: E402
from deeptutor.multi_user.grants import load_grant  # noqa: E402

MACEIO = [_rede(funcao="GESTOR_REDE", ibge="2704302")]
# spec 20261226-1810 (D4): toda conta ligada recebe, no login, os especialistas do mapa, depois dos do gestor.
# Os especialistas do mapa, na ordem do arquivo (o 5º ano entrou na spec 20261227-1700).
ESP = [
    "parceiro-de-matem-tica-9-ano", "parceiro-de-l-ngua-portuguesa-9-ano",
    "parceiro-de-matem-tica-5-ano", "parceiro-de-l-ngua-portuguesa-5-ano",
        "parceiro-de-matem-tica-4-ano", "parceiro-de-l-ngua-portuguesa-4-ano",
        "parceiro-de-matem-tica-3-ano", "parceiro-de-l-ngua-portuguesa-3-ano",
        "parceiro-de-matem-tica-8-ano", "parceiro-de-l-ngua-portuguesa-8-ano",
        "parceiro-de-matem-tica-7-ano", "parceiro-de-l-ngua-portuguesa-7-ano",
        "parceiro-de-matem-tica-6-ano", "parceiro-de-l-ngua-portuguesa-6-ano",
        "parceiro-de-matem-tica-2-ano", "parceiro-de-l-ngua-portuguesa-2-ano",
        "parceiro-de-matem-tica-1-ano", "parceiro-de-l-ngua-portuguesa-1-ano",
]


def _partners(user_id):
    return [p["partner_id"] for p in load_grant(user_id)["partners"]]


def test_gestor_recebe_o_parceiro_da_rede_no_login(tutor, catalogo, monkeypatch):  # noqa: F811
    monkeypatch.setattr(acesso, "redes_do_gestor", lambda pessoa: MACEIO)
    client, connect = tutor
    connect(_ok(["GESTOR_REDE"]))
    uid = _sign_in(client).json()["user_id"]
    assert _partners(uid) == ["parceiro-do-gestor-maceio", *ESP]
    assert acesso.parceiro_do_turno(uid) == "parceiro-do-gestor-maceio"


def test_o_proximo_login_refaz_a_concessao_sem_apagar(tutor, catalogo, monkeypatch):  # noqa: F811
    monkeypatch.setattr(acesso, "redes_do_gestor", lambda pessoa: MACEIO)
    client, connect = tutor
    connect(_ok(["GESTOR_ESCOLAR"], sub="2e8f6a52-6f6b-4f0e-9c3a-0d6e3f1b2a11"))
    uid = _sign_in(client).json()["user_id"]
    _sign_in(client)
    assert _partners(uid) == ["parceiro-do-gestor-maceio", *ESP]


def test_docente_nunca_recebe_parceiro_do_gestor(tutor, catalogo, monkeypatch):  # noqa: F811
    monkeypatch.setattr(acesso, "redes_do_gestor", lambda pessoa: MACEIO)  # mesmo com vínculo de rede
    client, connect = tutor
    connect(_ok(["DOCENTE"]))
    uid = _sign_in(client).json()["user_id"]
    assert _partners(uid) == ESP  # só os especialistas; nenhum parceiro do gestor
    assert acesso.parceiro_do_turno(uid) is None


def test_gestor_sem_rede_ou_com_banco_fora_vai_ao_parceiro_de_alagoas_e_o_login_segue(tutor, catalogo, monkeypatch):  # noqa: F811
    # Decisão D1 (spec 20261223-0859-acesso-por-perfil): sem parceiro próprio, o de Alagoas atende.
    client, connect = tutor
    monkeypatch.setattr(acesso, "redes_do_gestor", lambda pessoa: [])
    connect(_ok(["GESTOR_REDE"]))
    uid = _sign_in(client).json()["user_id"]
    assert _partners(uid) == ["parceiro-do-gestor-alagoas", *ESP]
    assert acesso.parceiro_do_turno(uid) == "parceiro-do-gestor-alagoas"

    def quebra(pessoa):
        raise RuntimeError("banco fora")

    monkeypatch.setattr(acesso, "redes_do_gestor", quebra)
    connect(_ok(["GESTOR_REDE"]))
    assert _sign_in(client).status_code == 200
    assert _partners(uid) == ["parceiro-do-gestor-alagoas", *ESP]


def test_docente_nunca_recebe_o_parceiro_padrao_do_gestor(tutor, catalogo, monkeypatch):  # noqa: F811
    client, connect = tutor
    monkeypatch.setattr(acesso, "redes_do_gestor", lambda pessoa: [])
    connect(_ok(["DOCENTE"]))
    uid = _sign_in(client).json()["user_id"]
    assert _partners(uid) == ESP and acesso.parceiro_do_turno(uid) is None


def test_especialista_atribuido_pelo_administrador_sobrevive_ao_login(tutor, catalogo, monkeypatch):  # noqa: F811
    # Antes, cada login regravava a concessão só com os parceiros do gestor e o professor perdia o especialista.
    from deeptutor.multi_user.grants import load_grant, save_grant

    client, connect = tutor
    monkeypatch.setattr(acesso, "redes_do_gestor", lambda pessoa: MACEIO)
    sub = str(uuid4())
    connect(_ok(["DOCENTE"], sub=sub))
    uid = _sign_in(client).json()["user_id"]
    g = load_grant(uid)
    g["partners"] = [{"partner_id": "parceiro-de-matem-tica-9-ano"}, {"partner_id": "parceiro-do-gestor-murici"}]
    save_grant(uid, g)
    _sign_in(client)
    # o especialista fica; o parceiro do gestor que não vem do vínculo (docente não tem) sai
    assert _partners(uid) == ESP

    connect(_ok(["GESTOR_REDE"], sub=sub))
    _sign_in(client)
    # gestor: o da rede primeiro (é o destino da conversa), o especialista atribuído depois
    assert _partners(uid) == ["parceiro-do-gestor-maceio", *ESP]
    assert acesso.parceiro_do_turno(uid) == "parceiro-do-gestor-maceio"


def test_especialista_do_professor_nunca_vira_destino_da_conversa_do_gestor(tutor, catalogo, monkeypatch):  # noqa: F811
    from deeptutor.multi_user.grants import load_grant, save_grant

    client, connect = tutor
    monkeypatch.setattr(acesso, "redes_do_gestor", lambda pessoa: MACEIO)
    connect(_ok(["GESTOR_REDE"]))
    uid = _sign_in(client).json()["user_id"]
    g = load_grant(uid)
    g["partners"] = [{"partner_id": "parceiro-de-matem-tica-9-ano"}]
    save_grant(uid, g)
    assert acesso.parceiro_do_turno(uid) is None


def test_apresentacao_do_parceiro_tem_nome_rede_e_observatorio():
    assert acesso.apresentacao("parceiro-do-gestor-maceio") == {
        "id": "parceiro-do-gestor-maceio",
        "nome": "Parceiro do Gestor · Maceió",
        "rede": "rede municipal de Maceió",
        "observatorio_url": "https://edutrilha.com.br/observatorio/municipio/2704302",
    }
    assert acesso.apresentacao("parceiro-do-gestor-alagoas")["observatorio_url"].endswith("/observatorio/uf/AL")
    assert acesso.apresentacao("parceiro-de-matem-tica-9-ano") is None
    # todo parceiro do gestor do mapa tem apresentação
    for pid in acesso.todos_os_parceiros_do_gestor():
        assert acesso.apresentacao(pid) is not None, pid


def test_a_conversa_do_gestor_vai_ao_parceiro_e_so_a_dele(tutor, catalogo, monkeypatch):  # noqa: F811
    monkeypatch.setattr(acesso, "redes_do_gestor", lambda pessoa: MACEIO)
    client, connect = tutor
    connect(_ok(["GESTOR_REDE"]))
    uid = _sign_in(client).json()["user_id"]
    monkeypatch.setattr("deeptutor.multi_user.context.get_current_user", lambda: SimpleNamespace(id=uid, is_admin=False))
    guiada = {"guiada": True, "allowed_capabilities": ["chat"]}
    # o parceiro vem do servidor: o valor do navegador é descartado
    out = ligacao.aplicar(guiada, {"content": "oi", "consult_partner_id": "parceiro-do-gestor-alagoas"})
    assert out["consult_partner_id"] == "parceiro-do-gestor-maceio"
    assert out["partner_discussion_group_id"] is None
    assert ligacao.CHAVE not in out  # sem seleção de turma: isso é do docente


def test_conta_sem_parceiro_ou_administrador_segue_sem_rota(monkeypatch):
    monkeypatch.setattr(acesso, "parceiro_do_turno", lambda uid: "parceiro-do-gestor-maceio")
    monkeypatch.setattr("deeptutor.multi_user.context.get_current_user", lambda: SimpleNamespace(id="a", is_admin=True))
    payload = {"content": "oi"}
    assert ligacao.aplicar({"guiada": True}, payload) == payload
    monkeypatch.setattr("deeptutor.multi_user.context.get_current_user", lambda: SimpleNamespace(id="u", is_admin=False))
    monkeypatch.setattr(acesso, "parceiro_do_turno", lambda uid: None)
    assert ligacao.aplicar({"guiada": True}, payload) == payload


def test_meu_parceiro_apresenta_o_parceiro_do_gestor_e_nada_ao_docente(tutor, catalogo, monkeypatch):  # noqa: F811
    from deeptutor.edutrilha.contexto import ligacao
    from deeptutor.edutrilha.ficha import api as ficha_api

    monkeypatch.setattr(ligacao, "ficha_da_conta", lambda uid: None)
    conta = {}
    monkeypatch.setattr("deeptutor.multi_user.context.get_current_user", lambda: SimpleNamespace(id=conta["uid"], is_admin=False))
    client, connect = tutor
    monkeypatch.setattr(acesso, "redes_do_gestor", lambda pessoa: MACEIO)
    connect(_ok(["GESTOR_ESCOLAR"]))
    conta["uid"] = _sign_in(client).json()["user_id"]
    r = ficha_api.meu_parceiro()
    assert r["perfil"] == "GESTOR_ESCOLAR" and r["padrao"] is False and r["da_aula"] is False
    assert r["parceiro"]["nome"] == "Parceiro do Gestor · Maceió"
    assert r["parceiro"]["observatorio_url"].endswith("/observatorio/municipio/2704302")

    # rede sem parceiro próprio: atende o de Alagoas, e a tela sabe que é o padrão
    monkeypatch.setattr(acesso, "redes_do_gestor", lambda pessoa: [])
    connect(_ok(["GESTOR_REDE"]))
    conta["uid"] = _sign_in(client).json()["user_id"]
    r = ficha_api.meu_parceiro()
    assert r["parceiro"]["id"] == "parceiro-do-gestor-alagoas" and r["padrao"] is True

    connect(_ok(["DOCENTE"]))
    conta["uid"] = _sign_in(client).json()["user_id"]
    assert ficha_api.meu_parceiro() == {
        "perfil": "DOCENTE", "parceiro": None, "padrao": False, "da_aula": False,
        # spec 20261226-1810: o alcance e a conta da tela (para guardar o modo por conta)
        "alcanca_turmas": False, "conta": conta["uid"],
        # spec 20261226-1810 (D8): o papel da tela
        "papel": {"tipo": "docente", "como_rede": False, "rede_id": None, "pode_modo_professor": False, "normas": False},
    }
