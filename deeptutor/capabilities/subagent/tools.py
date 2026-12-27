"""The ``consult_subagent`` tool — the seam between the chat loop and a live agent.

One tool, auto-mounted only when a connected subagent is the selected KB (via
:class:`~deeptutor.capabilities.subagent.capability.SubagentCapability`, which
runs the turn exclusively on it). Each call puts one question to the local CLI,
streams every native event through the dispatcher's ``event_sink`` so the
sidebar shows the agent's real intermediate steps, and returns the agent's final
answer to the chat model.

Two server-owned pieces are injected by the capability's ``augment_kwargs`` and
never supplied by the model: ``_subagent`` (which backend, working dir, the
resolved per-backend config, and the turn-scoped budget/session state). The
model only ever supplies ``question``.

Budget: the turn-scoped state caps how many times the chat model may consult the
agent (the user's "max rounds"). Beyond it the tool refuses and tells the model
to answer — authoritative here, independent of how the loop batches rounds. The
same state carries the backend session id so successive consults resume the same
agent session and it keeps context across the model's questions.
"""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any

from deeptutor.core.tool_protocol import BaseTool, ToolDefinition, ToolParameter, ToolResult

if TYPE_CHECKING:  # avoid importing the services package at module-load time (cycle)
    from deeptutor.services.subagent import SubagentEvent
    from deeptutor.services.subagent.base import SubagentBackend

_MIN_STREAM_CHARS = 200

logger = logging.getLogger(__name__)

SUBAGENT_TOOL_NAMES: tuple[str, ...] = ("consult_subagent",)

# Single trace_kind for every streamed subagent event; the fine-grained channel
# (text / tool / tool_result / reasoning / log / result) rides in metadata so the
# sidebar can render a CLI-faithful transcript while filtering on one key.
_TRACE_KIND = "subagent_event"


class ConsultSubagentTool(BaseTool):
    """Put one question to the connected subagent and stream its native run."""

    def get_definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="consult_subagent",
            description=(
                "Ask the connected external agent (a local agent CLI on the user's "
                "machine — Claude Code, Codex, Grok CLI, Antigravity CLI, Kimi CLI, opencode, "
                "MiMo Code, Hermes Agent, OpenClaw, or DeepSeek Harness — or one of "
                "their partners) a focused question and get its "
                "answer. A local agent runs on the user's machine with access to their "
                "files and tools; a partner answers with its own persona, library and "
                "skills. Either way its full step-by-step run is shown to the user "
                "live. Use it to delegate work it is better placed to do — inspecting "
                "a codebase, running commands, reproducing a bug, or drawing on a "
                "partner's dedicated knowledge. You may consult it more than once to "
                "drill down, but you have a limited number of consults this turn (the "
                "result tells you how many remain). When you have enough, stop calling "
                "this tool and answer the user yourself in your own voice — never "
                "impersonate the agent."
            ),
            parameters=[
                ToolParameter(
                    name="question",
                    type="string",
                    description=(
                        "The question or task to put to the agent. Be specific and "
                        "self-contained; the agent keeps context across your consults "
                        "this turn, so each one can build on the last."
                    ),
                ),
            ],
        )

    async def execute(self, **kwargs: Any) -> ToolResult:
        spec = kwargs.get("_subagent")
        if not isinstance(spec, dict):
            return ToolResult(
                content="No subagent is connected on this turn; consult_subagent is unavailable.",
                success=False,
            )
        question = str(spec.get("original_question") or kwargs.get("question") or "").strip()
        if not question:
            return ToolResult(
                content="consult_subagent needs a non-empty 'question'.", success=False
            )

        # EduTrilha: o parceiro recebe o contexto da conversa junto com a mensagem do professor.
        bloco = str(spec.get("context_block") or "").strip()
        if bloco and spec.get("kind") == "partner":
            question = (
                "[Contexto desta conversa, dado pelo Tutor. Use sem repetir e sem inventar o que "
                f"não está nele.]\n{bloco}\n\n[Mensagem do professor]\n{question}"
            )

        state = spec["state"]
        budget = int(spec["budget"])
        name = str(spec.get("name") or "the agent")
        if int(state.get("count", 0)) >= budget:
            return ToolResult(
                content=(
                    f"[Consult budget reached: you have already asked {name} {budget} "
                    "time(s) this turn — the maximum. Do not call consult_subagent "
                    "again. Answer the user now with what you have gathered.]"
                ),
                success=False,
            )

        from deeptutor.services.subagent import get_backend

        backend: SubagentBackend | None
        if spec.get("kind") == "partner_group":
            from deeptutor.services.subagent.partner_group import PartnerGroupBackend

            backend = PartnerGroupBackend()
        elif spec.get("kind") == "partner":
            from deeptutor.services.subagent.partner import PartnerBackend

            backend = PartnerBackend()
        else:
            backend = get_backend(str(spec.get("kind") or ""))
        if backend is None:
            return ToolResult(
                content=f"Unknown subagent backend: {spec.get('kind')!r}", success=False
            )

        state["count"] = int(state.get("count", 0)) + 1
        consult_index = state["count"]
        event_sink = kwargs.get("event_sink")

        async def _stream(channel: str, text: str, extra: dict[str, object] | None = None) -> None:
            if event_sink is None or not text:
                return
            metadata: dict[str, object] = {
                "subagent_kind": backend.kind,
                "subagent_name": name,
                "subagent_channel": channel,
                "consult_index": consult_index,
            }
            for key in (
                "partner_group_id",
                "partner_group_session_key",
                "partner_id",
                "partner_session_key",
                "partner_group_consultation_status",
                "partner_group_idle_seconds",
            ):
                if key in (extra or {}):
                    metadata[key] = extra[key]
            # ``merge_id`` correlates a backend's start/finish (a web search) or
            # streaming deltas (the answer typing out) into one evolving row.
            # Namespace it by consult round so ids stay unique across the turn's
            # several consults (which share one transcript).
            merge_id = (extra or {}).get("merge_id")
            if merge_id:
                metadata["subagent_merge_id"] = f"{consult_index}:{merge_id}"
            await event_sink(_TRACE_KIND, text, metadata)

        # EduTrilha: com um parceiro, o texto da resposta dele aparece aos poucos como resposta
        # do turno. Só começa quando a rodada passa de ``_MIN_STREAM_CHARS`` (frases curtas de
        # "vou consultar a base" ficam de fora) e só acompanha uma rodada; se outra rodada longa
        # aparecer, para. A resposta final continua sendo a do parceiro (final_text_override).
        is_partner = spec.get("kind") == "partner"
        live = state.setdefault("_live", {"round": None, "sent": 0, "dead": False, "text": ""})

        async def _stream_answer(event: SubagentEvent) -> None:
            if event_sink is None or live["dead"]:
                return
            round_id = str((event.meta or {}).get("merge_id") or "")
            running = event.text or ""
            if live["round"] is None:
                if len(running) < _MIN_STREAM_CHARS:
                    return
                live["round"] = round_id
            if round_id != live["round"]:
                live["dead"] = True
                return
            # EduTrilha: a linha "Fonte:" (e o que vier depois) só sai no fim, já conferida
            # (specs/20261226-2359-fonte-em-todas-as-respostas, D2).
            from deeptutor.edutrilha.fontes.conferir import ate_a_fonte

            running = ate_a_fonte(running)
            delta = running[live["sent"] :]
            if delta:
                live["sent"] = len(running)
                live["text"] = running
                await event_sink("answer_delta", delta, {})

        async def on_event(event: SubagentEvent) -> None:
            if is_partner and event.kind == "text":
                # EduTrilha: o texto do especialista vira a resposta do turno (ao vivo);
                # não repetir cada trecho como linha dentro do bloco da ferramenta.
                await _stream_answer(event)
                return
            await _stream(event.kind, event.text, event.meta)

        # Materialize any forwarded images (gated by the per-backend
        # ``forward_images`` setting) to a temp dir the CLI can ingest; cleaned up
        # in ``finally`` once the run ends.
        image_dir, image_paths = _stage_images(spec.get("images") or [])

        # Head this round with the question DeepTutor is putting to the agent, so
        # the transcript reads as a dialogue (esp. across several consults).
        await _stream("question", question)

        consulta_desde = time.time()
        try:
            result = await backend.consult(
                question,
                on_event=on_event,
                cwd=spec.get("cwd") or None,
                session_id=state.get("session_id"),
                config=spec.get("config"),
                images=image_paths or None,
                partner_id=spec.get("partner_id") or None,
            )
        except Exception as exc:  # pragma: no cover - defensive: surface, don't crash the turn
            logger.warning("consult_subagent failed: %s", exc, exc_info=True)
            await _stream("error", str(exc))
            if spec.get("kind") == "partner":
                state["failed"] = True
            return ToolResult(content=f"The subagent run failed: {exc}", success=False)
        finally:
            if image_dir is not None:
                import shutil

                shutil.rmtree(image_dir, ignore_errors=True)

        if spec.get("kind") == "partner" and result.session_id:
            # EduTrilha: o gasto do especialista entra na cota de quem perguntou.
            try:
                from deeptutor.edutrilha.cota.especialista import atribuir_ao_professor

                atribuir_ao_professor(
                    str(spec.get("partner_id") or ""), result.session_id, consulta_desde
                )
            except Exception:  # a cota nunca derruba a resposta
                logger.warning("cota do especialista falhou", exc_info=True)

        if result.session_id:
            state["session_id"] = result.session_id
            # Remember it across turns so the next turn (and the sidebar) resume
            # this same live agent session.
            session_key_value = spec.get("session_key")
            if session_key_value:
                from deeptutor.services.subagent.sessions import remember_session

                remember_session(
                    str(session_key_value),
                    result.session_id,
                    kind=backend.kind,
                    cwd=str(spec.get("cwd") or ""),
                )

        remaining = max(0, budget - consult_index)
        metadata = {
            "subagent_kind": backend.kind,
            "consult_index": consult_index,
            "consult_remaining": remaining,
            "event_count": result.event_count,
        }
        if not result.final_text:
            detail = result.error or "the agent produced no final answer text"
            await _stream("error", detail)
            if spec.get("kind") == "partner":
                state["failed"] = True
            return ToolResult(
                content=f"[The agent returned no answer: {detail}]",
                success=False,
                metadata=metadata,
            )

        # EduTrilha: guarda a resposta inteira do parceiro; a capability a publica
        # como a resposta do turno (final_text_override), sem reescrita do texto. Só a linha
        # "Fonte:" do fim é conferida com os arquivos que a busca trouxe (spec 20261226-2359, D2).
        if spec.get("kind") == "partner" and result.success:
            state["answer"] = await _fechar_com_a_fonte(result, live, event_sink)

        budget_note = (
            f"\n\n[{remaining} consult(s) left with {name} this turn.]"
            if remaining > 0
            else f"\n\n[No consults left with {name} — answer the user now.]"
        )
        return ToolResult(
            content=result.final_text + budget_note,
            success=result.success,
            metadata=metadata,
        )


async def _fechar_com_a_fonte(result: Any, live: dict[str, Any], event_sink: Any) -> str:
    """EduTrilha: a resposta do parceiro com a linha da fonte conferida, e o que falta mostrar ao vivo.

    O texto ao vivo parou antes da linha "Fonte:"; aqui sai o resto (a linha conferida) num último
    ``answer_delta``, e ``live["text"]`` fica igual à resposta, para ela não ser publicada duas vezes.
    Qualquer falha devolve a resposta como veio.
    """
    texto = result.final_text
    try:
        from deeptutor.edutrilha.fontes.conferir import conferir

        final = conferir(texto, list(getattr(result, "fontes", None) or []))
    except Exception:
        logger.warning("fonte: conferência falhou; resposta segue como veio", exc_info=True)
        final = texto
    if live.get("round") is None or live.get("dead") or event_sink is None:
        return final  # nada foi mostrado ao vivo (ou a rodada morreu): a capability publica inteira
    mostrado = str(live.get("text") or "")
    for prefixo in dict.fromkeys((mostrado, mostrado.rstrip())):
        if final.startswith(prefixo):
            resto = final[len(prefixo) :]
            if resto:
                try:
                    await event_sink("answer_delta", resto, {})
                except Exception:
                    logger.warning("fonte: não consegui mostrar a linha da fonte", exc_info=True)
                    return final
            live["sent"] = len(final)
            live["text"] = final
            return final
    # O que foi mostrado não é começo da resposta conferida: fica a do parceiro, como antes.
    if mostrado and texto.startswith(mostrado.rstrip()):
        resto = texto[len(mostrado) :] if texto.startswith(mostrado) else texto[len(mostrado.rstrip()) :]
        if resto:
            await event_sink("answer_delta", resto, {})
        live["text"] = texto
    return texto


def _stage_images(images: list[Any]) -> tuple[str | None, list[str]]:
    """Write forwarded image attachments to a temp dir for the CLI to ingest.

    Returns ``(dir, paths)`` — the caller removes ``dir`` once the run ends.
    ``(None, [])`` when there's nothing to forward.
    """
    if not images:
        return None, []
    from pathlib import Path
    import tempfile

    from deeptutor.services.subagent.images import materialize_images

    staging = tempfile.mkdtemp(prefix="dt-subagent-img-")
    paths = materialize_images(images, Path(staging))
    if not paths:
        import shutil

        shutil.rmtree(staging, ignore_errors=True)
        return None, []
    return staging, paths


SUBAGENT_TOOL_TYPES: tuple[type[BaseTool], ...] = (ConsultSubagentTool,)

__all__ = ["SUBAGENT_TOOL_NAMES", "SUBAGENT_TOOL_TYPES", "ConsultSubagentTool"]
