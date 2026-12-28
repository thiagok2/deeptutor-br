"""Spec 20261227-1700-especialistas-por-ano, Entrega 4: sugestão da quinzena (D6), P4 e P7."""

from __future__ import annotations

import asyncio
from datetime import date
import json
from types import SimpleNamespace

from fastapi import HTTPException
import pytest

from deeptutor.edutrilha.banco_questoes.modelo import Questao
from deeptutor.edutrilha.pratica import anos, questoes, repositorio
from deeptutor.edutrilha.quinzena import api, modelo

TEXTO_LEVE = """# MT4-05 Quinzenas

> Versão preliminar, ainda não validada pelo especialista pedagógico.

## Quinzena 1: Números até 10 000
- Habilidade: EF04MA01. Ler e escrever números até a ordem das dezenas de milhar.
- Precisa de apoio: material dourado com números até 1 000;
  depois, escrever por extenso.
- No caminho: quadro de ordens com números até 10 000.
- Avançando: compor e decompor de três jeitos diferentes.
- Questões: T-4-MT-1, T-4-MT-2, [T-4-MT-3]

## Quinzena 2: Adição e subtração
- **Habilidade:** EF04MA03. Resolver problemas de adição e subtração.
- **Precisa de apoio:** problemas com uma só etapa.
- **No caminho:** problemas com duas etapas.
- **Avançando:** inventar o problema a partir da conta.
- **Questões:** —

## Observações
- Habilidade: isto não é quinzena.
"""

TEXTO_CONTEUDO = """## Quinzena 1: Sons das letras
- Habilidade: EF01LP02.
- Turma: roda de leitura com a turma toda.
"""


def test_ler_texto_do_ano_leve():
    qs = modelo.ler_texto(TEXTO_LEVE)
    assert [q["numero"] for q in qs] == [1, 2]
    primeira = qs[0]
    assert primeira["titulo"] == "Números até 10 000"
    assert primeira["habilidade"].startswith("EF04MA01.")
    assert primeira["atividade_por_nivel"]["apoio"].endswith("depois, escrever por extenso.")
    assert set(primeira["atividade_por_nivel"]) == {"apoio", "caminho", "avancando"}
    assert primeira["questoes"] == ["T-4-MT-1", "T-4-MT-2", "T-4-MT-3"]
    assert qs[1]["questoes"] == [] and qs[1]["habilidade"].startswith("EF04MA03")


def test_ler_texto_do_ano_de_conteudo():
    (q,) = modelo.ler_texto(TEXTO_CONTEUDO)
    assert q["atividade_por_nivel"] == {"turma": "roda de leitura com a turma toda."} and q["questoes"] == []


@pytest.mark.parametrize("ruim", [
    "## Quinzena 1: A\n- Turma: x\n## Quinzena 1: B\n- Turma: y\n",
    "## Quinzena 21: A\n- Turma: x\n",
    "## Quinzena 1: A\n- Habilidade: x\n",
    "## Quinzena 1: A\n- Precisa de apoio: x\n- Turma: y\n",
])
def test_ler_texto_recusa_formato_errado(ruim):
    with pytest.raises(modelo.FormatoInvalido):
        modelo.ler_texto(ruim)


def test_indice_da_quinzena():
    inicio = date(2027, 2, 8)
    assert modelo.indice_da_quinzena(date(2027, 2, 8), inicio) == 0
    assert modelo.indice_da_quinzena(date(2027, 2, 21), inicio) == 0
    assert modelo.indice_da_quinzena(date(2027, 2, 22), inicio) == 1
    assert modelo.indice_da_quinzena(date(2027, 1, 10), inicio) == 0  # antes do início
    assert modelo.indice_da_quinzena(date(2027, 12, 20), inicio) == 19  # depois da 20ª
    # Sem ano letivo: 1º de fevereiro.
    assert modelo.indice_da_quinzena(date(2027, 2, 15), None) == 1


def test_da_vez_usa_a_ultima_escrita():
    qs = [{"numero": 1}, {"numero": 3}]
    assert modelo.da_vez(qs, 0)["numero"] == 1
    assert modelo.da_vez(qs, 1)["numero"] == 1
    assert modelo.da_vez(qs, 5)["numero"] == 3
    assert modelo.da_vez([], 0) is None


def test_nome_do_arquivo():
    assert modelo.nome_do_arquivo("MT", "4º Ano B") == "mt-4ano"
    assert modelo.nome_do_arquivo("LP", "1º ano") == "lp-1ano"
    assert modelo.nome_do_arquivo("CI", "4º ano") is None and modelo.nome_do_arquivo("MT", "") is None


def test_texto_e_json_das_bases_estao_iguais():
    """Todo ``*-quinzenas.md`` das bases tem o JSON no pacote, igual ao texto (D6)."""
    import importlib.util
    from pathlib import Path

    caminho = Path(__file__).resolve().parents[2] / "scripts" / "montar_quinzenas.py"
    spec = importlib.util.spec_from_file_location("montar_quinzenas", caminho)
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    for pasta, arquivo in script.fontes():
        destino = modelo.DADOS / f"{pasta}.json"
        assert destino.is_file(), f"falta o JSON de {pasta}: rode scripts/montar_quinzenas.py"
        assert json.loads(destino.read_text(encoding="utf-8")) == script.montar(arquivo), pasta


# --- rotas ---------------------------------------------------------------------------------------


def _q(i: int, ano: str = "4º ano", componente: str = "MT") -> Questao:
    return Questao(
        id=f"T-{ano[0]}-{componente}-{i}", origem="TUTOR_NOVO", componente=componente, ano_avaliado=ano,
        descritor_codigo=f"EF0{ano[0]}MA0{i}", nivel=1, enunciado=f"Q{i}", alternativas=["1", "2", "3", "4"],
        gabarito="A",
    )


@pytest.fixture
def turmas(monkeypatch, tmp_path):
    (tmp_path / "mt-4ano.json").write_text(json.dumps({"quinzenas": modelo.ler_texto(TEXTO_LEVE)}), encoding="utf-8")
    (tmp_path / "lp-1ano.json").write_text(json.dumps({"quinzenas": modelo.ler_texto(TEXTO_CONTEUDO)}),
                                           encoding="utf-8")
    monkeypatch.setattr(modelo, "DADOS", tmp_path)
    anos_das_turmas = {"t4": "4º Ano A", "t1": "1º ano", "t5": "5º ano", "t7": "7º ano"}
    monkeypatch.setattr(repositorio, "turma", lambda tid: {"turma_id": tid, "nome": "X",
                                                         "ano_escolar": anos_das_turmas[tid]})
    from deeptutor.edutrilha import papel
    from deeptutor.edutrilha.contexto import turma as contexto_turma

    ficha = SimpleNamespace(turmas=[SimpleNamespace(turma_id=t) for t in anos_das_turmas])
    monkeypatch.setattr(papel, "turmas_da_tela", lambda: ficha)
    monkeypatch.setattr(contexto_turma, "inicio_do_ano_letivo", lambda tid: date(2000, 1, 1))  # 20ª → a 2ª escrita
    gravados: list[tuple] = []
    monkeypatch.setattr(api, "registrar_uso", lambda acao, **kw: gravados.append((acao, kw.get("turma_id"))))
    monkeypatch.setattr(api, "_conta", lambda: "conta-prof")
    questoes.BANCO.carregar([_q(1), _q(2), _q(9, "9º ano")])
    yield SimpleNamespace(gravados=gravados, ficha=ficha)
    questoes.BANCO.esquecer()


def _get(turma_id, componente="MT"):
    return asyncio.run(api.quinzena(turma_id=turma_id, componente=componente))


def test_ano_leve_recebe_a_quinzena_com_as_questoes_do_banco(turmas, monkeypatch):
    monkeypatch.setattr(modelo, "indice_da_quinzena", lambda hoje, inicio: 0)
    r = _get("t4")
    assert r["disponivel"] and r["tipo"] == "leve" and r["numero"] == 1 and r["total"] == 20
    assert [a["nivel"] for a in r["atividades"]] == ["apoio", "caminho", "avancando"]
    assert r["questoes"] == ["T-4-MT-1", "T-4-MT-2"]  # T-4-MT-3 não está no banco
    assert r["descritores"] == ["EF04MA01", "EF04MA02"]
    assert r["tem_pratica"] is True  # o 4º já está aberto na Prática
    monkeypatch.setattr("deeptutor.edutrilha.quinzena.api.ano_tem_pratica", lambda a: False)
    assert _get("t4")["tem_pratica"] is False  # ano fechado na Prática: sem o botão


def test_sem_quinzena_escrita_usa_a_ultima(turmas):
    r = _get("t4")
    assert r["numero"] == 2 and r["da_vez"] == 20 and r["questoes"] == [] and r["tem_pratica"] is False


def test_ano_de_conteudo_nao_tem_questao_nem_pratica(turmas):
    """P4: 1º e 2º ano: só conteúdo para a turma toda, sem botões de questão."""
    r = _get("t1", "LP")
    assert r["disponivel"] and r["tipo"] == "conteudo"
    assert r["atividades"] == [{"nivel": "turma", "nome": "Turma toda", "texto": "roda de leitura com a turma toda."}]
    assert r["questoes"] == [] and r["tem_pratica"] is False


def test_ano_de_prova_e_ano_sem_base_nao_tem_quinzena(turmas):
    assert _get("t5") == {"disponivel": False, "tipo": "prova"}
    assert _get("t7") == {"disponivel": False, "tipo": "leve"}
    assert _get("t4", "LP") == {"disponivel": False, "tipo": "leve"}


def test_rota_recusa_aluno_e_turma_alheia(turmas, monkeypatch):
    """P7: sem turmas da tela (conta de aluno) ou turma fora do alcance: 403."""
    with pytest.raises(HTTPException) as erro:
        _get("outra")
    assert erro.value.status_code == 403
    from deeptutor.edutrilha import papel

    monkeypatch.setattr(papel, "turmas_da_tela", lambda: None)
    for chamada in (
        lambda: _get("t4"),
        lambda: asyncio.run(api.abriu_o_conteudo(api.PedidoDaQuinzena(turma_id="t4", componente="MT"))),
        lambda: asyncio.run(api.caderno_da_quinzena(api.PedidoDaQuinzena(turma_id="t4", componente="MT"))),
    ):
        with pytest.raises(HTTPException) as erro:
            chamada()
        assert erro.value.status_code == 403
    assert turmas.gravados == []


def test_componente_desconhecido(turmas):
    with pytest.raises(HTTPException) as erro:
        _get("t4", "CI")
    assert erro.value.status_code == 400


def test_abrir_as_atividades_registra_conteudo(turmas):
    asyncio.run(api.abriu_o_conteudo(api.PedidoDaQuinzena(turma_id="t1", componente="LP")))
    assert turmas.gravados == [("conteudo", "t1")]
    with pytest.raises(HTTPException) as erro:
        asyncio.run(api.abriu_o_conteudo(api.PedidoDaQuinzena(turma_id="t5", componente="MT")))
    assert erro.value.status_code == 404


def test_caderno_da_quinzena(turmas, monkeypatch):
    from deeptutor.edutrilha.banco_questoes import cadernos, ferramenta

    monkeypatch.setattr(modelo, "indice_da_quinzena", lambda hoje, inicio: 0)
    monkeypatch.setattr(ferramenta, "_professor_id", lambda: "prof-1")
    criados = []

    def criar(pid, titulo, ids, turma_id=None):
        criados.append((pid, titulo, ids, turma_id))
        return "CAD-ABC123", [questoes.BANCO.pelo_id(i).questao for i in ids], []

    monkeypatch.setattr(cadernos, "criar", criar)
    r = asyncio.run(api.caderno_da_quinzena(api.PedidoDaQuinzena(turma_id="t4", componente="MT")))
    assert criados == [("prof-1", "Quinzena 1: Números até 10 000", ["T-4-MT-1", "T-4-MT-2"], "t4")]
    assert r["caderno_id"] == "CAD-ABC123" and r["ids"] == ["T-4-MT-1", "T-4-MT-2"]
    assert "Q1" in r["aluno"] and "Gabarito" not in r["aluno"]
    assert "Gabarito" in r["professor"]
    # Conteúdo (sem questões): nada a imprimir.
    with pytest.raises(HTTPException) as erro:
        asyncio.run(api.caderno_da_quinzena(api.PedidoDaQuinzena(turma_id="t1", componente="LP")))
    assert erro.value.status_code == 400


def test_linhas_do_contexto_trazem_a_quinzena_da_vez():
    """A quinzena da vez entra no contexto do parceiro (achado de 28/12: a busca na base não distingue as quinzenas)."""
    inicio, hoje = date(2026, 2, 2), date(2026, 3, 3)  # 29 dias: índice 2, quinzena 3
    [mt] = modelo.linhas_do_contexto("4º Ano A", ["MT"], inicio, hoje)
    q3 = modelo.carregar("mt-4ano")[2]
    assert "quinzena 3 de 20" in mt and q3["titulo"] in mt and "Habilidade: EF04MA03." in mt
    assert "Questões do banco: N4-MT-" in mt
    [lp] = modelo.linhas_do_contexto("1º ano", ["LP"], inicio, hoje)
    assert "Língua Portuguesa" in lp and "EF01LP10" in lp and "Questões" not in lp  # ano de conteúdo: sem questões
    assert len(modelo.linhas_do_contexto("7º ano", ["MT", "LP"], inicio, hoje)) == 2
    assert modelo.linhas_do_contexto("5º ano", ["MT"], inicio, hoje) == []  # ano de prova trabalha por estação
    assert modelo.linhas_do_contexto("3ª série", ["MT"], inicio, hoje) == []


def test_contexto_inclui_a_quinzena_e_falha_aberto(monkeypatch):
    from deeptutor.edutrilha.contexto import ligacao, turma as turma_mod
    from deeptutor.edutrilha.contexto.selecao import Selecao

    ficha = SimpleNamespace(turmas=(SimpleNamespace(turma_id="t4", ano_escolar="4º ano"),
                                    SimpleNamespace(turma_id="t9", ano_escolar="9º ano")))
    monkeypatch.setattr(turma_mod, "inicio_do_ano_letivo", lambda tid: date(2026, 2, 2))
    texto = ligacao._linhas_da_quinzena(ficha, Selecao(turma_id="t4", componente="MT"))
    assert texto.startswith("Sugestão da quinzena (Matemática") and "\n" not in texto
    assert ligacao._linhas_da_quinzena(ficha, Selecao(turma_id="t4")).count("Sugestão da quinzena") == 2
    assert ligacao._linhas_da_quinzena(ficha, Selecao(turma_id="t9", componente="MT")) == ""
    assert ligacao._linhas_da_quinzena(ficha, Selecao()) == ""

    def quebra(tid):
        raise RuntimeError("banco fora")
    monkeypatch.setattr(turma_mod, "inicio_do_ano_letivo", quebra)
    assert ligacao._linhas_da_quinzena(ficha, Selecao(turma_id="t4", componente="MT")) == ""
