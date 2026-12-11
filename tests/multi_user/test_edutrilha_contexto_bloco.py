"""Bloco de contexto da conversa: privacidade (P2, P2b), tamanho (P5), próxima estação (P6), códigos (P9)."""

from __future__ import annotations

import re

import pytest

from deeptutor.edutrilha.contexto import bloco, codigos
from deeptutor.edutrilha.contexto.codigos import codigo_do_aluno
from deeptutor.edutrilha.contexto.modelos import AlunoNaEstacao, DadosDaEstacao, Descritor
from deeptutor.edutrilha.contexto.selecao import Selecao
from deeptutor.edutrilha.ficha.modelos import Escola, Faixa, Ficha, Turma

TURMA = "11111111-1111-4111-8111-111111111111"
OUTRA = "22222222-2222-4222-8222-222222222222"
NOME_PROF = "Maria Aparecida Sentinela"
CPF = "123.456.789-09"


def _faixas():
    return (
        Faixa("MT", "1", "Insuficiente", None, 3),
        Faixa("MT", "2", "Básico", None, 4),
        Faixa("MT", "3", "Proficiente", None, 5),
        Faixa("MT", "4", "Avançado", None, 2),
        Faixa("MT", "", "", None, 1),  # "Sem resultado nesta rodada"
        Faixa("LP", "2", "Básico", None, 6),
    )


def _ficha(faixas=None, demonstracao=False):
    return Ficha(
        professor_id="p1",
        nome_exibicao=NOME_PROF,
        cargo="Professora",
        especialidade="Matemática",
        demonstracao=demonstracao,
        escolas=(Escola("e1", "EMEF Alencar", "PROFESSOR", "r1", "Rede Municipal"),),
        turmas=(Turma(TURMA, "7º A", "FUNDAMENTAL_ANOS_FINAIS", "7", "e1", "ESPECIALISTA", False, faixas if faixas is not None else _faixas()),),
    )


def _aluno(i, prof, desc=None, **kw):
    return AlunoNaEstacao(
        estudante_id=f"aaaaaaaa-0000-4000-8000-{i:012d}",
        proficiencia=prof,
        nivel=kw.get("nivel", 2),
        acertos=kw.get("acertos", 13),
        itens_validos=kw.get("itens", 26),
        descritores=desc if desc is not None else {"D15": (0, 1), "D7": (1, 2), "D1": (2, 2)},
    )


def _dados(n=6):
    alunos = tuple(_aluno(i, 200.0 + i) for i in range(1, n + 1))
    descr = {"D15": Descritor("D15", "Tema", "Inferir o sentido de uma palavra."), "D7": Descritor("D7", "T", "Identificar o tema.")}
    return DadosDaEstacao(TURMA, "MT", "2", alunos, descr)


SEL_ESTACAO = Selecao(TURMA, "MT", "2")


def test_sem_ficha_nao_ha_bloco():
    assert bloco.montar_bloco(None, SEL_ESTACAO, _dados()) == ""


def test_sem_selecao_so_o_contexto_implicito_sem_nome_do_professor():
    texto = bloco.montar_bloco(_ficha())
    assert "docente" in texto and "EMEF Alencar" in texto and "Matemática" in texto
    assert NOME_PROF not in texto and "Maria" not in texto
    assert "Turma selecionada" not in texto


def test_so_a_turma_traz_apenas_agregados_P2b():
    texto = bloco.montar_bloco(_ficha(), Selecao(TURMA))
    assert "Turma selecionada: 7º A (7º ano)" in texto
    assert "Básico 4" in texto and "Proficiente 5" in texto
    assert "Sem resultado" not in texto
    assert not re.search(r"prof\. \d", texto) and not re.search(r"^ALUNO_", texto, re.M)


def test_com_estacao_traz_uma_linha_por_aluno_com_codigo_e_descritores():
    texto = bloco.montar_bloco(_ficha(), SEL_ESTACAO, _dados())
    assert "Estação selecionada: Básico (Matemática), 6 alunos; próxima estação: Proficiente" in texto
    assert "D15: Inferir o sentido de uma palavra. (acerto 0%)" in texto
    linhas = [ln for ln in texto.splitlines() if re.match(r"^ALUNO_[0-9A-F]{10} ·", ln)]
    assert len(linhas) == 6
    assert linhas[0] == f"{codigo_do_aluno(_dados().alunos[0].estudante_id)} · prof. 201 · nível 2 · 13/26 · fracos: D15"


def test_nada_pessoal_nem_id_de_aluno_vaza_P2():
    dados = _dados()
    texto = bloco.montar_bloco(_ficha(), SEL_ESTACAO, dados)
    for aluno in dados.alunos:
        assert aluno.estudante_id not in texto
        assert aluno.estudante_id.split("-")[-1] not in texto
    for proibido in (NOME_PROF, "Aparecida", CPF, "@", "laudo", "CID", "saúde", TURMA):
        assert proibido not in texto


def test_estacao_de_outra_turma_e_ignorada_P2c():
    dados = DadosDaEstacao(OUTRA, "MT", "2", _dados().alunos)
    texto = bloco.montar_bloco(_ficha(), SEL_ESTACAO, dados)
    assert not re.search(r"prof\. \d", texto) and "Estação selecionada" not in texto


def test_turma_que_nao_e_do_professor_nao_gera_contexto_de_turma():
    texto = bloco.montar_bloco(_ficha(), Selecao(OUTRA, "MT", "2"), _dados())
    assert "Turma selecionada" not in texto and not re.search(r"prof\. \d", texto)


def test_proxima_estacao_P6():
    turma = _ficha().turmas[0]
    assert bloco.proxima_estacao(turma, "MT", "1").nome == "Básico"
    assert bloco.proxima_estacao(turma, "MT", "3").nome == "Avançado"
    assert bloco.proxima_estacao(turma, "MT", "4") is None
    assert bloco.proxima_estacao(turma, "LP", "2") is None  # só existe no próprio componente
    assert bloco.proxima_estacao(turma, "MT", "") is None
    texto = bloco.montar_bloco(_ficha(), Selecao(TURMA, "MT", "4"), DadosDaEstacao(TURMA, "MT", "4", _dados().alunos))
    assert "é a estação mais avançada" in texto


def test_proxima_pula_faixa_vazia():
    faixas = (Faixa("MT", "1", "Insuficiente", None, 2), Faixa("MT", "2", "Básico", None, 0), Faixa("MT", "3", "Proficiente", None, 4))
    assert bloco.proxima_estacao(_ficha(faixas).turmas[0], "MT", "1").nome == "Proficiente"


def test_aluno_sem_resultado_e_contado_e_nunca_ganha_valor_P2d():
    alunos = (*_dados(3).alunos, AlunoNaEstacao("aaaaaaaa-0000-4000-8000-000000000099"))
    texto = bloco.montar_bloco(_ficha(), SEL_ESTACAO, DadosDaEstacao(TURMA, "MT", "2", alunos))
    assert "1 aluno(s) sem resultado" in texto
    assert len([ln for ln in texto.splitlines() if re.match(r"^ALUNO_[0-9A-F]{10} ·", ln)]) == 3
    assert codigo_do_aluno("aaaaaaaa-0000-4000-8000-000000000099") not in texto


def test_aluno_sem_descritores_diz_nenhum():
    dados = DadosDaEstacao(TURMA, "MT", "2", (_aluno(1, 250.0, desc={}),))
    assert "fracos: nenhum" in bloco.montar_bloco(_ficha(), SEL_ESTACAO, dados)


def test_descritores_do_grupo_exigem_dois_alunos():
    alunos = (_aluno(1, 250.0, {"D9": (0, 2)}), _aluno(2, 251.0, {"D3": (0, 1)}), _aluno(3, 252.0, {"D3": (0, 1)}))
    frageis = [c for c, _ in bloco.descritores_frageis_do_grupo(alunos)]
    assert frageis == ["D3"]


def test_descritor_fragil_do_aluno_so_abaixo_de_50_e_ordenado():
    aluno = _aluno(1, 250.0, {"D10": (0, 2), "D2": (0, 2), "D5": (1, 2), "D6": (2, 2), "D8": (1, 4)})
    assert bloco.descritores_frageis_do_aluno(aluno) == ["D2", "D10", "D8"]


@pytest.mark.parametrize("n", [1, 12, 40, 80, 200])
def test_tamanho_respeita_o_limite_com_estacao_P5(n):
    texto = bloco.montar_bloco(_ficha(), SEL_ESTACAO, _dados(n))
    assert len(texto) <= bloco.LIMITE_COM_ESTACAO
    if n >= 80:
        assert "e mais" in texto and "proficiência média" in texto
        # entram primeiro os de menor proficiência
        assert codigo_do_aluno(_dados().alunos[0].estudante_id) + " · prof. 201" in texto


def test_tamanho_sem_estacao_respeita_o_limite_P5():
    muitas = tuple(Faixa(f"C{i}", str(j), "Nome longo da faixa " * 3, None, 9) for i in range(6) for j in range(1, 5))
    ficha = _ficha(muitas)
    assert len(bloco.montar_bloco(ficha)) <= bloco.LIMITE_SEM_ESTACAO
    assert len(bloco.montar_bloco(ficha, Selecao(TURMA))) <= bloco.LIMITE_SEM_ESTACAO


def test_codigo_e_estavel_por_aluno_e_unico_P9():
    ids = [f"aaaaaaaa-0000-4000-8000-{i:012d}" for i in (5, 1, 3)]
    a = codigos.atribuir(ids)
    assert a == codigos.atribuir(list(reversed(ids)))  # não depende da ordem
    assert a[ids[0]] == codigos.atribuir([ids[0]])[ids[0]] == codigo_do_aluno(ids[0])  # nem do grupo
    assert len(set(a.values())) == 3  # ids que só diferem no fim ainda dão códigos diferentes
    assert all(codigos.PADRAO.fullmatch(c) for c in a.values())
    assert codigo_do_aluno(ids[0].upper()) == codigo_do_aluno(ids[0])


def test_codigo_nao_contem_o_id_e_acha_codigos_no_texto():
    eid = "22efbc3b-edd6-4335-be3f-cdde2a2994c6"
    c = codigo_do_aluno(eid)
    assert "22EFBC3B" not in c and "2A2994C6" not in c
    assert codigos.achar_codigos(f"Comece pelo {c} e depois {c}, e o ALUNO_curto não vale.") == [c]


def test_demonstracao_e_marcada():
    assert "Dados de demonstração" in bloco.montar_bloco(_ficha(demonstracao=True))


def test_selecao_invalida_vira_sem_selecao():
    assert Selecao.de_dict(None) == Selecao()
    assert Selecao.de_dict({"turma_id": "x' OR 1=1"}) == Selecao()
    assert Selecao.de_dict({"componente": "MT", "faixa": "2"}) == Selecao()  # estação sem turma
    assert Selecao.de_dict({"turma_id": TURMA, "componente": "MT", "faixa": "9; DROP"}) == Selecao(TURMA)
    assert Selecao.de_dict({"turma_id": TURMA, "componente": "mt", "faixa": 2}) == Selecao(TURMA, "MT", "2")
    assert Selecao.de_dict({"turma_id": TURMA}).tem_estacao is False


def test_turma_de_outra_escola_diz_qual_e():
    ficha = _ficha()
    ficha = Ficha(ficha.professor_id, ficha.nome_exibicao, ficha.cargo, ficha.especialidade, ficha.demonstracao,
                  escolas=(Escola("e1", "EMEF Alencar"), Escola("e2", "EE Rui Barbosa")),
                  turmas=(Turma(TURMA, "7º A", "EF", "7", "e2", "ESPECIALISTA", False, _faixas()),))
    assert "na escola EE Rui Barbosa" in bloco.montar_bloco(ficha, Selecao(TURMA))
    assert "na escola" not in bloco.montar_bloco(_ficha(), Selecao(TURMA))  # a turma é da escola principal
