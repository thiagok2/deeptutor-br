"""Carga única do CPF das contas vinculadas que entraram antes de o Tutor guardar o CPF no login.

specs/20261223-1130-tela-de-professores. Lê ``identidade.users`` no banco do EduTrilha pela mesma conexão
da Ficha (``EDUTRILHA_DB_*`` ou ``EDUTRILHA_DATABASE_URL``), grava só nas contas sem CPF e imprime apenas
contagens: nenhum CPF aparece na saída nem em log, e nada disso vai para a IA.

    python -m deeptutor.edutrilha.carga_cpf            # mostra o que faria
    python -m deeptutor.edutrilha.carga_cpf --gravar   # grava

O papel do Tutor em produção (``tutor_app``) só lê as views ``tutor_leitura``; para esta carga ele precisa de
``GRANT SELECT (id, cpf) ON identidade.users TO tutor_app`` (pode ser revogado depois), ou rode com as
variáveis de um papel que já possa ler.
"""

from __future__ import annotations

import argparse
import sys

from deeptutor.edutrilha.auth import pessoas_sem_cpf, preencher_cpfs
from deeptutor.edutrilha.ficha.fonte import PRAZO_SEGUNDOS, conexao

CONSULTA = "SELECT id::text, cpf FROM identidade.users WHERE id::text = ANY(%s)"


def ler_cpfs(pessoas: list[str]) -> dict[str, str]:
    import psycopg

    destino = conexao()
    if not destino:
        raise SystemExit("Sem conexão com o banco do EduTrilha (EDUTRILHA_DB_* ou EDUTRILHA_DATABASE_URL).")
    argumentos = destino if isinstance(destino, dict) else {"conninfo": destino}
    try:
        with psycopg.connect(**argumentos, connect_timeout=PRAZO_SEGUNDOS, autocommit=True) as conn:
            conn.read_only = True
            with conn.cursor() as cur:
                cur.execute(CONSULTA, (pessoas,))
                return {pessoa: str(numero or "") for pessoa, numero in cur.fetchall()}
    except psycopg.errors.InsufficientPrivilege:
        raise SystemExit("O papel do banco não pode ler identidade.users (id, cpf). Veja a nota no topo deste arquivo.") from None
    except psycopg.Error as exc:
        # só o tipo: a mensagem pode repetir o endereço do banco
        raise SystemExit(f"Não consegui ler o banco do EduTrilha ({type(exc).__name__}).") from None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Carga única do CPF das contas vinculadas.")
    parser.add_argument("--gravar", action="store_true", help="grava; sem isto, só mostra as contagens")
    gravar = parser.parse_args(argv).gravar

    pessoas = pessoas_sem_cpf()
    cpfs = ler_cpfs(pessoas) if pessoas else {}
    conta = preencher_cpfs(cpfs, gravar=gravar)
    acao = "gravadas" if gravar else "a preencher (rode com --gravar)"
    print(
        f"contas vinculadas: {conta['vinculadas']} · já tinham CPF: {conta['ja_tinham']} · "
        f"{acao}: {conta['preenchidas']} · sem CPF no EduTrilha: {conta['sem_cpf_no_edutrilha']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
