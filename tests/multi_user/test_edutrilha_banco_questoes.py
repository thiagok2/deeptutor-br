"""Banco de questões: formatação, ferramenta e registro (sem banco real)."""

from __future__ import annotations

import pytest

from deeptutor.edutrilha.banco_questoes import ferramenta, repositorio
from deeptutor.edutrilha.banco_questoes.modelo import Questao


def _q(id_="MT9-AAA111", **kw):
    base = dict(
        id=id_, origem="EDUTRILHA", componente="MT", ano_avaliado="9º ano", descritor_codigo="D15",
        enunciado="Quanto é 2+2?", alternativas=["3", "4", "5", "6"], gabarito="B", nivel=4, bloom="APLICAR",
        nota_pedagogica="A: erro de soma",
    )
    base.update(kw)
    return Questao(**base)


def test_formatar_comeca_com_id_e_separa_gabarito():
    texto = ferramenta.formatar(_q())
    assert "**[MT9-AAA111] Quanto é 2+2?**" in texto
    assert "B) 4" in texto
    assert "Gabarito (só na folha do professor): B" in texto


def test_buscar_exige_componente():
    ok, msg = ferramenta.executar(acao="buscar")
    assert not ok and "componente" in msg


def test_buscar_valida_bloom():
    ok, msg = ferramenta.executar(acao="buscar", componente="MT", bloom="XYZ")
    assert not ok and "bloom" in msg


def test_buscar_repassa_filtros(monkeypatch):
    visto = {}

    def falso(**kw):
        visto.update(kw)
        return [_q()]

    monkeypatch.setattr(repositorio, "buscar", falso)
    ok, texto = ferramenta.executar(componente="mt", descritor="d15", nivel="4", bloom="aplicar", quantidade=3, excluir_ids=["[MT9-X]"])
    assert ok and "1 questão" in texto
    assert visto["componente"] == "MT" and visto["descritor_codigo"] == "D15" and visto["nivel"] == 4
    assert visto["bloom"] == "APLICAR" and visto["limite"] == 3 and visto["excluir_ids"] == ["MT9-X"]


@pytest.mark.parametrize("ano, descritor, esperado", [
    ("4º ano", None, ["4º ano"]), ("4", None, ["4º ano"]), ("4º Ano B", "EF35LP04", ["4º ano"]), ("7o ano", None, ["7º ano"]),
    (None, None, ["9º ano"]), ("", "D15", ["9º ano"]),
    (None, "EF04MA03", ["4º ano"]), ("", "ef07ma04", ["7º ano"]),
    (None, "EF35LP04", ["3º ano", "4º ano", "5º ano"]), (None, "EF89LP04", ["8º ano", "9º ano"]),
])
def test_buscar_normaliza_ou_deduz_o_ano(monkeypatch, ano, descritor, esperado):
    """O modelo escreve o ano de vários jeitos ou nem manda; o banco grava "4º ano" (achado de 28/12 nos parceiros leves)."""
    vistos = []
    monkeypatch.setattr(repositorio, "buscar", lambda **kw: vistos.append(kw["ano_avaliado"]) or [])
    ferramenta.executar(componente="MT", ano=ano, descritor=descritor)
    assert vistos == esperado


def test_buscar_junta_os_anos_do_codigo_sem_repetir(monkeypatch):
    vistos = []

    def falso(**kw):
        vistos.append((kw["ano_avaliado"], kw["limite"], list(kw["excluir_ids"])))
        return [_q(f"N{kw['ano_avaliado'][0]}-LP-001")] if kw["ano_avaliado"] != "4º ano" else []
    monkeypatch.setattr(repositorio, "buscar", falso)
    ok, texto = ferramenta.executar(componente="LP", descritor="EF35LP04", quantidade=2)
    assert ok and "2 questão" in texto and "N3-LP-001" in texto and "N5-LP-001" in texto
    assert vistos == [("3º ano", 2, []), ("4º ano", 1, ["N3-LP-001"]), ("5º ano", 1, ["N3-LP-001"])]


def test_ver_aceita_id_entre_colchetes(monkeypatch):
    monkeypatch.setattr(repositorio, "ver", lambda i: _q(i) if i == "MT9-AAA111" else None)
    ok, texto = ferramenta.executar(acao="ver", ids=["[MT9-AAA111]", "NAO-EXISTE"])
    assert ok and "MT9-AAA111" in texto


@pytest.mark.asyncio
async def test_banco_fora_do_ar_nao_levanta(monkeypatch):
    def quebra(**kw):
        raise RuntimeError("sem banco")

    monkeypatch.setattr(repositorio, "buscar", quebra)
    r = await ferramenta.BancoQuestoesTool().execute(componente="MT")
    assert r.success is False and "indisponível" in r.content


def test_ferramenta_registrada_no_catalogo():
    from deeptutor.tools.builtin import CONFIGURABLE_BUILTIN_TOOL_NAMES
    from deeptutor.tools.builtin_specs import BUILTIN_TOOL_SPEC_BY_NAME

    assert "banco_questoes" in CONFIGURABLE_BUILTIN_TOOL_NAMES
    assert BUILTIN_TOOL_SPEC_BY_NAME["banco_questoes"].create().get_definition().name == "banco_questoes"


# ---- multiplicador ----
import json  # noqa: E402

from deeptutor.edutrilha.banco_questoes import multiplicador as mult  # noqa: E402


def _semente():
    return _q("MT9-SEMENTE", enunciado="Ana comprou 3 lápis por R$ 6,00. Quanto custa cada um?", alternativas=["R$ 1,00", "R$ 2,00", "R$ 3,00", "R$ 9,00"], gabarito="B")


_ENUNCIADOS = [
    "Em Penedo, uma balsa leva 12 passageiros por viagem. Quantas viagens são precisas para 60 pessoas?",
    "Um terreno retangular em Arapiraca mede 8 m por 15 m. Qual é o perímetro do muro que o cerca?",
    "A temperatura em Maceió subiu 3 graus em cada hora durante 4 horas. De quanto foi o aumento total?",
    "Dona Rita dividiu 90 bolos de milho igualmente entre 6 barracas da festa junina. Quantos bolos por barraca?",
    "Um ônibus percorre 240 km em 3 horas, sem paradas. Qual é a velocidade média?",
]


def _variante(n):
    return json.dumps({
        "texto_base": None, "enunciado": _ENUNCIADOS[(n - 1) % 5],
        "alternativas": [f"{n}", "10", "20", "30"], "gabarito": "B", "nota_pedagogica": "Nível 4", "figura_descricao": None, "figura_svg": None,
    })


class _Modelo:
    """Gerador devolve variantes distintas; verificador concorda; juiz aprova (ou reprova por configuração)."""

    def __init__(self, juiz_ok=True, resposta="B"):
        self.n = 0
        self.juiz_ok = juiz_ok
        self.resposta = resposta

    async def __call__(self, prompt, sistema, temp, max_tokens, imagem=None):
        if sistema == mult.SIST_GERADOR:
            self.n += 1
            return _variante(self.n)
        if prompt.startswith("Resolva"):
            return json.dumps({"resposta": self.resposta, "outras_corretas": [], "ambiguo": False})
        return json.dumps({k: self.juiz_ok for k in mult.CRITERIOS})


@pytest.mark.asyncio
async def test_multiplicar_chega_ao_alvo_com_ids_proprios():
    r = await mult.multiplicar(_semente(), alvo=3, completar=_Modelo())
    assert [q.id for q in r.aceitas] == ["T-MT9-SEMENTE-1", "T-MT9-SEMENTE-2", "T-MT9-SEMENTE-3"]
    assert all(q.origem == "TUTOR_VARIANTE" and q.semente_id == "MT9-SEMENTE" and q.bloom == "APLICAR" for q in r.aceitas)


@pytest.mark.asyncio
async def test_multiplicar_continua_numeracao_das_existentes():
    ja = [_q("T-MT9-SEMENTE-1", origem="TUTOR_VARIANTE", enunciado="outro tema completamente diferente sobre geometria")]
    r = await mult.multiplicar(_semente(), existentes=ja, alvo=2, completar=_Modelo())
    assert [q.id for q in r.aceitas] == ["T-MT9-SEMENTE-2"]


@pytest.mark.asyncio
async def test_gabarito_que_nao_confere_reprova_e_aceita_menos():
    r = await mult.multiplicar(_semente(), alvo=5, max_tentativas=3, completar=_Modelo(resposta="C"))
    assert r.aceitas == [] and r.tentativas == 3 and set(r.reprovas) == {"gabarito não confere"}


@pytest.mark.asyncio
async def test_juiz_de_fidelidade_reprova():
    r = await mult.multiplicar(_semente(), alvo=2, max_tentativas=2, completar=_Modelo(juiz_ok=False))
    assert not r.aceitas and r.reprovas[0].startswith("fidelidade:")


@pytest.mark.asyncio
async def test_copia_da_semente_reprova():
    s = _semente()

    async def copia(prompt, sistema, temp, max_tokens, imagem=None):
        return json.dumps({"enunciado": s.enunciado, "alternativas": s.alternativas, "gabarito": "B"})

    r = await mult.multiplicar(s, alvo=1, max_tentativas=1, completar=copia)
    assert r.reprovas == ["cópia da semente"]


@pytest.mark.asyncio
async def test_erro_do_modelo_nao_derruba():
    async def quebra(*a):
        raise TimeoutError

    r = await mult.multiplicar(_semente(), alvo=1, max_tentativas=2, completar=quebra)
    assert not r.aceitas and r.reprovas == ["erro: TimeoutError", "erro: TimeoutError"]


def test_svg_com_script_e_invalido():
    assert mult.svg_invalido("<svg xmlns='http://www.w3.org/2000/svg'><script>x</script></svg>")
    assert mult.svg_invalido("<svg><rect/></svg>") is None


# ---- cadernos ----
from deeptutor.edutrilha.banco_questoes import cadernos  # noqa: E402


def test_folhas_tem_titulos_reconhecidos_e_gabarito_so_na_do_professor():
    md = cadernos.folhas("Mini-simulado D15", "CAD-ABC234", [_q("MT9-A"), _q("MT9-B", gabarito="C")])
    aluno, prof = md.split("## Folha do professor")
    assert aluno.startswith("## Folha do aluno")
    assert "[MT9-A]" in aluno and "Gabarito" not in aluno and "Resposta" not in aluno
    assert "1) B · 2) C" in prof and "A: erro de soma" in prof


def test_montar_caderno_exige_conta_do_edutrilha(monkeypatch):
    monkeypatch.setattr(ferramenta, "_professor_id", lambda: None)
    ok, msg = ferramenta.executar(acao="montar_caderno", ids=["MT9-A"], titulo="x")
    assert not ok and "professores" in msg


def test_montar_caderno_devolve_folhas(monkeypatch):
    monkeypatch.setattr(ferramenta, "_professor_id", lambda: "prof-1")
    monkeypatch.setattr(cadernos, "criar", lambda pid, t, ids, turma=None: ("CAD-XYZ234", [_q("MT9-A")], ["NAO"]))
    ok, md = ferramenta.executar(acao="montar_caderno", ids=["MT9-A", "NAO"], titulo="Teste")
    assert ok and "## Folha do aluno" in md and "## Folha do professor" in md and "**Teste**" in md and "NAO" in md


def test_caderno_de_outro_professor_nao_abre(monkeypatch):
    monkeypatch.setattr(ferramenta, "_professor_id", lambda: "prof-2")
    monkeypatch.setattr(cadernos, "ler", lambda cid, pid: None)
    ok, msg = ferramenta.executar(acao="caderno", caderno_id="CAD-ABC234")
    assert not ok and "não encontrado" in msg


_SVG = "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 60'><rect x='10' y='10' width='80' height='40' fill='none' stroke='black'/></svg>"


def test_renderiza_svg_em_png():
    png = mult.renderizar_png(_SVG)
    assert png and png[:4] == b"\x89PNG"
    assert mult.renderizar_png("isto não é svg") is None


@pytest.mark.asyncio
async def test_item_com_figura_confere_pela_imagem():
    s = _semente()
    s.figura_svg = _SVG
    vistas = []

    class M(_Modelo):
        async def __call__(self, prompt, sistema, temp, max_tokens, imagem=None):
            if prompt.startswith("Resolva"):
                vistas.append(imagem)
            if sistema == mult.SIST_GERADOR:
                d = json.loads(_variante(self.n + 1))
                d.update(figura_svg=_SVG, figura_descricao="um retângulo")
                self.n += 1
                return json.dumps(d)
            return await super().__call__(prompt, sistema, temp, max_tokens, imagem)

    r = await mult.multiplicar(s, alvo=1, completar=M())
    assert len(r.aceitas) == 1 and r.aceitas[0].figura_svg and vistas and vistas[0][:4] == b"\x89PNG"
    assert r.aceitas[0].marcador_figura() == "[[figura:T-MT9-SEMENTE-1]]"


@pytest.mark.asyncio
async def test_endpoint_da_figura(monkeypatch):
    from fastapi import HTTPException

    from deeptutor.edutrilha.contexto import api

    monkeypatch.setattr(repositorio, "figura_de", lambda i: _SVG if i == "MT9-A" else ("<svg><script/></svg>" if i == "MT9-RUIM" else None))
    r = await api.figura("MT9-A")
    assert r.media_type == "image/svg+xml" and "sandbox" in r.headers["content-security-policy"]
    for ruim in ("MT9-RUIM", "NAO"):
        with pytest.raises(HTTPException) as e:
            await api.figura(ruim)
        assert e.value.status_code == 404


@pytest.mark.asyncio
async def test_charges_com_mesmo_enunciado_mas_figura_e_alternativas_diferentes_nao_sao_copia():
    s = _semente()
    s.figura_svg, s.figura_descricao = _SVG, "praia com banhista jogando lixo"
    s.enunciado, s.texto_base = "Observe a charge. O que o autor critica nessa cena?", None
    v = {"enunciado": s.enunciado, "alternativas": ["a fila do banco", "o uso do celular à mesa", "o preço do ônibus", "o barulho na rua"],
         "gabarito": "B", "figura_svg": _SVG, "figura_descricao": "família à mesa, todos olhando o celular"}
    ok, motivo, _ = await mult.portao(s, v, [], _Modelo())
    assert motivo != "cópia da semente"


@pytest.mark.asyncio
async def test_disjuntor_para_apos_quatro_reprovas_iguais():
    r = await mult.multiplicar(_semente(), alvo=5, max_tentativas=10, completar=_Modelo(resposta="C"))
    assert r.tentativas == 4


@pytest.mark.asyncio
async def test_motivo_da_reprova_volta_para_o_gerador():
    prompts = []

    class M(_Modelo):
        async def __call__(self, prompt, sistema, temp, max_tokens, imagem=None):
            if sistema == mult.SIST_GERADOR:
                prompts.append(prompt)
            return await super().__call__(prompt, sistema, temp, max_tokens, imagem)

    await mult.multiplicar(_semente(), alvo=1, max_tentativas=2, completar=M(resposta="C"))
    assert "REPROVADA: gabarito não confere" in prompts[1] and "REPROVADA" not in prompts[0]


def test_ferramenta_monta_no_turno_do_parceiro_que_a_tem():
    """O fork põe ``banco_questoes`` entre as sempre ligadas do upstream; sem isso o modelo nunca a vê (achado de 28/12).

    Se um sync do upstream apagar a linha em ``tool_composition._ALWAYS_ON_TOOLS``, este teste falha.
    """
    from types import SimpleNamespace

    from deeptutor.agents._shared.tool_composition import ToolMountFlags, compose_enabled_tools

    registro = SimpleNamespace(get_enabled=lambda nomes: [])

    def montar(whitelist):
        return compose_enabled_tools(registry=registro, requested_tools=[], optional_whitelist=[],
                                     mount_flags=ToolMountFlags(has_kb=True), builtin_whitelist=whitelist)

    assert "banco_questoes" in montar({"rag", "banco_questoes"})
    assert "banco_questoes" not in montar({"rag"})  # parceiro do 1º e 2º ano: sem a ferramenta
    assert "banco_questoes" in montar(None)
