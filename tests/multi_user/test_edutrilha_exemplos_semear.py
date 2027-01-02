"""Spec 20270101-0050: semeador e conversas, numa pasta de dados temporária (D3, D7). Sem IA."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
import json
from pathlib import Path

import pytest

from deeptutor.edutrilha.exemplos import pacote, semear
from deeptutor.edutrilha.papel import GESTOR_REDE, DOCENTE, Papel

GESTOR = "u_gestor_maceio"
OUTRO_GESTOR = "u_gestor_arapiraca"
PROFESSOR = "u_professor"


@dataclass(frozen=True)
class _Rede:
    codigo_ibge: str
    esfera: str = "MUNICIPAL"


_PAPEIS = {
    GESTOR: (GESTOR_REDE, [_Rede("2704302")]),
    OUTRO_GESTOR: (GESTOR_REDE, [_Rede("2700300")]),
    PROFESSOR: (DOCENTE, [_Rede("2704302")]),
}


def _papel(conta: str) -> Papel:
    return Papel(_PAPEIS[conta][0], conta)


def _redes(papel: Papel):
    return _PAPEIS[papel.conta][1]


_REGISTROS = [{"id": "admin", "role": "admin"}, *({"id": c, "role": "user"} for c in _PAPEIS)]


@pytest.fixture
def cenario(tmp_path: Path) -> pacote.Cenario:
    base = tmp_path / "exemplos" / "teste"
    (base / "materiais").mkdir(parents=True)
    (base / "minuta").mkdir()
    (base / "materiais" / "a.md").write_text("# Material A\n\nTexto do material A.\n", encoding="utf-8")
    (base / "materiais" / "b.md").write_text("# Material B\n\nTexto do material B.\n", encoding="utf-8")
    (base / "minuta" / "principal.md").write_text("# Principal\n\nÍndice.\n\nFontes: A.\n", encoding="utf-8")
    (base / "minuta" / "filha.md").write_text("# Filha\n\nMeta 5: texto.\n\nFontes: B.\n", encoding="utf-8")
    (base / "cenario.yaml").write_text(
        """
cenario: teste
versao: 1
rede_ibge: "2704302"
colecao: {titulo: "Coleção de teste", descricao: "Descrição", cor: blue}
materiais:
  - {chave: a, titulo: "Material A", arquivo: a.md}
  - {chave: b, titulo: "Lei 1/2026: Material B", arquivo: b.md}
paginas:
  - {chave: principal, titulo: "Principal", fixar: true}
  - {chave: filha, titulo: "Filha", pai: principal}
perguntas:
  - {chave: p1, lugar: colecao, material: b, pergunta: "Qual o prazo?"}
  - {chave: p2, lugar: pagina, pagina: filha, trecho: "Meta 5", pergunta: "O que falta?"}
""",
        encoding="utf-8",
    )
    blocos = {
        "filha": [
            {"id": "b-titulo", "type": "heading", "props": {"level": 1}, "content": [{"type": "text", "text": "Filha", "styles": {}}], "children": []},
            {"id": "b-meta5", "type": "paragraph", "props": {}, "content": [{"type": "text", "text": "Meta 5: texto.", "styles": {}}], "children": []},
        ]
    }
    (base / "minuta-blocos.json").write_text(json.dumps(blocos), encoding="utf-8")
    conversas = [
        {
            "chave": "p1",
            "titulo": "Prazo do PME",
            "lugar": {"tipo": "colecao", "material": "b"},
            "preferencias": {"reading_workspace_id": "{{colecao}}", "reading_material_id": "{{material:b}}"},
            "mensagens": [
                {"role": "user", "content": "Qual o prazo?", "capability": "immersive_reading"},
                {"role": "assistant", "content": "Até julho de 2027 (Lei 15.388/2026).", "capability": "immersive_reading", "metadata": {"sessao": "{{sessao}}"}},
            ],
        },
        {
            "chave": "p2",
            "titulo": "O que falta na meta 5",
            "lugar": {"tipo": "pagina", "pagina": "filha", "bloco": "b-meta5", "trecho": "Meta 5"},
            "preferencias": {"note_document_id": "{{pagina:filha}}"},
            "mensagens": [
                {"role": "user", "content": "O que falta?"},
                {"role": "assistant", "content": "Faltam os dados de matrícula (Censo Escolar)."},
            ],
        },
    ]
    (base / "conversas.json").write_text(json.dumps(conversas, ensure_ascii=False), encoding="utf-8")
    return pacote.carregar("teste", tmp_path / "exemplos")


def _contas(cen):
    return semear.contas_do_cenario(cen, registros=_REGISTROS, papel_de=_papel, redes_de=_redes)


def _rodar(cen, conta, **kw):
    return asyncio.run(semear.semear_conta(cen, conta, **kw))


def _no_contexto(conta, funcao):
    from deeptutor.multi_user.paths import user_context

    with user_context(semear._usuario(conta), prepare_paths=True):
        return funcao()


def test_so_o_gestor_da_rede_do_cenario_recebe(mu_isolated_root, cenario):
    assert [c.id for c in _contas(cenario)] == [GESTOR]


def test_sem_aplicar_nada_muda(mu_isolated_root, cenario):
    resultado = _rodar(cenario, GESTOR, aplicar=False)
    assert resultado.colecao == "criar"
    assert resultado.materiais == ["a", "b"]
    assert resultado.paginas == ["principal", "filha"]
    assert resultado.conversas == ["p1", "p2"]
    assert _no_contexto(GESTOR, semear.ler_registro) == {}
    catalogo = _no_contexto(GESTOR, lambda: semear._lojas()[0].list_workspaces())
    assert catalogo == []


def test_aplicar_cria_tudo_e_registra(mu_isolated_root, cenario):
    resultado = _rodar(cenario, GESTOR, aplicar=True)
    assert resultado.colecao == "criada" and resultado.avisos == []

    def conferir():
        from deeptutor.notes.threads import list_threads
        from deeptutor.services.session import get_session_store

        registro = semear.ler_registro()["teste"]
        catalogo, _, escrita = semear._lojas()
        colecao = catalogo.get_workspace(registro["colecao"])
        assert colecao.title == "Coleção de teste"
        assert [t.material.material_id for t in colecao.tabs] == [registro["materiais"]["a"], registro["materiais"]["b"]]
        assert [t.material.title for t in colecao.tabs] == ["Material A", "Lei 1/2026: Material B"]
        principal = escrita.load_document(registro["paginas"]["principal"])
        filha = escrita.load_document(registro["paginas"]["filha"])
        assert principal.pinned and principal.blocks is None  # sem blocos exportados: markdown
        assert filha.parent_id == principal.id and filha.blocks[1]["id"] == "b-meta5"
        sessoes = catalogo.list_sessions(colecao.workspace_id)
        assert [s.session_id for s in sessoes] == [registro["conversas"]["p1"]]
        assert sessoes[0].active_material_id == registro["materiais"]["b"]
        fios = list_threads(escrita, filha.id)
        assert fios[0]["session_id"] == registro["conversas"]["p2"] and fios[0]["block_id"] == "b-meta5"
        loja = get_session_store()
        sessao = asyncio.run(loja.get_session(registro["conversas"]["p1"]))
        assert sessao["preferences"]["reading_workspace_id"] == colecao.workspace_id
        mensagens = asyncio.run(loja.get_messages(registro["conversas"]["p1"]))
        assert [m["role"] for m in mensagens] == ["user", "assistant"]
        assert mensagens[1]["metadata"]["sessao"] == registro["conversas"]["p1"]
        assert "{{" not in json.dumps(mensagens)

    _no_contexto(GESTOR, conferir)


def test_admin_recebe_na_propria_pasta_so_quando_pedido(mu_isolated_root, cenario, monkeypatch):
    from deeptutor.multi_user.paths import LOCAL_ADMIN_ID, admin_scope

    monkeypatch.setattr(pacote, "carregar", lambda nome: cenario)
    for _ in range(2):  # a segunda rodada não duplica
        contas, resultados = asyncio.run(semear.semear("teste", aplicar=True, admin=True))
        assert [c.id for c in contas] == [LOCAL_ADMIN_ID] and resultados[0].avisos == []
    assert semear._usuario(LOCAL_ADMIN_ID).scope == admin_scope()
    assert len(_no_contexto(LOCAL_ADMIN_ID, lambda: semear._lojas()[0].list_workspaces())) == 1
    assert _no_contexto(GESTOR, semear.ler_registro) == {}


def test_segunda_rodada_nao_duplica(mu_isolated_root, cenario):
    _rodar(cenario, GESTOR, aplicar=True)
    segunda = _rodar(cenario, GESTOR, aplicar=True)
    assert segunda.colecao == "existe"
    assert segunda.materiais == [] and segunda.paginas == [] and segunda.conversas == []
    contagem = _no_contexto(
        GESTOR,
        lambda: (len(semear._lojas()[0].list_workspaces()), len(semear._lojas()[2].list_documents())),
    )
    assert contagem == (1, 2)


def test_o_que_a_pessoa_mexeu_fica_como_ela_deixou(mu_isolated_root, cenario):
    _rodar(cenario, GESTOR, aplicar=True)

    def mexer():
        registro = semear.ler_registro()["teste"]
        catalogo, _, escrita = semear._lojas()
        escrita.update_document(registro["paginas"]["principal"], content="# Principal\n\nEditado pela pessoa.\n")
        catalogo.begin_workspace_deletion(registro["colecao"])

    _no_contexto(GESTOR, mexer)
    terceira = _rodar(cenario, GESTOR, aplicar=True)
    assert terceira.colecao == "apagada pela pessoa"
    assert terceira.paginas == [] and terceira.materiais == []

    def conferir():
        registro = semear.ler_registro()["teste"]
        catalogo, _, escrita = semear._lojas()
        assert catalogo.list_workspaces() == []  # não recriou
        assert "Editado pela pessoa." in escrita.load_document(registro["paginas"]["principal"]).content

    _no_contexto(GESTOR, conferir)


def test_conversa_sem_o_lugar_vira_aviso(mu_isolated_root, cenario):
    _rodar(cenario, GESTOR, aplicar=True, com_conversas=False)
    _no_contexto(GESTOR, lambda: semear._lojas()[0].begin_workspace_deletion(semear.ler_registro()["teste"]["colecao"]))
    resultado = _rodar(cenario, GESTOR, aplicar=True)
    assert any("p1" in a and "coleção apagada" in a for a in resultado.avisos)
    registro = _no_contexto(GESTOR, semear.ler_registro)["teste"]
    assert "p1" not in registro["conversas"] and "p2" in registro["conversas"]


def test_sem_chamada_de_ia():
    import ast

    for nome in ("semear", "conversas", "montar", "pacote", "seguranca"):
        arvore = ast.parse(Path(semear.__file__).with_name(f"{nome}.py").read_text(encoding="utf-8"))
        importados = {
            (n.module or "") for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom)
        } | {a.name for n in ast.walk(arvore) if isinstance(n, ast.Import) for a in n.names}
        assert not any("llm" in m or "openai" in m or "anthropic" in m for m in importados), nome


def test_exportar_e_importar_de_novo_da_o_mesmo(mu_isolated_root, cenario):
    from deeptutor.edutrilha.exemplos import conversas

    antes = json.loads(cenario.caminho_conversas.read_text(encoding="utf-8"))
    _rodar(cenario, GESTOR, aplicar=True)
    total, avisos = asyncio.run(conversas.exportar("teste", GESTOR, pasta=cenario.pasta.parent))
    assert total == 2
    assert avisos == ['página principal ainda sem blocos: abra no editor antes de exportar']
    depois = json.loads(cenario.caminho_conversas.read_text(encoding="utf-8"))
    assert [c["chave"] for c in depois] == ["p1", "p2"]
    assert depois[0]["preferencias"]["reading_workspace_id"] == "{{colecao}}"
    assert depois[0]["mensagens"][1]["metadata"]["sessao"] == "{{sessao}}"
    assert depois[1]["lugar"] == antes[1]["lugar"]
    assert [m["content"] for m in depois[0]["mensagens"]] == [m["content"] for m in antes[0]["mensagens"]]


def test_fontes_legiveis_troca_nomes_de_arquivo_pelos_titulos():
    from dataclasses import replace

    from deeptutor.edutrilha.exemplos import conversas, pacote

    # Materiais da versão 1 (bases em .md); a versão 2 só tem um resumo, mas a troca é a mesma.
    cen = replace(
        pacote.carregar("pme_maceio"),
        materiais=(
            pacote.Material("a", "Roteiro para escrever o novo PME", origem="gestor/comum/pme-roteiro-novo-plano.md"),
            pacote.Material(
                "b",
                "PNE 2026–2036: a lei e os prazos para os municípios",
                origem="gestor/comum/pne-2026-2036-lei-e-prazos.md",
            ),
        ),
    )
    texto = (
        "O prazo vence em julho.\n\n"
        "Fonte: pme-roteiro-novo-plano.md, gestor-comum/pne-2026-2036-lei-e-prazos.md, AL-metodologia-fontes-e-limites.md\n"
        "Veja o arquivo 2704302-maceio-desvios-recuperacao-projecao.md no texto corrido."
    )
    saida = conversas.fontes_legiveis(texto, cen)
    assert 'Fonte: "Roteiro para escrever o novo PME", "PNE 2026–2036: a lei e os prazos para os municípios", ' in saida
    assert "outro material do Tutor (metodologia fontes e limites)" in saida
    assert "Veja o outro material do Tutor (desvios recuperacao projecao) no texto corrido." in saida
    assert ".md" not in saida


def test_primeira_pergunta_ignora_o_trecho_citado():
    from deeptutor.edutrilha.exemplos.conversas import _primeira_pergunta

    msgs = [{"role": "user", "content": "> Meta 5. Educação especial\n> segunda linha\n\nO que falta para fechar esta meta?"}]
    assert _primeira_pergunta(msgs) == "O que falta para fechar esta meta?"
    assert _primeira_pergunta([{"role": "user", "content": " Pergunta direta? "}]) == "Pergunta direta?"


def test_exportacao_tira_a_copia_da_chamada_ao_modelo():
    from deeptutor.edutrilha.exemplos import conversas, pacote

    cen = pacote.carregar("pme_maceio")
    m = {"role": "assistant", "content": "ok", "metadata": {"model_turn": {"system": "interno"}, "outro": 1}, "events": []}
    saida = conversas._mensagem_exportada(m, cen)
    assert saida["metadata"] == {"outro": 1}


# --- troca de versão (spec 20270101-1638, D5) -------------------------------------------------------------------


def _versao_2(cen: pacote.Cenario) -> pacote.Cenario:
    """O mesmo cenário na versão 2: o material A vira o C e a conversa p1 vira a p3; a p2 (da página) continua."""
    base = cen.pasta
    (base / "materiais" / "c.md").write_text("# Material C\n\nTexto do material C.\n", encoding="utf-8")
    yaml_ = (base / "cenario.yaml").read_text(encoding="utf-8")
    yaml_ = yaml_.replace("versao: 1", "versao: 2").replace(
        '{chave: a, titulo: "Material A", arquivo: a.md}', '{chave: c, titulo: "Material C", arquivo: c.md}'
    ).replace("{chave: p1, lugar: colecao, material: b,", "{chave: p3, lugar: colecao, material: c,")
    (base / "cenario.yaml").write_text(yaml_, encoding="utf-8")
    conversas = json.loads(cen.caminho_conversas.read_text(encoding="utf-8"))
    conversas[0]["chave"] = "p3"
    conversas[0]["lugar"]["material"] = "c"
    conversas[0]["preferencias"]["reading_material_id"] = "{{material:c}}"
    cen.caminho_conversas.write_text(json.dumps(conversas, ensure_ascii=False), encoding="utf-8")
    return pacote.carregar("teste", base.parent)


def _coisas_da_pessoa(cen):
    """Na coleção e na minuta da versão 1: uma conversa, um material e uma página da própria pessoa."""
    from deeptutor.services.session import get_session_store

    registro = semear.ler_registro()["teste"]
    catalogo, loja, escrita = semear._lojas()
    sessao = asyncio.run(get_session_store().create_session(title="Minha pergunta"))
    catalogo.attach_session(registro["colecao"], sessao["id"], title="Minha pergunta")
    arquivo = cen.pasta / "meu.md"
    arquivo.write_text("# Meu material\n\nDa secretaria.\n", encoding="utf-8")
    meu = semear._registrar_material(catalogo, loja, cen, pacote.Material("meu", "Meu material", arquivo="../meu.md"))
    catalogo.add_material(registro["colecao"], meu)
    pagina = escrita.create_document(title="Minha página", content="# Minha\n", parent_id=registro["paginas"]["principal"])
    return {"sessao": sessao["id"], "material": meu, "pagina": pagina.id, "antigo": registro}


def test_troca_de_versao_tira_o_exemplo_antigo_e_deixa_o_da_pessoa(mu_isolated_root, cenario):
    _rodar(cenario, GESTOR, aplicar=True)
    meu = _no_contexto(GESTOR, lambda: _coisas_da_pessoa(cenario))
    v2 = _versao_2(cenario)

    plano = _rodar(v2, GESTOR, aplicar=False)
    assert plano.troca[0] == "trocar versão 1 → 2"
    assert "ficam 1 conversas da pessoa" in plano.troca[1]
    assert plano.colecao == "criar" and plano.materiais == ["c", "b"] and plano.conversas == ["p3", "p2"]
    assert _no_contexto(GESTOR, lambda: semear.ler_registro()["teste"]["versao"]) == 1  # o plano não mexe
    assert _no_contexto(GESTOR, lambda: semear._lojas()[0].get_workspace(meu["antigo"]["colecao"])) is not None

    feito = _rodar(v2, GESTOR, aplicar=True)
    assert feito.colecao == "criada" and feito.avisos == []

    def conferir():
        from deeptutor.notes.threads import list_threads
        from deeptutor.services.session import get_session_store

        antigo = meu["antigo"]
        registro = semear.ler_registro()["teste"]
        catalogo, _, escrita = semear._lojas()
        loja = get_session_store()
        assert registro["versao"] == 2
        assert [w.workspace_id for w in catalogo.list_workspaces()] == [registro["colecao"]]
        assert [t.material.title for t in catalogo.get_workspace(registro["colecao"]).tabs] == [
            "Material C",
            "Lei 1/2026: Material B",
        ]
        # O exemplo antigo saiu: materiais, conversa da coleção, páginas e a conversa presa à página.
        # (o B é o mesmo arquivo nas duas versões: o id do material vem do conteúdo e volta igual)
        assert catalogo.get_material(antigo["materiais"]["a"]) is None
        assert asyncio.run(loja.get_session(antigo["conversas"]["p1"])) is None
        assert asyncio.run(loja.get_session(antigo["conversas"]["p2"])) is None
        assert all(escrita.load_document(d) is None for d in antigo["paginas"].values())
        # O da pessoa ficou: conversa (sem coleção), material na biblioteca e página na raiz.
        assert asyncio.run(loja.get_session(meu["sessao"])) is not None
        assert catalogo.get_material(meu["material"]) is not None
        assert escrita.load_document(meu["pagina"]).parent_id is None
        # A minuta nova tem a conversa da página de novo.
        filha = registro["paginas"]["filha"]
        assert [f["session_id"] for f in list_threads(escrita, filha)] == [registro["conversas"]["p2"]]
        assert sorted(registro["conversas"]) == ["p2", "p3"]

    _no_contexto(GESTOR, conferir)

    de_novo = _rodar(v2, GESTOR, aplicar=True)
    assert de_novo.troca == [] and de_novo.colecao == "existe"
    assert de_novo.materiais == [] and de_novo.paginas == [] and de_novo.conversas == []


def test_troca_de_versao_mantem_a_minuta_editada(mu_isolated_root, cenario):
    _rodar(cenario, GESTOR, aplicar=True)

    def editar():
        registro = semear.ler_registro()["teste"]
        _, _, escrita = semear._lojas()
        doc = escrita.update_document(registro["paginas"]["principal"], content="# Principal\n\nEditado.\n")
        doc.updated_at += 2 * semear.FOLGA_DE_EDICAO  # a edição veio bem depois da semeadura
        escrita._write(doc)
        return dict(registro["paginas"]), registro["conversas"]["p2"]

    paginas, p2 = _no_contexto(GESTOR, editar)
    feito = _rodar(_versao_2(cenario), GESTOR, aplicar=True)
    assert feito.avisos == ["minuta editada pela pessoa: mantida (principal)"]
    assert feito.colecao == "criada" and feito.paginas == [] and feito.conversas == ["p3"]

    def conferir():
        registro = semear.ler_registro()["teste"]
        _, _, escrita = semear._lojas()
        assert registro["paginas"] == paginas and registro["conversas"]["p2"] == p2
        assert "Editado." in escrita.load_document(paginas["principal"]).content

    _no_contexto(GESTOR, conferir)


def test_troca_de_versao_respeita_a_colecao_apagada(mu_isolated_root, cenario):
    _rodar(cenario, GESTOR, aplicar=True)
    _no_contexto(GESTOR, lambda: semear._lojas()[0].begin_workspace_deletion(semear.ler_registro()["teste"]["colecao"]))
    feito = _rodar(_versao_2(cenario), GESTOR, aplicar=True)
    assert "coleção apagada pela pessoa: fica assim" in feito.troca
    assert feito.colecao == "apagada pela pessoa"
    assert _no_contexto(GESTOR, lambda: semear._lojas()[0].list_workspaces()) == []
