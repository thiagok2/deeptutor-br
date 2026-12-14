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
