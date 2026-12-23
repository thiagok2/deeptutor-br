"""Carga única do CPF: só preenche quem não tem, nunca troca, e não mostra CPF na saída."""

from __future__ import annotations

from uuid import uuid4

from tests.multi_user.test_edutrilha_login import tutor  # noqa: F401

from deeptutor.edutrilha import auth as edutrilha
from deeptutor.edutrilha import carga_cpf
from deeptutor.multi_user import identity

CPF_NOVO = "52998224725"
CPF_ANTIGO = "11144477735"


def _pessoa(nome: str) -> edutrilha.Person:
    return edutrilha.Person(edutrilha_id=str(uuid4()), name=nome, is_admin=False)


def test_preenche_so_quem_nao_tem_e_mostra_so_contagens(tutor, monkeypatch, capsys):  # noqa: F811
    sem, com, fora = _pessoa("Sem"), _pessoa("Com"), _pessoa("Fora")
    u_sem, _ = edutrilha.link_account(sem)
    u_com, _ = edutrilha.link_account(com, CPF_ANTIGO)
    edutrilha.link_account(fora)
    assert set(edutrilha.pessoas_sem_cpf()) == {sem.edutrilha_id, fora.edutrilha_id}

    lidos: list[list[str]] = []

    def ler(pessoas):
        lidos.append(pessoas)
        return {sem.edutrilha_id: "529.982.247-25", com.edutrilha_id: CPF_NOVO}

    monkeypatch.setattr(carga_cpf, "ler_cpfs", ler)
    assert carga_cpf.main([]) == 0  # sem --gravar: nada muda
    assert "cpf" not in identity.load_users()[u_sem]
    assert carga_cpf.main(["--gravar"]) == 0

    users = identity.load_users()
    assert users[u_sem]["cpf"] == CPF_NOVO
    assert users[u_com]["cpf"] == CPF_ANTIGO  # nunca troca
    assert com.edutrilha_id not in lidos[0]  # só pergunta por quem não tem
    saida = capsys.readouterr().out
    assert "gravadas: 1" in saida and "sem CPF no EduTrilha: 1" in saida
    assert CPF_NOVO not in saida and "529.982.247-25" not in saida
