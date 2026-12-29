"""Cota antes das ações de IA que não são turno do chat (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor,
D4).

Chamada em ``api/routers/auth.require_learning_surface`` (uma linha do fork), depois da conferência de superfície. Para as
rotas ``ia`` do inventário (``inventario.rotas_com_ia``): ações do Co-Writer, resumo ao "Salvar no Caderno" (decisão do
Thiago, 29/12), dica de pergunta e envio de material da leitura. Usa a mesma conferência do turno do chat
(``cota.verificacao.verificar_turno``): só conta guiada, administrador não confere, ``Bloqueio`` vira ``PermissionError``
com a mensagem da cota e qualquer outro erro deixa seguir (falha aberta, R6.4).

O gasto em si já é gravado na conta de quem chamou (``services/llm/metrics.py`` → ``usage.sqlite3``).
"""

from __future__ import annotations

from deeptutor.edutrilha.ferramentas.inventario import rotas_com_ia

_COM_IA = rotas_com_ia()
# Sem o modelo de caminho resolvido (versão antiga do FastAPI), só dá para casar rota sem parâmetro.
_COM_IA_SEM_PARAMETRO = frozenset(par for par in _COM_IA if "{" not in par[1])


def rota_com_ia(metodo: str, caminho: str, modelo: str | None = None) -> bool:
    par_modelo = (metodo.upper(), modelo) if modelo else None
    return par_modelo in _COM_IA or (metodo.upper(), caminho) in _COM_IA_SEM_PARAMETRO


def conferir_rota(metodo: str, caminho: str, modelo: str | None = None) -> None:
    """Levanta ``PermissionError`` quando a conta guiada está no limite e a rota chama o modelo; senão nada."""
    if not rota_com_ia(metodo, caminho, modelo):
        return
    from deeptutor.edutrilha.cota.verificacao import verificar_turno
    from deeptutor.multi_user.learning_access import current_learning_policy

    try:
        policy = current_learning_policy()
    except Exception:
        return  # sem política legível, a cota não barra (falha aberta, como no chat)
    verificar_turno(policy, {})
