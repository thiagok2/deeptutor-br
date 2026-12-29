"""Guardas de sync das chamadas do fork no upstream
(specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D10, tarefa 14).

Cada teste falha se, num sync com o upstream, a chamada do fork sumir da função onde ela fica. Sem elas, a Trilha e as
ações de IA da escrita abririam ao professor, as ações de IA sem turno sairiam da cota e o companheiro do Caderno
responderia a quem não tem a Escrita com IA. A guarda da página do Caderno (front) fica em
``web/tests/edutrilha-ferramentas.spec.tsx``; a entrada de ``server.json``, em ``test_edutrilha_ferramentas_modo.py``; as
rotas novas do upstream, no inventário (``test_edutrilha_ferramentas_inventario.py``).
"""

from __future__ import annotations

import inspect

from deeptutor.api.routers import auth
from deeptutor.multi_user import learning_access


def _fonte(funcao) -> str:
    return inspect.getsource(funcao)


def test_superficie_do_fork_no_comeco_de_learning_surface_for_path():
    fonte = _fonte(auth._learning_surface_for_path)
    assert "from deeptutor.edutrilha.ferramentas.rotas import superficie_do_fork" in fonte
    assert "superficie_do_fork(normalized, method)" in fonte
    # no começo: antes de qualquer mapeamento do upstream para "chat"
    assert fonte.index("superficie_do_fork(normalized, method)") < fonte.index('"chat"')


def test_conferir_rota_em_require_learning_surface():
    fonte = _fonte(auth.require_learning_surface)
    assert "from deeptutor.edutrilha.ferramentas.cota import conferir_rota" in fonte
    assert "conferir_rota(request.method, request.url.path, route_path)" in fonte
    # depois da superfície: só mede quem já passou
    assert fonte.index("assert_learning_surface") < fonte.index("conferir_rota(request.method")


def test_conferir_turno_em_apply_learning_policy_antes_da_cota():
    fonte = _fonte(learning_access.apply_learning_policy)
    assert "from deeptutor.edutrilha.ferramentas.turno import conferir_turno" in fonte
    assert "conferir_turno(policy, payload)" in fonte
    assert fonte.index("conferir_turno(policy, payload)") < fonte.index("verificar_turno")


def test_chamadas_marcadas_como_do_fork():
    for funcao, nome in (
        (auth._learning_surface_for_path, "superficie_do_fork"),
        (auth.require_learning_surface, "conferir_rota"),
        (learning_access.apply_learning_policy, "conferir_turno"),
    ):
        linhas = _fonte(funcao).splitlines()
        i = next(n for n, linha in enumerate(linhas) if f"import {nome}" in linha)
        acima = "\n".join(linhas[max(0, i - 3) : i])
        assert "fork (EduTrilha)" in acima, nome
