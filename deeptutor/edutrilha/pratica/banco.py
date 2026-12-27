"""Pool de conexões da Prática ao Postgres do EduTrilha (spec 20261227-0037, D14).

O Postgres do EduTrilha aceita 100 conexões no total, divididas com o próprio EduTrilha. Uma conexão nova por consulta,
com 100 alunos ao mesmo tempo, poderia esgotar o banco e derrubar os dois sistemas. Aqui há no máximo
``EDUTRILHA_PRATICA_CONEXOES`` (padrão 8) conexões abertas; quem chega com todas ocupadas espera até ``ESPERA`` segundos.

Sem dependência nova (o ``psycopg_pool`` não está instalado; pô-lo mexeria no manifesto do upstream).
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
import logging
import os
import queue
import threading
from typing import Any

from deeptutor.edutrilha.ficha import fonte

logger = logging.getLogger(__name__)

LIMITE_PADRAO = 8
ESPERA = 2.0


class BancoIndisponivel(RuntimeError):
    """Sem banco configurado, sem conexão livre a tempo, ou o banco não respondeu."""


def _limite() -> int:
    try:
        return max(1, min(30, int(os.environ.get("EDUTRILHA_PRATICA_CONEXOES", LIMITE_PADRAO))))
    except ValueError:
        return LIMITE_PADRAO


class Pool:
    def __init__(self, limite: int | None = None, conectar=None) -> None:
        self.limite = limite or _limite()
        self._livres: queue.LifoQueue = queue.LifoQueue()
        self._vagas = threading.BoundedSemaphore(self.limite)
        self._conectar = conectar or self._conectar_padrao
        self.abertas = 0
        self.max_abertas = 0  # para o teste de carga
        self._lock = threading.Lock()

    @staticmethod
    def _conectar_padrao():
        import psycopg

        destino = fonte.conexao()
        if not destino:
            raise BancoIndisponivel("Banco do EduTrilha não configurado")
        args = destino if isinstance(destino, dict) else {"conninfo": destino}
        return psycopg.connect(**args, connect_timeout=fonte.PRAZO_SEGUNDOS, autocommit=True)

    def _pegar(self):
        while True:
            try:
                conn = self._livres.get_nowait()
            except queue.Empty:
                break
            if not getattr(conn, "closed", False):
                return conn
            self._contar(-1)
        conn = self._conectar()
        self._contar(+1)
        return conn

    def _contar(self, delta: int) -> None:
        with self._lock:
            self.abertas += delta
            self.max_abertas = max(self.max_abertas, self.abertas)

    def _descartar(self, conn) -> None:
        try:
            conn.close()
        except Exception:
            pass
        self._contar(-1)

    @contextmanager
    def conexao(self) -> Iterator[Any]:
        if not self._vagas.acquire(timeout=ESPERA):
            raise BancoIndisponivel("Muita gente ao mesmo tempo; tente de novo")
        conn = None
        try:
            try:
                conn = self._pegar()
            except BancoIndisponivel:
                raise
            except Exception as exc:
                logger.warning("pratica: não conectou ao banco: %s", type(exc).__name__)
                raise BancoIndisponivel("Banco indisponível") from None
            try:
                yield conn
            except Exception:
                # Conexão possivelmente em estado ruim: não volta ao pool.
                self._descartar(conn)
                conn = None
                raise
        finally:
            if conn is not None:
                if getattr(conn, "closed", False):
                    self._contar(-1)
                else:
                    self._livres.put(conn)
            self._vagas.release()

    def fechar(self) -> None:
        while True:
            try:
                self._descartar(self._livres.get_nowait())
            except queue.Empty:
                return


_pool: Pool | None = None
_pool_lock = threading.Lock()


def pool() -> Pool:
    global _pool
    with _pool_lock:
        if _pool is None:
            _pool = Pool()
        return _pool


def trocar_pool(novo: Pool | None) -> None:
    """Para testes."""
    global _pool
    with _pool_lock:
        if _pool is not None:
            _pool.fechar()
        _pool = novo


@contextmanager
def cursor() -> Iterator[Any]:
    """Cursor em modo autocommit. Para várias escritas juntas, use ``transacao``."""
    with pool().conexao() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SET statement_timeout = {fonte.PRAZO_SEGUNDOS * 1000}")
            yield cur


@contextmanager
def transacao() -> Iterator[Any]:
    with pool().conexao() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(f"SET LOCAL statement_timeout = {fonte.PRAZO_SEGUNDOS * 1000}")
                yield cur


def linhas(cur) -> list[dict[str, Any]]:
    colunas = [c.name for c in cur.description]
    return [dict(zip(colunas, r, strict=True)) for r in cur.fetchall()]
