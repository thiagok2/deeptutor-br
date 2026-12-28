"""Spec 20261228-1400 (cobertura de questões), tarefa 2: relatório de cobertura (P1, P2, P4, P6)."""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys

from deeptutor.edutrilha.banco_questoes import cobertura
from deeptutor.edutrilha.banco_questoes.modelo import Questao

RAIZ = Path(__file__).resolve().parents[2]


def _q(id_: str, enunciado: str, descritor: str = "D3", nivel: int = 4, semente: str | None = None,
       origem: str = "EDUTRILHA", ano: str = "9º ano") -> Questao:
    return Questao(id=id_, origem=origem, semente_id=semente, componente="MT", ano_avaliado=ano,
                   descritor_codigo=descritor, nivel=nivel, enunciado=enunciado,
                   alternativas=["10", "20", "30", "40"], gabarito="A")


A = "Um triângulo tem dois lados de 5 cm e um de 8 cm. Como ele se classifica quanto aos lados?"
B = "Uma praça tem forma de trapézio com bases de 12 m e 8 m e altura de 5 m. Qual é a área dela?"
C = "Ana comprou 3 cadernos a R$ 12,00 cada e pagou com uma nota de R$ 50,00. Quanto recebeu de troco?"


def test_sementes_repetidas_contam_uma_vez():  # P1
    qs = [_q("MT9-2F1FD3", A), _q("MT9-1B90C8", A), _q("P-MT9-15", A + " "), _q("MT9-0001", B)]
    grupos = cobertura.agrupar(qs)
    assert len(grupos) == 2
    assert sorted(len(g) for g in grupos) == [1, 3]


def test_variante_conta_conforme_a_regra():
    qs = [_q("MT9-0001", A), _q("T-MT9-0001-1", C, semente="MT9-0001", origem="TUTOR_VARIANTE"),
          _q("T-MT9-0001-2", B, semente="MT9-0001", nivel=5, origem="TUTOR_VARIANTE")]
    assert len(cobertura.agrupar(qs)) == 3  # variante aprovada conta (decisão de 28/12)
    assert len(cobertura.agrupar(qs, variante_com_semente=True)) == 2


def test_todo_descritor_da_base_aparece_mesmo_sem_questao():  # P1, P2
    base = cobertura.descritores_da_base("MT", "9º ano")
    assert len(base) == 37 and "D3" in base and "D35" in base
    linhas, fora = cobertura.relatorio("MT", "9º ano", [_q("X1", A), _q("X2", A), _q("X3", B, descritor="D99")], mapa={})
    assert [ln.codigo for ln in linhas] == list(base)
    d3 = next(ln for ln in linhas if ln.codigo == "D3")
    assert (d3.total, d3.distintas, d3.faltam) == (2, 1, 7)
    assert all(ln.distintas <= ln.total for ln in linhas)
    assert next(ln for ln in linhas if ln.codigo == "D35").faltam == 8
    assert fora == ["D99"]


def test_bases_dos_anos_de_prova_e_leves():
    assert len(cobertura.descritores_da_base("MT", "5º ano")) == 28
    assert len(cobertura.descritores_da_base("LP", "5º ano")) == 15
    assert len(cobertura.descritores_da_base("LP", "9º ano")) == 21
    for n in cobertura.ANOS_LEVES:
        for comp in ("MT", "LP"):
            assert cobertura.descritores_da_base(comp, f"{n}º ano")
            assert cobertura.habilidades_das_quinzenas(comp, f"{n}º ano")


def test_niveis_alvo_segue_a_regra_do_d2():
    assert cobertura.niveis_alvo([4, 5, 6, 7], 5) == [4, 4, 5, 5, 5, 6, 6, 7]
    largo = cobertura.niveis_alvo(range(1, 11), 6)
    assert len(largo) == 8 and largo[0] == 1 and largo[-1] == 10 and 6 in largo and len(set(largo)) == 8
    assert cobertura.niveis_alvo([3], None) == [3] * 8
    assert cobertura.niveis_alvo([], None) == []


def test_meta_e_faltas_por_nivel():
    mapa = {"D3": {"niveis": [4, 5, 6, 7], "comum": 5}}
    qs = [_q("X1", A, nivel=4), _q("X2", B, nivel=4), _q("X3", C, nivel=6)]
    linhas, _ = cobertura.relatorio("MT", "9º ano", qs, mapa=mapa)
    d3 = next(ln for ln in linhas if ln.codigo == "D3")
    assert d3.faltam_niveis == {5: 3, 6: 1, 7: 1} and d3.faltam == 5


def test_meta_dos_anos_leves():
    quinzena = cobertura.habilidades_das_quinzenas("MT", "4º ano")[0]
    linhas, _ = cobertura.relatorio("MT", "4º ano", [], mapa={})
    ln = next(x for x in linhas if x.codigo == quinzena)
    assert ln.na_quinzena and ln.meta == 8 and ln.faltam_niveis == {1: 2, 2: 2, 3: 2}
    demais = [x for x in linhas if not x.na_quinzena]
    assert all(x.meta == 5 for x in demais)


def test_script_recusa_banco_nao_local_e_nao_usa_ia():  # P4, P6
    texto = (RAIZ / "scripts/cobertura_questoes.py").read_text(encoding="utf-8")
    assert "exigir_banco_local()" in texto
    codigo = (
        "import sys\n"
        "import deeptutor.edutrilha.banco_questoes.cobertura\n"
        "assert not [m for m in sys.modules if m.startswith('deeptutor.services.llm')], 'importou o cliente de IA'\n"
    )
    r = subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    env = {"PATH": "/usr/bin:/bin", "EDUTRILHA_DATABASE_URL": "postgresql://u:s@banco.prod.exemplo:5432/e"}
    r = subprocess.run([sys.executable, "scripts/cobertura_questoes.py", "--todos"], cwd=RAIZ, capture_output=True,
                       text=True, env=env)
    assert r.returncode != 0 and "não local" in r.stderr


def test_mapa_de_niveis_cobre_a_base_dos_anos_de_prova():  # tarefa 3
    for comp in ("MT", "LP"):
        for ano in ("5º ano", "9º ano"):
            mapa = cobertura.niveis_do_mapa(comp, ano)
            assert set(mapa) == set(cobertura.descritores_da_base(comp, ano)), (comp, ano)
            for d, info in mapa.items():
                assert info["niveis"] == sorted(info["niveis"]) and info["comum"] in info["niveis"], (comp, ano, d)
