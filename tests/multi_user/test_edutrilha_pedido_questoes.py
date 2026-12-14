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


def test_reconhece_pedido_de_material_para_imprimir():
    assert pedido.e_pedido_de_questoes("Quero material de aula, pronto para impressão")
    assert pedido.e_pedido_de_questoes("Preciso de uma atividade para imprimir")
    assert not pedido.e_pedido_de_questoes("Explique o que é proporção")


def test_varias_formas_de_pedir_levam_ao_caderno():
    pedidos = [
        "Quero material de aula, pronto para impressão",
        "Tem uma folha para eles treinarem?",
        "Preciso de algo para reforçar D9 com a turma",
        "monta o mini-simulado",
        "uma atividade de revisão para amanhã",
        "gostaria de imprimir exercícios de frações",
        "Crie 5 questões com gabarito para os alunos",
        "pode me dar um caderno de treino?",
    ]
    for p in pedidos:
        assert pedido.e_pedido_de_questoes(p), p


def test_nao_confunde_com_outras_conversas():
    for m in [
        "Escolhi a estação Insuficiente. Dê as boas-vindas a este trabalho e entregue a Folha do aluno quando eu escolher",
        "Explique o que é porcentagem",
        "pode gravar o registro",
        "como imprimir a folha?",
        "oi, tudo bem?",
    ]:
        assert not pedido.e_pedido_de_questoes(m), m


def test_roteador_palavras_primeiro_modelo_so_no_resto(monkeypatch):
    chamadas = []
    monkeypatch.setattr(pedido, "_pergunta_ao_modelo", lambda m: chamadas.append(m) or pedido.PLANO)
    assert pedido.rotear("Quero material de aula") == pedido.MATERIAL
    assert pedido.rotear("pode gravar o registro") == pedido.REGISTRO
    assert pedido.rotear("Explique o que é o descritor D9") == pedido.BASE
    assert pedido.rotear("explique frações e monte exercícios para imprimir") == pedido.MATERIAL
    assert pedido.rotear("como imprimir a folha?") == pedido.OUTRO
    assert pedido.rotear("Dê as boas-vindas a este trabalho") == pedido.OUTRO
    assert pedido.rotear("oi") == pedido.OUTRO
    assert not chamadas  # nada disso precisou do modelo
    assert pedido.rotear("o que eu levo na sala de manhã cedo?") == pedido.PLANO
    assert len(chamadas) == 1


def test_rotulo_fora_da_lista_vira_outro_e_falha_nao_derruba(monkeypatch):
    import deeptutor.services.llm as llm

    async def fala(*a, **k):
        return "Claro! Aqui vai uma resposta longa"

    monkeypatch.setattr(llm, "complete", fala)
    assert pedido._pergunta_ao_modelo("algo para amanhã, pode ser?") == pedido.OUTRO

    async def quebra(*a, **k):
        raise RuntimeError("fora do ar")

    monkeypatch.setattr(llm, "complete", quebra)
    assert pedido._pergunta_ao_modelo("algo para amanhã com a turma, pode ser?") == pedido.OUTRO


def test_dica_nunca_altera_a_mensagem():
    assert "base de conhecimento" in pedido.dica_de_rota(pedido.BASE)
    assert pedido.dica_de_rota(pedido.OUTRO) == ""
    assert pedido.dica_de_rota(pedido.MATERIAL) == ""  # material tem o caderno, não dica


def test_garante_questoes_com_figura_na_faixa(monkeypatch):
    from deeptutor.edutrilha.banco_questoes import repositorio
    from deeptutor.edutrilha.banco_questoes.modelo import Questao

    def q(i, fig=None):
        return Questao(id=i, origem="EDUTRILHA", semente_id=i, item_edutrilha_id=None, componente="MT", ano_avaliado="9º ano",
                       descritor_codigo="D1", nivel=1, bloom="LEMBRAR", texto_base=None, enunciado=f"e{i}", alternativas=["a", "b"],
                       gabarito="A", nota_pedagogica=None, figura_svg=fig, figura_descricao=None, situacao_revisao="IA", portao=None)

    monkeypatch.setattr(repositorio, "candidatas", lambda **k: [q("F1", "<svg/>"), q("F2", "<svg/>"), q("F3", "<svg/>")])
    sem = [q(f"S{i}") for i in range(10)]
    saida = pedido._garantir_figuras(sem, "MT", "9º ano", ["D1"], 0, 1, 10)
    assert len(saida) == 10
    assert sum(1 for x in saida if x.figura_svg) == 2  # cota de 10 itens: 2
    assert len({x.id for x in saida}) == 10
