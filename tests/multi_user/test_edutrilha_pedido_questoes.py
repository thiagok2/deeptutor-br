from types import SimpleNamespace as Q

from deeptutor.edutrilha.banco_questoes import pedido


def test_reconhece_pedido_de_questoes():
    assert pedido.e_pedido_de_questoes("produza exercicios que eu possa imprimir e fazer uma avaliacao")
    assert pedido.e_pedido_de_questoes("Monte um simulado de 12 questões")
    assert not pedido.e_pedido_de_questoes("o que significa o descritor D13?")
    assert not pedido.e_pedido_de_questoes("")


def test_quantidade():
    assert pedido.quantidade_pedida("faça 8 questões") == 8
    assert pedido.quantidade_pedida("faça exercícios") == pedido.PADRAO
    assert pedido.quantidade_pedida("crie 99 questões") == pedido.MAXIMO


def test_distribuir_reveza_descritores_e_evita_repetidas():
    def q(i, d, sem, enun):
        return Q(id=i, descritor_codigo=d, semente_id=sem, enunciado=enun)

    cands = [q("1", "D1", "s1", "a"), q("2", "D1", "s1", "b"), q("3", "D1", "s2", "a"), q("4", "D9", "s3", "c")]
    ids = [x.id for x in pedido._distribuir(cands, ["D1", "D9"], 3)]
    assert ids == ["1", "4"]  # 2 é da mesma semente, 3 tem enunciado repetido


def test_folhas_do_banco_refaz_as_folhas_pelos_ids(monkeypatch):
    import asyncio

    from deeptutor.edutrilha.banco_questoes import repositorio
    from deeptutor.edutrilha.banco_questoes.modelo import Questao
    from deeptutor.edutrilha.contexto import api

    q = Questao(
        id="MT9-AAAAAA", origem="IA", componente="MT", ano_avaliado="9º ano", descritor_codigo="D1", nivel=2, bloom="APLICAR",
        enunciado="Quanto é 2+2?", alternativas={"A": "3", "B": "4", "C": "5", "D": "6"}, gabarito="B", nota_pedagogica="Soma simples.",
    )
    monkeypatch.setattr(repositorio, "por_ids", lambda ids: [q] if "MT9-AAAAAA" in ids else [])
    r = asyncio.run(api.folhas_do_banco(ids="MT9-AAAAAA,MT9-NAOEXISTE,../x", titulo="Prova"))
    assert r["disponivel"] and r["pedidos"] == 2 and r["encontrados"] == 1  # id inválido nem é pedido
    assert "[MT9-AAAAAA]" in r["aluno"] and "Nome:" not in r["aluno"]
    assert "D1 · nível 2 · APLICAR" in r["professor"] and "Soma simples." in r["professor"]
    assert asyncio.run(api.folhas_do_banco(ids="MT9-NAOEXISTE", titulo="x")) == {"disponivel": False}


def test_folhas_do_banco_banco_fora_do_ar_nao_quebra(monkeypatch):
    import asyncio

    from deeptutor.edutrilha.banco_questoes import repositorio
    from deeptutor.edutrilha.contexto import api

    def cair(ids):
        raise RuntimeError("sem banco")

    monkeypatch.setattr(repositorio, "por_ids", cair)
    assert asyncio.run(api.folhas_do_banco(ids="MT9-AAAAAA", titulo="x")) == {"disponivel": False}
