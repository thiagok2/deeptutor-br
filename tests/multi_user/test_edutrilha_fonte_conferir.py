"""Conferência da linha da fonte (specs/20261226-2359-fonte-em-todas-as-respostas, D2)."""

from deeptutor.edutrilha.fontes.conferir import conferir, mais_consultados

CORPO = "O aluno deve ter 75% de frequência (LDB, art. 24, VI).\n\nO que a escola faz agora:\n1. Registrar."
CONSULTA = ["BR-ldb.md", "ROTINA-faltas-do-aluno.md", "BR-ldb.md", "CASO-infrequencia-e-abandono.md", "BR-ldb.md",
            "ROTINA-faltas-do-aluno.md", "BR-eca.md"]


def test_mais_consultados_por_frequencia():
    assert mais_consultados(CONSULTA) == ["BR-ldb.md", "ROTINA-faltas-do-aluno.md", "CASO-infrequencia-e-abandono.md"]


def test_sem_consulta_nao_mexe():
    assert conferir(CORPO, []) == CORPO
    assert conferir(CORPO + "\n\nFonte: inventado.md", []) == CORPO + "\n\nFonte: inventado.md"


def test_sem_linha_acrescenta_os_mais_consultados():
    feito = conferir(CORPO, CONSULTA)
    assert feito.startswith(CORPO)
    assert feito.endswith("\n\nFonte: BR-ldb.md, ROTINA-faltas-do-aluno.md, CASO-infrequencia-e-abandono.md")


def test_linha_certa_fica_igual():
    texto = CORPO + "\n\nFonte: BR-ldb.md, BR-eca.md"
    assert conferir(texto, CONSULTA) == texto


def test_nome_inventado_sai():
    feito = conferir(CORPO + "\n\nFonte: BR-ldb.md, Lei-13796.md, BR-eca.md", CONSULTA)
    assert feito == CORPO + "\n\nFonte: BR-ldb.md, BR-eca.md"


def test_so_inventado_vira_os_consultados():
    feito = conferir(CORPO + "\n\nFonte: Lei-13796.md", CONSULTA)
    assert feito == CORPO + "\n\nFonte: BR-ldb.md, ROTINA-faltas-do-aluno.md, CASO-infrequencia-e-abandono.md"


def test_fonte_sem_md_ganha_os_arquivos_e_guarda_o_texto():
    feito = conferir(CORPO + "\n\nFonte: Censo Escolar", ["2704302-maceio-ficha.md"])
    assert feito == CORPO + "\n\nFonte: 2704302-maceio-ficha.md; Censo Escolar"


def test_corpo_nunca_muda():
    for texto in (CORPO, CORPO + "\n\nFonte: x.md", CORPO + "\n\n**Fonte:** BR-ldb.md, y.md"):
        assert conferir(texto, CONSULTA).startswith(CORPO)


def test_fonte_no_meio_de_texto_longo_nao_e_linha_final():
    texto = "Fonte: algo.md\n\nMuito texto depois, com parágrafos.\n\nE mais."
    assert conferir(texto, CONSULTA).startswith(texto)


def test_ate_a_fonte_para_antes_da_linha_da_fonte():
    from deeptutor.edutrilha.fontes.conferir import ate_a_fonte

    assert ate_a_fonte("Texto corrido sem quebra") == "Texto corrido sem quebra"
    assert ate_a_fonte("Linha um.\nFon") == "Linha um.\n"
    assert ate_a_fonte("Linha um.\n**") == "Linha um.\n"
    assert ate_a_fonte("Linha um.\n\nFonte: a.md") == "Linha um.\n"
    assert ate_a_fonte("Linha um.\n\n**Fonte:** a.md\n") == "Linha um.\n"
    assert ate_a_fonte("Linha um.\nFrase nova") == "Linha um.\nFrase nova"


def test_recusa_nao_ganha_fonte():
    recusa = "Isso foge do meu propósito: sou o parceiro de normas e regras da escola."
    assert conferir(recusa, CONSULTA) == recusa


def test_nome_de_base_sai_da_linha():
    assert conferir(CORPO + "\n\nFonte: BR-ldb.md, gestor-maceio, gestor-comum", CONSULTA) == CORPO + "\n\nFonte: BR-ldb.md"
    assert conferir(CORPO + "\n\nFonte: BR-ldb.md, comum.", CONSULTA) == CORPO + "\n\nFonte: BR-ldb.md"
    feito = conferir(CORPO + "\n\nFonte: normas-casos.md, normas-nacional.md", CONSULTA)
    assert feito.endswith("Fonte: BR-ldb.md, ROTINA-faltas-do-aluno.md, CASO-infrequencia-e-abandono.md")
    assert conferir(CORPO + "\n\nFonte: Censo Escolar, BR-ldb.md", CONSULTA) == CORPO + "\n\nFonte: Censo Escolar, BR-ldb.md"


def test_comentario_do_arquivo_inventado_sai_junto():
    feito = conferir(CORPO + "\n\nFonte: matematica-9ano.md (descritores do Saeb)", ["MAT9-02-habilidades-e-descritores.md"])
    assert feito == CORPO + "\n\nFonte: MAT9-02-habilidades-e-descritores.md"
