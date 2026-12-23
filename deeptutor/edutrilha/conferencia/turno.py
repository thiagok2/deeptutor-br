"""A conferência de números dentro de um turno do loop (fork EduTrilha).

Ligada por ``context.metadata["conferir_numeros"] = {"rede": ..., "modo": "corrigir" | "registrar"}``, que o runtime
dos parceiros põe para os parceiros listados em ``mapa_parceiros_gestor.json`` (chave ``conferencia``).

- ``corrigir``: a resposta fica guardada até ser conferida; número sem fonte volta ao modelo uma vez (segunda chance);
  se continuar, a resposta sai com o aviso no fim.
- ``registrar``: só confere e registra (para medir falso alarme); a resposta sai como sem a conferência.

O material do turno é tudo o que foi ao modelo, menos o que o próprio modelo escreveu neste turno e a instrução da
segunda chance. Qualquer erro aqui vira log, e a resposta segue como sairia sem a conferência.
"""

from __future__ import annotations

import asyncio
from functools import lru_cache
import json
import logging
import os
from pathlib import Path
from typing import Any

from deeptutor.edutrilha.conferencia.numeros import INSTRUCAO, Redes, Resultado, aviso, conferir, instrucao

logger = logging.getLogger(__name__)

_MAPA = Path(__file__).resolve().parents[1] / "gestor" / "mapa_parceiros_gestor.json"
# Nome curto que o parceiro usa para a rede.
APELIDOS = {"Palmeira": "Palmeira dos Índios"}
# Só para testes locais: força o modo de todos os parceiros com conferência.
MODO_FORCADO = "DEEPTUTOR_CONFERENCIA_MODO"
# Só para testes locais: pasta onde cada conferência grava resposta, material e resultado.
DUMP = "DEEPTUTOR_CONFERENCIA_DUMP"


@lru_cache(maxsize=1)
def redes_de_alagoas() -> Redes:
    from deeptutor.edutrilha.gestor.busca import AMBIGUOS

    mapa = json.loads(_MAPA.read_text(encoding="utf-8"))
    return Redes([*mapa.get("municipios_al", []), "Alagoas"], AMBIGUOS, APELIDOS)


def ajuste_da_conferencia(partner_id: str, rede: str) -> dict[str, str] | None:
    """O que o runtime põe em ``metadata["conferir_numeros"]``; ``None`` para parceiro fora da lista."""
    try:
        conf = json.loads(_MAPA.read_text(encoding="utf-8")).get("conferencia") or {}
    except Exception:  # noqa: BLE001
        logger.warning("mapa_parceiros_gestor.json ilegível; sem conferência de números", exc_info=True)
        return None
    if partner_id not in (conf.get("parceiros") or []):
        return None
    modo = os.getenv(MODO_FORCADO) or conf.get("modo") or "corrigir"
    return {"rede": rede, "modo": modo if modo in ("corrigir", "registrar") else "corrigir"}


def _texto(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(str(p.get("text") or "") for p in content if isinstance(p, dict))
    return ""


class ConferenciaDoTurno:
    def __init__(self, ajuste: dict[str, Any], messages: list[dict[str, Any]], stream: Any, source: str, stage: str):
        self.rede = str(ajuste.get("rede") or "")
        self.modo = str(ajuste.get("modo") or "corrigir")
        self._messages = messages
        self._inicio = len(messages)
        self._stream = stream
        self._source = source
        self._stage = stage
        self._segunda_chance = False
        self._aviso = ""
        self._tarefas: list[asyncio.Task] = []
        self._ultima_resposta = ""
        self._passadas: list[dict[str, Any]] = []

    @classmethod
    def comecar(cls, context: Any, messages: list[dict[str, Any]], stream: Any, source: str, stage: str):
        metadata = context.metadata if isinstance(getattr(context, "metadata", None), dict) else {}
        ajuste = metadata.get("conferir_numeros")
        if not isinstance(ajuste, dict):
            return None
        return cls(ajuste, messages, stream, source, stage)

    @property
    def guarda_a_resposta(self) -> bool:
        return self.modo == "corrigir"

    def material(self) -> str:
        partes = []
        for i, msg in enumerate(self._messages):
            if i >= self._inicio and msg.get("role") == "assistant":
                continue
            texto = _texto(msg.get("content"))
            if INSTRUCAO in texto:
                texto = texto.split(INSTRUCAO, 1)[0]
            if texto.strip():
                partes.append(texto)
        return "\n".join(partes)

    def _registrar(self, resultado: Resultado, passada: int, acao: str) -> None:
        dados = {**resultado.resumo(), "passada": passada, "acao": acao, "modo": self.modo, "rede": self.rede}
        self._passadas.append(dados)
        logger.info("conferencia_numeros %s", json.dumps(dados, ensure_ascii=False))
        pasta = os.getenv(DUMP)
        if pasta:  # só em teste local: guarda resposta e material para ajustar a extração sem chamar o modelo
            try:
                destino = Path(pasta)
                destino.mkdir(parents=True, exist_ok=True)
                nome = f"{self.rede}-{id(self)}-{passada}.json".replace(" ", "_")
                (destino / nome).write_text(
                    json.dumps({**dados, "resposta": self._ultima_resposta, "material": self.material()}, ensure_ascii=False),
                    encoding="utf-8",
                )
            except Exception:  # noqa: BLE001
                logger.warning("dump da conferência falhou", exc_info=True)
        if self._stream is None:
            return
        try:
            tarefa = asyncio.get_running_loop().create_task(
                self._stream.progress(
                    "",
                    source=self._source,
                    stage=self._stage,
                    metadata={"trace_kind": "conferencia_numeros", "conferencia": dados},
                )
            )
            self._tarefas.append(tarefa)
        except RuntimeError:
            pass

    async def fechar(self) -> list[dict[str, Any]]:
        """Espera os eventos de trace pendentes e devolve o registro de cada passada."""
        if self._tarefas:
            await asyncio.gather(*self._tarefas, return_exceptions=True)
            self._tarefas.clear()
        return list(self._passadas)

    def instrucao_do_fim(self, resposta: str) -> str:
        """Chamada no fim de cada rodada final. Devolve a instrução da segunda chance ou ``""``."""
        if not resposta.strip():
            return ""
        self._ultima_resposta = resposta
        try:
            resultado = conferir(resposta, self.material(), rede=self.rede, redes=redes_de_alagoas())
        except Exception:  # noqa: BLE001 - a conferência nunca derruba a resposta
            logger.warning("conferência de números falhou", exc_info=True)
            return ""
        passada = 2 if self._segunda_chance else 1
        if not resultado.sem_fonte:
            self._registrar(resultado, passada, "ok")
            return ""
        if self.modo != "corrigir":
            self._registrar(resultado, passada, "registrado")
            return ""
        if not self._segunda_chance:
            self._segunda_chance = True
            self._registrar(resultado, passada, "segunda_chance")
            return instrucao(resultado)
        self._aviso = aviso(resultado)
        self._registrar(resultado, passada, "aviso")
        return ""

    def texto_final(self, resposta: str) -> str | None:
        """A resposta com o aviso, quando a segunda chance ainda tem número sem fonte; senão ``None``."""
        if not self._aviso:
            return None
        return f"{resposta.rstrip()}\n\n{self._aviso}"
