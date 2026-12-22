"""Busca automática do parceiro do gestor: nome da rede na consulta, salvo quando a pergunta cita outro município."""

from __future__ import annotations

from deeptutor.edutrilha.gestor.busca import CARACTERES_POR_BASE, ajuste_da_busca, consulta_da_busca


def test_parceiro_do_gestor_tem_ajuste_e_outro_parceiro_nao():
    aj = ajuste_da_busca("parceiro-do-gestor-palmeira-dos-indios")
    assert aj == {"rede": "Palmeira dos Índios", "caracteres_por_base": CARACTERES_POR_BASE}
    assert ajuste_da_busca("parceiro-qualquer") is None
    assert ajuste_da_busca("") is None


def test_pergunta_sem_municipio_ganha_o_nome_da_rede():
    aj = ajuste_da_busca("parceiro-do-gestor-palmeira-dos-indios")
    assert consulta_da_busca("Estamos no balanço do PME antigo. Por onde começar?", aj) == (
        "Palmeira dos Índios: Estamos no balanço do PME antigo. Por onde começar?"
    )


def test_pergunta_que_ja_cita_a_rede_ou_outro_municipio_fica_como_veio():
    aj = ajuste_da_busca("parceiro-do-gestor-murici")
    for p in ("Quanto Murici deixou de receber?", "Como está o Ideb de murici?",
              "Como Craíbas está em relação a nós?", "E a creche de pindoba?", "Compare com Maceio"):
        assert consulta_da_busca(p, aj) == p


def test_nome_que_e_palavra_comum_so_conta_com_maiuscula():
    aj = ajuste_da_busca("parceiro-do-gestor-maceio")
    assert consulta_da_busca("Qual o roteiro do novo plano?", aj) == "Maceió: Qual o roteiro do novo plano?"
    assert consulta_da_busca("E o Pilar, como está?", aj) == "E o Pilar, como está?"


def test_sem_ajuste_ou_pergunta_vazia_nao_muda_nada():
    assert consulta_da_busca("Por onde começar?", None) == "Por onde começar?"
    assert consulta_da_busca("  ", ajuste_da_busca("parceiro-do-gestor-murici")) == "  "


def test_estado_usa_rede_estadual():
    aj = ajuste_da_busca("parceiro-do-gestor-alagoas")
    assert consulta_da_busca("Qual o Ideb do ensino médio?", aj) == "rede estadual de Alagoas: Qual o Ideb do ensino médio?"
    assert consulta_da_busca("Como está Coruripe?", aj) == "Como está Coruripe?"


def test_outra_rede_citada_vem_com_o_resumo_da_ficha_dela():
    from deeptutor.edutrilha.gestor.busca import outras_redes_citadas, resumo_das_outras_redes

    aj = ajuste_da_busca("parceiro-do-gestor-palmeira-dos-indios")
    pergunta = "Como Craíbas está em relação a Palmeira dos Índios no Ideb?"
    assert outras_redes_citadas(pergunta, aj) == ["Craíbas"]
    resumo = resumo_das_outras_redes(pergunta, aj)
    assert resumo.startswith("## Craíbas (outra rede citada na pergunta)")
    assert "Craíbas, Ideb anos iniciais (2025):** 5,9" in resumo
    assert "Palmeira dos Índios:" not in resumo


def test_sem_outra_rede_nao_ha_resumo():
    from deeptutor.edutrilha.gestor.busca import outras_redes_citadas, resumo_das_outras_redes

    aj = ajuste_da_busca("parceiro-do-gestor-maceio")
    assert resumo_das_outras_redes("Quanto Maceió gasta por aluno?", aj) == ""
    assert outras_redes_citadas("Qual o roteiro do novo plano?", aj) == []
    assert outras_redes_citadas("Compare Arapiraca, Penedo, Coruripe e Pilar", aj) == ["Arapiraca", "Penedo", "Coruripe"]
    assert resumo_das_outras_redes("Compare com Arapiraca", None) == ""
