"""Conferência de números do parceiro do gestor (spec 20261222-2032-conferencia-de-numeros)."""

from __future__ import annotations

from decimal import Decimal

from deeptutor.edutrilha.conferencia.numeros import aviso, conferir, dono, extrair, instrucao
from deeptutor.edutrilha.conferencia.turno import ConferenciaDoTurno, ajuste_da_conferencia, redes_de_alagoas

R = redes_de_alagoas()

# Trechos no formato das fichas da base.
FICHA_CRAIBAS = """[2702355-craibas-ficha.md › Craíbas (AL): ficha da rede municipal › Craíbas: posição entre as redes]
- **Craíbas, Ideb anos iniciais (2025):** 5,9; 63º de 102; mediana 6,2. Fonte: Inep.
- **Craíbas, Ideb anos finais (2025):** 4,8; 61º de 101; mediana 5,0. Fonte: Inep.
- **Satuba, comparada com Craíbas** (3.600 alunos contados no VAAR; Craíbas tem 4.286): Ideb anos iniciais 6,7 (Craíbas: 5,9); Ideb anos finais 5,6 (Craíbas: 4,8)."""
FICHA_PALMEIRA = """### Palmeira dos Índios: posição entre as redes municipais de Alagoas
- **Palmeira dos Índios, Ideb anos iniciais (2025):** 6,1; 57º de 102; mediana 6,2.
- **Palmeira dos Índios, Ideb anos finais (2025):** 5,4; 27º de 101; mediana 5,0.
### Escola Municipal Exemplo (Palmeira dos Índios, Inep 27000000)
- **Infraestrutura (nota de 0 a 10):** básica 8,0, pedagógica 6,7, tecnologia 8,4."""
MACEIO = """[2704302-maceio-gastos-educacao.md › Maceió: gastos com educação › Gasto por aluno]
| Gasto por aluno declarado | R$ 13.082 | mediana dos municípios: R$ 13.677 | 60º de 102 |
- **Arapiraca, comparada com Maceió** (27.317 alunos): gasto com educação por aluno R$ 10.184 (Maceió: R$ 13.082).
## Alagoas: panorama das redes municipais
- **Gasto por aluno (2025):** mediana R$ 13.677; de R$ 9.832 a R$ 20.806 entre as redes."""


def test_extrai_so_numeros_conferiveis():
    texto = (
        "Em 2025, Maceió gastou R$ 13.082 (60º de 102), pela Lei 15.388/2026, art. 34, Meta 7 e metas 5, 10 e 13; "
        "no 5º ano, 85% e Ideb 6,1. Veja [a tela](https://edutrilha.com.br/observatorio/escola/27214214). "
        "3 escolas, 14.873 vagas, R$ 61,7 mi a R$ 78,6 milhões, +3,4 pontos, código 2705507.\nFonte: a-1234.md"
    )
    assert [n.bruto for n in extrair(texto)] == ["13.082", "60", "102", "85", "6,1", "14.873", "61,7", "78,6", "+3,4"]
    assert extrair("R$ 1,3 milhão")[0].valor == Decimal("1.3")


def test_dono_na_linha_da_ficha_e_na_resposta():
    linha = FICHA_CRAIBAS.splitlines()[3]
    assert dono(linha, linha.index("6,7"), R) == "Satuba"
    assert dono(linha, linha.index("5,9"), R) == "Craíbas"
    assert dono(linha, linha.index("4.286"), R) == "Craíbas"
    frase = "Nos anos iniciais, Craíbas tem 5,9, enquanto Palmeira dos Índios tem 6,1 (Palmeira: 57º)."
    assert dono(frase, frase.index("5,9"), R, prosa=True) == "Craíbas"
    assert dono(frase, frase.index("6,1"), R, prosa=True) == "Palmeira dos Índios"
    assert dono(frase, frase.index("57"), R, prosa=True) == "Palmeira dos Índios"


def test_pega_o_ideb_de_satuba_dito_como_de_craibas():
    """v5, ampla:14: 'Craíbas tem Ideb 6,7' (o 6,7 é de Satuba e de uma escola de Palmeira)."""
    resposta = "Craíbas está à frente: Craíbas tem Ideb 6,7, enquanto Palmeira dos Índios tem 6,1 (57º de 102)."
    r = conferir(resposta, FICHA_CRAIBAS + "\n" + FICHA_PALMEIRA, rede="Palmeira dos Índios", redes=R)
    assert [(s.bruto, s.motivo, s.redes) for s in r.sem_fonte] == [("6,7", "outra_rede", ("Craíbas",))]


def test_pega_o_gasto_de_maceio_dito_como_de_outra_rede():
    """v5, ampla:8: 'Major Isidoro gastou R$ 13.082' (é o gasto de Maceió)."""
    resposta = "Maceió gastou R$ 13.082 por aluno. Já a rede de Major Isidoro gastou R$ 13.082, igual a Maceió."
    r = conferir(resposta, MACEIO, rede="Maceió", redes=R)
    assert [(s.bruto, s.redes) for s in r.sem_fonte] == [("13.082", ("Major Isidoro",))]


def test_numero_que_nao_esta_no_material():
    r = conferir("Murici tem 91,4% na creche.", FICHA_PALMEIRA, rede="Murici", redes=R)
    assert [(s.bruto, s.motivo) for s in r.sem_fonte] == [("91,4", "nao_esta")]


def test_comparacoes_certas_passam():
    material = FICHA_CRAIBAS + "\n" + FICHA_PALMEIRA + "\n" + MACEIO
    respostas = [
        # dono da rede do parceiro com número de outra rede citada ("contra")
        ("Palmeira dos Índios", "Craíbas está atrás. Palmeira dos Índios fica à frente nos anos finais (5,4 contra 4,8)."),
        # diferença entre dois números aceitos
        ("Palmeira dos Índios", "Craíbas tem 5,9 e Palmeira dos Índios 6,1: a diferença é de 0,2 ponto."),
        # número do estado numa frase sobre a rede
        ("Maceió", "Maceió gasta R$ 13.082; há redes que gastam menos (a menor, R$ 9.832)."),
        ("Maceió", "Arapiraca gasta R$ 10.184 por aluno, menos que Maceió (R$ 13.082)."),
    ]
    for rede, resposta in respostas:
        assert conferir(resposta, material, rede=rede, redes=R).sem_fonte == [], resposta


def test_arredondamento_e_distancia_ate_100():
    material = "- **Murici, pré-escola:** 85,1% (2025). Escola Astolfo Lopes, média 297,9 em português."
    resposta = "Murici atende 85,1%, a 14,9 pontos da universalização. A escola tem média 298."
    assert conferir(resposta, material, rede="Murici", redes=R).sem_fonte == []


def test_soma_de_dois_numeros_da_resposta():
    material = "- **Palmeira dos Índios:** em 2025, R$ 4,2 mi; em 2026, R$ 6,4 mi."
    r = conferir("Palmeira dos Índios perdeu R$ 4,2 mi e R$ 6,4 mi: R$ 10,6 mi.", material, rede="Palmeira dos Índios", redes=R)
    assert r.sem_fonte == []


def test_instrucao_e_aviso_listam_cada_numero_uma_vez():
    resposta = "Craíbas tem Ideb 6,7. Craíbas tem 6,7 de novo."
    r = conferir(resposta, FICHA_CRAIBAS, rede="Palmeira dos Índios", redes=R)
    assert len(r.sem_fonte) == 1
    assert "6,7" in instrucao(r) and "Craíbas" in instrucao(r)
    assert aviso(r) == "Não achei na base: 6,7 (Craíbas). Confira antes de usar."


def _turno(modo: str, mensagens):
    class Ctx:
        metadata = {"conferir_numeros": {"rede": "Palmeira dos Índios", "modo": modo}}

    return ConferenciaDoTurno.comecar(Ctx(), mensagens, None, "chat", "responding")


def test_turno_corrigir_da_uma_segunda_chance_e_depois_avisa():
    mensagens = [{"role": "system", "content": FICHA_CRAIBAS}, {"role": "user", "content": "E Craíbas?"}]
    turno = _turno("corrigir", mensagens)
    assert turno.guarda_a_resposta
    errada = "Craíbas tem Ideb 6,7."
    instr = turno.instrucao_do_fim(errada)
    assert instr.startswith("Estes números")
    # o loop põe a resposta recusada e a instrução no histórico: nenhum dos dois vira material
    mensagens += [{"role": "assistant", "content": errada}, {"role": "user", "content": instr}]
    assert "6,7 (" not in turno.material().split("Craíbas tem 4.286")[0] and errada not in turno.material()
    assert turno.instrucao_do_fim(errada) == ""  # nunca uma terceira rodada
    assert turno.texto_final(errada) == errada + "\n\nNão achei na base: 6,7 (Craíbas). Confira antes de usar."


def test_turno_registrar_nao_muda_nada_e_resposta_certa_nao_ganha_aviso():
    mensagens = [{"role": "system", "content": FICHA_CRAIBAS}]
    registrar = _turno("registrar", mensagens)
    assert not registrar.guarda_a_resposta
    assert registrar.instrucao_do_fim("Craíbas tem Ideb 6,7.") == ""
    assert registrar.texto_final("x") is None
    corrigir = _turno("corrigir", mensagens)
    assert corrigir.instrucao_do_fim("Craíbas tem Ideb 5,9 (63º de 102).") == ""
    assert corrigir.texto_final("x") is None


def test_so_os_parceiros_da_lista(monkeypatch):
    monkeypatch.delenv("DEEPTUTOR_CONFERENCIA_MODO", raising=False)
    assert ajuste_da_conferencia("parceiro-do-gestor-murici", "Murici") == {"rede": "Murici", "modo": "corrigir"}
    assert ajuste_da_conferencia("parceiro-de-portugues", "x") is None
    monkeypatch.setenv("DEEPTUTOR_CONFERENCIA_MODO", "registrar")
    assert ajuste_da_conferencia("parceiro-do-gestor-alagoas", "rede estadual de Alagoas")["modo"] == "registrar"


def test_casos_da_rodada_c2_que_eram_falso_alarme():
    material = (
        "- **Marechal Deodoro, comparada com Palmeira dos Índios** (10.133 alunos contados no VAAR; Palmeira dos Índios "
        "tem 6.794): Ideb anos iniciais 6,5 (Palmeira dos Índios: 6,1).\n"
        "- **Craíbas, VAAR por aluno, 2025 e 2026:** R$ 877; 80º de 102.\n"
        "- **Craíbas, com quem aprender em VAAR por aluno** (Craíbas: R$ 877): Canapi está à frente, com R$ 2.227; "
        "Lagoa da Canoa está à frente, com R$ 2.162.\n"
        "- **Murici, com quem aprender em VAAR que deixou de entrar por aluno** (Murici: R$ 333): Atalaia está à frente."
    )
    casos = [
        ("Palmeira dos Índios", "- Marechal Deodoro: 10.133 alunos no VAAR, Ideb anos iniciais 6,5."),
        ("rede estadual de Alagoas", "Canapi (R$ 2.227) e Lagoa da Canoa (R$ 2.162) estão bem acima dos R$ 877 de Craíbas."),
        ("Murici", "Em VAAR que deixou de entrar (Murici: R$ 333), Atalaia está à frente."),
    ]
    for rede, resposta in casos:
        assert conferir(resposta, material, rede=rede, redes=R).sem_fonte == [], resposta


def test_numero_da_rede_numa_frase_que_so_cita_o_estado():
    material = "- **Murici, pré-escola:** 85,1% em 2025; 99,5% em 2023; 81º de 102."
    resposta = "O valor recuou desde 2023 (quando era 99,5%), e a rede está na 81ª posição entre as 102 de Alagoas."
    assert conferir(resposta, material, rede="Murici", redes=R).sem_fonte == []


def test_gasto_de_maceio_no_fundamental_dito_como_de_outra_rede():
    """c3, ampla:8: 'Major Isidoro gastou R$ 11.039' (é o gasto de Maceió no fundamental)."""
    material = "### Maceió: outros indicadores\n  - Gasto por aluno no fundamental (2025): R$ 11.039; mediana R$ 17.840."
    resposta = "Já Major Isidoro, uma rede menor, gastou R$ 11.039 por aluno no fundamental em 2025."
    r = conferir(resposta, material, rede="Maceió", redes=R)
    assert [(s.bruto, s.redes) for s in r.sem_fonte] == [("11.039", ("Major Isidoro",))]
