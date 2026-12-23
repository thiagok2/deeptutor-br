"""Entrada automática no EduTrilha (specs/20261223-0815-rodape-e-sobre, requisito 2).

Quem está logado no Tutor com a conta do EduTrilha abre o EduTrilha sem digitar CPF e senha de novo: o Tutor assina
um **bilhete** com o segredo combinado entre os dois servidores (``EDUTRILHA_ENTRADA_SEGREDO`` aqui,
``TUTOR_ENTRADA_SEGREDO`` lá) e manda a pessoa para ``<EduTrilha>/entrar-pelo-tutor#bilhete=…``. O EduTrilha confere e
troca o bilhete pelo token dele.

O bilhete leva só o id da pessoa no EduTrilha, a validade (60 s) e um número único. Nada de CPF, nome, senha ou token.
Vai no fragmento do endereço, que o navegador não manda a servidor nenhum; aqui ele nunca vai para log.
"""

from __future__ import annotations

import os
import secrets
import time

from deeptutor.edutrilha import auth as edutrilha

SEGREDO_ENV = "EDUTRILHA_ENTRADA_SEGREDO"
EMISSOR = "edutrilha-tutor"
PUBLICO = "edutrilha-entrada"
VALIDADE = 60
#: Abaixo disso o segredo é fraco demais para assinar uma entrada; melhor desligar do que aceitar.
SEGREDO_MINIMO = 32
PORTA = "/entrar-pelo-tutor"


def segredo() -> str:
    valor = (os.environ.get(SEGREDO_ENV) or "").strip()
    return valor if len(valor) >= SEGREDO_MINIMO else ""


def bilhete(edutrilha_id: str, *, agora: float | None = None) -> str:
    from jose import jwt

    instante = int(agora if agora is not None else time.time())
    return jwt.encode(
        {
            "iss": EMISSOR,
            "aud": PUBLICO,
            "sub": str(edutrilha_id),
            "iat": instante,
            "exp": instante + VALIDADE,
            "jti": secrets.token_urlsafe(16),
        },
        segredo(),
        algorithm="HS256",
    )


def url_de_entrada(edutrilha_id: str | None) -> str:
    """Para onde o link do rodapé leva: já logado quando dá; senão, o EduTrilha como sempre.

    Vazio quando o endereço do EduTrilha não está configurado (a tela usa o padrão dela).
    """
    base = edutrilha.base_url()
    if not base:
        return ""
    # Em produção a tela e a API do EduTrilha têm o mesmo endereço; no ambiente local a tela fica em outra porta
    # (Vite, 5173) e a API na 8001. EDUTRILHA_ENTRADA_URL aponta só a entrada para a tela; vazio, vale o endereço da API.
    tela = (os.environ.get("EDUTRILHA_ENTRADA_URL") or "").strip().rstrip("/")
    if tela.startswith(("https://", "http://localhost", "http://127.0.0.1")):
        base = tela
    if not edutrilha_id or not segredo():
        return base + "/"
    return f"{base}{PORTA}#bilhete={bilhete(edutrilha_id)}"
