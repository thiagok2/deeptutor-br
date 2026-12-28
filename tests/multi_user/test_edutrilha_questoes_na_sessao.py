"""Spec 20261227-1700, D8: questões escritas e avaliadas na sessão, sem API (P6, P8, P9)."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

from deeptutor.edutrilha.banco_questoes import sessao
from deeptutor.edutrilha.banco_questoes.modelo import Questao

RAIZ = Path(__file__).resolve().parents[2]
SEMENTE = Questao(id="MT5-0001", origem="EDUTRILHA", componente="MT", ano_avaliado="5º ano", descritor_codigo="D17",
                  nivel=3, bloom="APLICAR", enunciado="Quanto é 125 + 348?", alternativas=["373", "463", "473", "483"],
                  gabarito="C")


def _variante(chave: str, enunciado: str, gabarito: str = "B", **extra) -> dict:
    return {"chave": chave, "semente": "MT5-0001", "enunciado": enunciado,
            "alternativas": ["412", "521", "531", "611"], "gabarito": gabarito, "nota_pedagogica": "Some com troca.",
            **extra}


OK_JUIZ = {"mesmo_descritor": True, "mesmo_nivel": True, "mesmo_bloom": True, "dificuldade_parecida": True,
           "distratores_ok": True, "adequado_5ano": True}


def _lote(tmp_path: Path, vs: list[dict], resolucao: dict | None = None, juiz: dict | None = None) -> Path:
    (tmp_path / "variantes.json").write_text(json.dumps(vs, ensure_ascii=False), encoding="utf-8")
    if resolucao is not None:
        (tmp_path / "resolucao.json").write_text(json.dumps(resolucao), encoding="utf-8")
    if juiz is not None:
        (tmp_path / "juiz.json").write_text(json.dumps(juiz), encoding="utf-8")
    return tmp_path


def _avaliar(pasta: Path, existentes: list[Questao] | None = None):
    return sessao.avaliar(pasta, lambda i: SEMENTE if i == SEMENTE.id else None, lambda i: list(existentes or []),
                          renderizar=False)


def test_cego_nao_leva_gabarito_nem_nota(tmp_path):  # P9
    pasta = _lote(tmp_path, [_variante("a", "Uma escola tinha 274 livros e ganhou 257. Quantos tem agora?")])
    assert sessao.gerar_cego(pasta) == 1
    cego = json.loads((pasta / "cego.json").read_text(encoding="utf-8"))
    assert set(cego[0]) == {"chave", "enunciado", "alternativas"}
    assert "gabarito" not in (pasta / "cego.json").read_text(encoding="utf-8")


def test_so_grava_com_resolucao_concordante_e_juiz_aprovando(tmp_path):  # P8
    vs = [
        _variante("ok", "Uma escola tinha 274 livros e ganhou 257. Quantos livros tem agora?"),
        _variante("errou", "Na feira, Ana vendeu 263 laranjas pela manhã e 258 à tarde. Quantas vendeu?"),
        _variante("ambigua", "Um ônibus levou 189 pessoas na ida e 342 na volta. Quantas pessoas no total?"),
        _variante("juiz", "Rafa juntou 305 figurinhas e ganhou mais 226 do irmão. Com quantas ficou?"),
        _variante("sem", "Um sítio colheu 411 mangas e depois mais 120 mangas maduras. Quantas mangas colheu?"),
    ]
    resolucao = {
        "ok": {"resposta": "B", "ambiguo": False, "outras_corretas": []},
        "errou": {"resposta": "C", "ambiguo": False, "outras_corretas": []},
        "ambigua": {"resposta": "B", "ambiguo": True, "outras_corretas": ["C"]},
        "juiz": {"resposta": "B", "ambiguo": False, "outras_corretas": []},
    }
    juiz = {"ok": OK_JUIZ, "errou": OK_JUIZ, "ambigua": OK_JUIZ, "juiz": {**OK_JUIZ, "adequado_5ano": False}}
    aprovadas, rel = _avaliar(_lote(tmp_path, vs, resolucao, juiz))
    assert [q.id for q in aprovadas] == ["T-MT5-0001-1"]
    q = aprovadas[0]
    assert (q.origem, q.semente_id, q.descritor_codigo, q.nivel, q.ano_avaliado) == ("TUTOR_VARIANTE", "MT5-0001", "D17", 3, "5º ano")
    assert q.portao["modo"] == "sessao"
    assert rel.reprovadas["errou"].startswith("gabarito não confere")
    assert rel.reprovadas["ambigua"].startswith("ambíguo")
    assert rel.reprovadas["juiz"].startswith("juiz: adequado_5ano")
    assert rel.reprovadas["sem"] == "sem resolução cega"


def test_numeracao_continua_depois_das_existentes_e_barra_copia(tmp_path):
    existente = Questao(id="T-MT5-0001-1", origem="TUTOR_VARIANTE", componente="MT", ano_avaliado="5º ano",
                        descritor_codigo="D17", enunciado="Uma escola tinha 274 livros e ganhou 257. Quantos tem?",
                        alternativas=["412", "521", "531", "611"], gabarito="B")
    vs = [_variante("nova", "No mercadinho, Bia gastou 156 reais e depois 375 reais. Quanto gastou ao todo?"),
          _variante("copia", "Uma escola tinha 274 livros e ganhou 257. Quantos tem?")]
    r = {k: {"resposta": "B", "ambiguo": False, "outras_corretas": []} for k in ("nova", "copia")}
    aprovadas, rel = _avaliar(_lote(tmp_path, vs, r, {"nova": OK_JUIZ, "copia": OK_JUIZ}), [existente])
    assert [q.id for q in aprovadas] == ["T-MT5-0001-2"]
    assert rel.reprovadas["copia"] == "cópia de variante aceita"


def test_questao_nova_sem_semente_usa_o_id_escrito(tmp_path):
    v = {"chave": "n1", "id": "N4-MT-001", "componente": "MT", "ano_avaliado": "4º ano", "descritor_codigo": "EF04MA07",
         "nivel": 1, "bloom": "APLICAR", "enunciado": "Quanto é 24 dividido por 4?", "alternativas": ["4", "5", "6", "8"],
         "gabarito": "C"}
    juiz = {k: True for k in ("mesmo_descritor", "mesmo_nivel", "mesmo_bloom", "distratores_ok", "adequado_4ano")}
    aprovadas, rel = _avaliar(_lote(tmp_path, [v], {"n1": {"resposta": "C"}}, {"n1": juiz}))
    assert [(q.id, q.origem, q.semente_id) for q in aprovadas] == [("N4-MT-001", "TUTOR_NOVO", None)], rel.texto()


def test_carga_e_lote_cego_nao_importam_o_cliente_de_ia():  # P6
    codigo = (
        "import sys, runpy\n"
        "import deeptutor.edutrilha.banco_questoes.sessao\n"
        "assert not [m for m in sys.modules if m.startswith('deeptutor.services.llm')], 'importou o cliente de IA'\n"
    )
    r = subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    for script in ("scripts/lote_cego.py", "scripts/carregar_questoes.py"):
        texto = (RAIZ / script).read_text(encoding="utf-8")
        assert "services.llm" not in texto and "factory" not in texto


# Spec 20261228-1400 (cobertura de questões), tarefa 1.

def _nova(chave: str, qid: str, enunciado: str, **extra) -> dict:
    return {"chave": chave, "id": qid, "componente": "MT", "ano_avaliado": "9º ano", "descritor_codigo": "D3",
            "nivel": 4, "bloom": "ENTENDER", "enunciado": enunciado,
            "alternativas": ["Isósceles", "Escaleno", "Equilátero", "Retângulo"], "gabarito": "A", **extra}


JUIZ_NOVA = {k: True for k in ("mesmo_descritor", "mesmo_nivel", "mesmo_bloom", "distratores_ok", "adequado_9ano")}
NO_BANCO = Questao(id="MT9-0042", origem="EDUTRILHA", componente="MT", ano_avaliado="9º ano", descritor_codigo="D3",
                   nivel=4, enunciado="Um triângulo tem dois lados de 5 cm e um de 8 cm. Como ele se classifica?",
                   alternativas=["Isósceles", "Escaleno", "Equilátero", "Retângulo"], gabarito="A",
                   figura_svg="<svg xmlns='http://www.w3.org/2000/svg'/>")


def _avaliar_nova(pasta: Path, banco: list[Questao]):
    pedidos: list[tuple] = []

    def do_descritor(c, a, d):
        pedidos.append((c, a, d))
        return [q for q in banco if (q.componente, q.ano_avaliado, q.descritor_codigo) == (c, a, d)]

    r = sessao.avaliar(pasta, lambda i: None, lambda i: [], renderizar=False, questoes_do_descritor=do_descritor)
    return (*r, pedidos)


def test_questao_nova_parecida_com_uma_do_banco_e_reprovada(tmp_path):  # P3
    vs = [_nova("copia", "N9-MT-001", "Um triângulo tem dois lados de 5 cm e um de 8 cm. Como ele se classifica?"),
          _nova("nova", "N9-MT-002", "Num terreno triangular, as cercas medem 7 m, 7 m e 7 m. Que tipo de triângulo é?",
                alternativas=["Equilátero", "Escaleno", "Retângulo", "Obtusângulo"])]
    r = {k: {"resposta": "A", "ambiguo": False, "outras_corretas": []} for k in ("copia", "nova")}
    aprovadas, rel, pedidos = _avaliar_nova(_lote(tmp_path, vs, r, {"copia": JUIZ_NOVA, "nova": JUIZ_NOVA}), [NO_BANCO])
    assert [q.id for q in aprovadas] == ["N9-MT-002"], rel.texto()
    assert rel.reprovadas["copia"].startswith("cópia")
    assert pedidos == [("MT", "9º ano", "D3")]  # uma consulta por descritor, não por questão


def test_questao_nova_com_id_que_ja_existe_no_banco_e_reprovada(tmp_path):
    existente = Questao(id="N9-MT-001", origem="TUTOR_NOVO", componente="MT", ano_avaliado="9º ano",
                        descritor_codigo="D3", enunciado="Qual triângulo tem os três lados diferentes?",
                        alternativas=["Escaleno", "Isósceles", "Equilátero", "Retângulo"], gabarito="A")
    vs = [_nova("n", "N9-MT-001", "Num terreno triangular, as cercas medem 7 m, 7 m e 7 m. Que tipo de triângulo é?",
                alternativas=["Equilátero", "Escaleno", "Retângulo", "Obtusângulo"])]
    aprovadas, rel, _ = _avaliar_nova(_lote(tmp_path, vs, {"n": {"resposta": "A"}}, {"n": JUIZ_NOVA}), [existente])
    assert aprovadas == [] and rel.reprovadas["n"] == "id já existe no banco"


def test_banco_nao_local_e_recusado(monkeypatch):  # P4
    import pytest

    from deeptutor.edutrilha.banco_questoes import repositorio

    monkeypatch.setattr(repositorio.fonte, "conexao", lambda: "postgresql://u:s@banco.prod.exemplo:5432/edutrilha")
    with pytest.raises(RuntimeError, match="não local"):
        repositorio.exigir_banco_local()
    monkeypatch.setattr(repositorio.fonte, "conexao", lambda: "postgresql://u:s@localhost:5432/edutrilha")
    repositorio.exigir_banco_local()
    monkeypatch.setattr(repositorio.fonte, "conexao", lambda: {"host": "edutrilha-db", "user": "u", "dbname": "e"})
    with pytest.raises(RuntimeError):
        repositorio.exigir_banco_local()
    monkeypatch.setenv("EDUTRILHA_HOSTS_LOCAIS", "edutrilha-db")
    repositorio.exigir_banco_local()


def test_carga_nunca_altera_figura_de_questao_existente():  # P5
    from deeptutor.edutrilha.banco_questoes import repositorio

    assert "on conflict do nothing" in repositorio._INSERT
    for arquivo in ("deeptutor/edutrilha/banco_questoes/repositorio.py", "deeptutor/edutrilha/banco_questoes/sessao.py",
                    "scripts/carregar_questoes.py"):
        texto = (RAIZ / arquivo).read_text(encoding="utf-8").lower()
        assert "figura_svg =" not in texto and "set figura_svg" not in texto, arquivo
