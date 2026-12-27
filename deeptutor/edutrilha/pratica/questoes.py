"""Banco de questões da Prática em memória (spec 20261227-0037, D6 e D14).

As ~1.900 questões ativas de ``tutor.questoes`` são lidas uma vez e relidas a cada ``RECARGA`` segundos: a Prática
não vai ao banco para mostrar questão. O aluno nunca vê o id do banco (``LP9-…``, ``T-P-…``): vê uma chave opaca
derivada da chave da sessão. Gabarito, nível e resolução só saem depois da resposta.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import hmac
import logging
import re
import threading
import time
from typing import Any

from deeptutor.edutrilha.banco_questoes.modelo import Questao
from deeptutor.edutrilha.pratica import banco
from deeptutor.edutrilha.pratica.anos import numero_do_ano

logger = logging.getLogger(__name__)

RECARGA = 600.0
LETRAS = "ABCDE"
_COLUNAS = (
    "id origem componente ano_avaliado descritor_codigo nivel texto_base enunciado alternativas gabarito "
    "nota_pedagogica figura_svg figura_descricao"
).split()

# "Nível 5 da escala: <descrição do nível>." abre a nota do professor; para o aluno sai.
_ABERTURA = re.compile(r"^\s*N[íi]vel\s+\d+\s+da\s+escala\s*:.*?(?:\.(?=\s)|\n|$)\s*", re.IGNORECASE | re.DOTALL)


def resolucao(nota: str | None) -> str:
    """A nota pedagógica sem a abertura "Nível N da escala: …" (D6)."""
    texto = str(nota or "").strip()
    return _ABERTURA.sub("", texto, count=1).strip() if texto else ""


@dataclass(frozen=True)
class Item:
    questao: Questao
    chave: str  # opaca, o que o aluno vê

    @property
    def tem_figura(self) -> bool:
        return bool(self.questao.figura_svg)


class Banco:
    def __init__(self) -> None:
        self._itens: dict[str, Item] = {}  # chave opaca -> item
        self._por_id: dict[str, Item] = {}
        self._lido_em = 0.0
        self._lock = threading.Lock()

    def _chave(self, questao_id: str) -> str:
        from deeptutor.edutrilha.pratica.sessao import chave

        return hmac.new(chave(), b"questao:" + questao_id.encode(), hashlib.sha256).hexdigest()[:20]

    def carregar(self, questoes: list[Questao]) -> None:
        itens = {}
        por_id = {}
        for q in questoes:
            item = Item(q, self._chave(q.id))
            itens[item.chave] = item
            por_id[q.id] = item
        with self._lock:
            self._itens, self._por_id, self._lido_em = itens, por_id, time.monotonic()

    def _ler_do_banco(self) -> list[Questao]:
        with banco.cursor() as cur:
            cur.execute(
                f"select {', '.join(_COLUNAS)} from tutor.questoes where removido_em is null "
                "and situacao_revisao <> 'APOSENTADO'"
            )
            linhas = banco.linhas(cur)
        questoes = []
        for d in linhas:
            alternativas = d["alternativas"] if isinstance(d["alternativas"], list) else []
            if len(alternativas) < 2:
                continue
            questoes.append(Questao(**{**d, "origem": d.get("origem") or ""}))
        return questoes

    def _garantir(self) -> None:
        with self._lock:
            fresco = self._itens and time.monotonic() - self._lido_em < RECARGA
        if fresco:
            return
        try:
            self.carregar(self._ler_do_banco())
        except Exception:
            if not self._itens:
                raise
            logger.warning("pratica: não recarregou o banco de questões; seguindo com a cópia", exc_info=False)
            with self._lock:
                self._lido_em = time.monotonic()  # tenta de novo só na próxima janela

    def todos(self, ano: str | None = None) -> list[Item]:
        """Todas as questões; com ``ano`` ("5º ano", "5"), só as desse ano (spec 20261227-1700, D2)."""
        self._garantir()
        with self._lock:
            itens = list(self._itens.values())
        if ano is None:
            return itens
        numero = numero_do_ano(ano)
        return [i for i in itens if numero is not None and numero_do_ano(i.questao.ano_avaliado) == numero]

    def pela_chave(self, chave: str) -> Item | None:
        self._garantir()
        with self._lock:
            return self._itens.get(str(chave or ""))

    def pelo_id(self, questao_id: str) -> Item | None:
        self._garantir()
        with self._lock:
            return self._por_id.get(questao_id)

    def esquecer(self) -> None:
        with self._lock:
            self._itens, self._por_id, self._lido_em = {}, {}, 0.0


BANCO = Banco()


def descricao_do_descritor(componente: str, codigo: str) -> str:
    """A descrição do EduTrilha (cache por componente no repositório); vazio se não houver ou se a leitura falhar."""
    try:
        from deeptutor.edutrilha.pratica.api_aluno import _nomes_dos_descritores

        return _nomes_dos_descritores(componente).get(codigo, "")
    except Exception:
        return ""


def publica(item: Item, *, com_figura_url: bool = True) -> dict[str, Any]:
    """O que o aluno vê antes de responder: sem id do banco, gabarito, nível, nota."""
    q = item.questao
    return {
        "questao": item.chave,
        "componente": q.componente,
        "descritor": q.descritor_codigo,
        # O texto oficial do descritor, para o tooltip da sigla (spec 20261227-1608, R5). Sem dado de aluno.
        "descricao_do_descritor": descricao_do_descritor(q.componente, q.descritor_codigo),
        "texto_base": q.texto_base or "",
        "enunciado": q.enunciado,
        "alternativas": [{"letra": LETRAS[i], "texto": t} for i, t in enumerate(q.alternativas[: len(LETRAS)])],
        "figura": (f"/api/edutrilha/aluno/figura/{item.chave}.svg" if item.tem_figura and com_figura_url else None),
        "figura_descricao": q.figura_descricao or "",
    }
