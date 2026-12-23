"""PEI do aluno citado pelo nome: só a parte pedagógica, só da turma do professor, falha aberta."""

from __future__ import annotations

from datetime import datetime

from deeptutor.edutrilha.contexto import consultas, pei
from deeptutor.edutrilha.contexto.selecao import Selecao
from deeptutor.edutrilha.ficha.modelos import Escola, Faixa, Ficha, Turma

TURMA = "11111111-1111-4111-8111-111111111111"
PEI_TEXTO = """# PEI de Matemática · 9º ano

## Na aula de Matemática
Participa melhor em duplas.

## Pontos fortes
Memória visual e curiosidade com figuras.

## Necessidades
Tem laudo de TEA, CID F84, e toma medicação pela manhã.

## Objetivos do bimestre
Resolver problemas de proporção com tabela.

## Estratégias na sala de aula
- Enunciados curtos e lista de passos.
- Para o aluno com TDAH, tarefas em pedaços de 10 minutos.
- Conforme o laudo, evitar barulho.

## Na avaliação
Mais tempo e leitura em voz alta.

## Como acompanhar
Conversa quinzenal com a coordenação.

## Anamnese
Histórico familiar e de saúde.
"""


def _ficha():
    turma = Turma(TURMA, "9º A", "FUNDAMENTAL_ANOS_FINAIS", "9", "e1", "ESPECIALISTA", False, (Faixa("MT", "1", "Insuficiente", None, 2),))
    return Ficha("p1", "Maria", escolas=(Escola("e1", "EMEF Alencar"),), turmas=(turma,))


def test_filtro_deixa_so_as_secoes_pedagogicas():
    f = pei.filtrar_pei(PEI_TEXTO)
    for permitido in ("duplas", "Memória visual", "proporção com tabela", "Enunciados curtos", "Mais tempo", "coordenação"):
        assert permitido in f
    for proibido in ("TEA", "F84", "medicação", "laudo", "Anamnese", "saúde", "Necessidades", "TDAH"):
        assert proibido not in f
    assert "(condição omitida)" in f  # a estratégia útil fica, a condição não
    assert "tarefas em pedaços" in f


def test_filtro_sem_secoes_pedagogicas_devolve_vazio():
    assert pei.filtrar_pei("# PEI\n\n## Necessidades\nalgo\n\n## Anamnese\noutro") == ""
    assert pei.filtrar_pei("") == ""
    assert pei.filtrar_pei("texto solto sem título") == ""


ALUNOS = [
    {"estudante_id": "a1", "nome": "Ana Clara Souza"},
    {"estudante_id": "a2", "nome": "Ana Paula Lima"},
    {"estudante_id": "b1", "nome": "João Pedro Alves"},
    {"estudante_id": "c1", "nome": "Júlia Costa"},
]


def test_cita_por_primeiro_nome_unico_ignorando_acento_e_caixa():
    citados, amb = pei.alunos_citados("adapte para o JOAO a atividade", ALUNOS)
    assert [a["estudante_id"] for a in citados] == ["b1"] and amb == []
    citados, _ = pei.alunos_citados("a júlia termina cedo", ALUNOS)
    assert [a["estudante_id"] for a in citados] == ["c1"]


def test_nome_completo_desfaz_ambiguidade_e_primeiro_nome_repetido_e_ambiguo():
    citados, amb = pei.alunos_citados("a Ana Paula se perde no enunciado", ALUNOS)
    assert [a["estudante_id"] for a in citados] == ["a2"] and amb == []
    citados, amb = pei.alunos_citados("a Ana se perde no enunciado", ALUNOS)
    assert citados == [] and amb == ["Ana"]


def test_ninguem_citado_ou_palavra_comum_nao_casa():
    assert pei.alunos_citados("monte a oficina de proporção", ALUNOS) == ([], [])
    assert pei.alunos_citados("oi", []) == ([], [])


def test_montar_texto_tres_situacoes():
    citados = [ALUNOS[2], ALUNOS[3]]
    peis = {"b1": {"texto": PEI_TEXTO, "updated_at": datetime(2026, 12, 1)}}
    t = pei.montar_texto(citados, peis, ["Ana"])
    assert "PEI de João Pedro Alves" in t and "atualizado em 01/12/2026" in t and "manda na adaptação" in t
    assert "Júlia Costa: não há PEI registrado" in t
    assert 'O nome "Ana" corresponde a mais de um aluno' in t
    import re

    assert not re.search(r"\bTEA\b|F84|medica|Anamnese", t)


def test_pei_so_com_secoes_proibidas_vira_aviso():
    t = pei.montar_texto([ALUNOS[0]], {"a1": {"texto": "## Necessidades\nalgo"}}, [])
    assert "sem estratégias pedagógicas registradas" in t and "algo" not in t


def test_ler_so_com_ficha_turma_do_professor_e_mensagem(monkeypatch):
    chamadas = []
    monkeypatch.setattr(pei, "_consultar", lambda turma, msg: chamadas.append((turma, msg)) or "ok")
    assert pei.ler_pei_dos_citados(None, Selecao(TURMA), "oi João") == ""
    assert pei.ler_pei_dos_citados(_ficha(), Selecao(), "oi João") == ""
    assert pei.ler_pei_dos_citados(_ficha(), Selecao("22222222-2222-4222-8222-222222222222"), "oi João") == ""
    assert pei.ler_pei_dos_citados(_ficha(), Selecao(TURMA), "   ") == ""
    assert chamadas == []
    assert pei.ler_pei_dos_citados(_ficha(), Selecao(TURMA), "adapte para o João") == "ok"
    assert chamadas == [(TURMA, "adapte para o João")]


def test_falha_do_banco_nao_derruba(monkeypatch):
    def quebra(*a):
        raise RuntimeError("senha=segredo")

    monkeypatch.setattr(pei, "_consultar", quebra)
    assert pei.ler_pei_dos_citados(_ficha(), Selecao(TURMA), "adapte para o João") == ""


def test_consulta_do_pei_nos_dois_modos():
    cru = consultas.montar("pei_pedagogico", "cru")
    assert "pedagogico.peis_do_estudante" in cru and "turma_id = %s::uuid" in cru
    assert consultas.montar("pei_pedagogico", "views") == "SELECT * FROM tutor_leitura.pei_pedagogico WHERE turma_id = %s::uuid"


import pytest  # noqa: E402

# ---- PEI inteiro na página da turma ----
import asyncio  # noqa: E402
import json as _json  # noqa: E402


def test_endpoint_pei_so_para_docente(monkeypatch):
    from fastapi import HTTPException

    from deeptutor.edutrilha.contexto import api

    monkeypatch.setattr(api, "ve_turmas", lambda: False)
    with pytest.raises(HTTPException) as e:
        asyncio.run(api.pei_do_aluno("t", "a"))
    assert e.value.status_code == 403


def test_endpoint_pei_devolve_texto_sem_cache(monkeypatch):
    from deeptutor.edutrilha.contexto import api, pei as pei_mod

    monkeypatch.setattr(api, "ve_turmas", lambda: True)
    monkeypatch.setattr(api, "ficha_da_conta", lambda uid: object())
    monkeypatch.setattr(pei_mod, "ler_pei_completo", lambda f, t, a: {"existe": True, "texto": "# PEI\n## Necessidades\nx", "atualizado_em": "01/12/2026"})
    r = asyncio.run(api.pei_do_aluno("t", "a"))
    assert r.headers["cache-control"] == "no-store"
    assert _json.loads(r.body)["texto"].startswith("# PEI")


def test_endpoint_pei_turma_alheia_vira_404(monkeypatch):
    from fastapi import HTTPException

    from deeptutor.edutrilha.contexto import api, pei as pei_mod

    monkeypatch.setattr(api, "ve_turmas", lambda: True)
    monkeypatch.setattr(api, "ficha_da_conta", lambda uid: object())
    monkeypatch.setattr(pei_mod, "ler_pei_completo", lambda f, t, a: None)
    with pytest.raises(HTTPException) as e:
        asyncio.run(api.pei_do_aluno("t", "a"))
    assert e.value.status_code == 404


def test_ler_pei_completo_exige_turma_da_ficha():
    from deeptutor.edutrilha.contexto import pei as pei_mod

    assert pei_mod.ler_pei_completo(None, "t", "a") is None


def test_pagina_da_turma_marca_quem_tem_pei():
    from deeptutor.edutrilha.contexto import turma as turma_mod
    import inspect

    assert "com_pei" in inspect.signature(turma_mod.montar_pagina).parameters
