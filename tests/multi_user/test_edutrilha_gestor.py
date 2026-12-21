"""Rede do gestor e parceiro do gestor (spec 20261220-1500-parceiros-gestor). Sem rede ou erro: nega."""

from __future__ import annotations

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


def test_rede_fora_das_quatro_ou_sem_codigo_nao_tem_parceiro():
    assert parceiros_do_gestor([_rede(ibge="2707701")]) == []  # Rio Largo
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
