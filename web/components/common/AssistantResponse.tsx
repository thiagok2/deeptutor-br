"use client";

import { Fragment, memo, useMemo } from "react";
import { Printer } from "lucide-react";
import { FiguraDaQuestao } from "@/features/edutrilha/impressao/FiguraDaQuestao";
import { pedacosDaFonte, separarFonte } from "@/features/edutrilha/fonteDaResposta";
import { temPagina } from "@/features/edutrilha/fontes/fontes";
import Tooltip from "@/shared/ui/Tooltip";

import MarkdownRenderer from "@/components/common/MarkdownRenderer";
import ModelThinkingCard from "@/components/common/ModelThinkingCard";
import { useReading } from "@/context/ReadingContext";
import { contentLang } from "@/lib/content-lang";
import type { StreamEvent } from "@/features/chat/model/protocol";
import {
  hasVisibleMarkdownContent,
  repairChineseEmphasis,
  repairMalformedStrongEmphasis,
  stripArtifactAnnotations,
} from "@/lib/markdown-display";
import {
  linkifyLocatorCitations,
  verifiedReadingLocators,
} from "@/lib/reading-citations";
import { linkifyMediaTimestamps } from "@/lib/reading-media-citations";
import { parseModelThinkingSegments } from "@/lib/think-segments";
import {
  abrirImpressao,
  extrairFolhas,
  partirEmFiguras,
  MIN_CARACTERES_PARA_IMPRIMIR,
  respostaInteira,
} from "@/lib/folhas-impressao";
import { useSmoothStreamText } from "@/hooks/useSmoothStreamText";
import { AnswerCard } from "@/features/chat/inline-answers/AnswerCard";
import {
  splitAnswerMarkers,
  type AnswerMarkerPart,
} from "@/features/chat/inline-answers/markers";

/** The prose immediately before the marker, for the collapsed answer chip. */
function precedingQuestion(parts: AnswerMarkerPart[], index: number): string {
  for (let cursor = index - 1; cursor >= 0; cursor -= 1) {
    const part = parts[cursor];
    if (part.type !== "text") continue;
    const paragraphs = part.content.trim().split(/\n\s*\n/).filter(Boolean);
    const candidate = paragraphs[paragraphs.length - 1];
    if (candidate?.trim()) {
      return candidate
        .replace(/[*_`#>]/g, "")
        .replace(/\s+/g, " ")
        .trim()
        .slice(0, 160);
    }
  }
  return "";
}

interface AssistantResponseProps {
  content: string;
  className?: string;
  /**
   * When true, the renderer drives the visible text through a rAF
   * typewriter (``useSmoothStreamText``) so the markdown grows at a
   * steady, frame-aligned pace even when the upstream LLM emits
   * uneven chunks. Pass ``false`` for completed turns and any non-
   * streaming surface — the hook short-circuits to a pass-through
   * in that case.
   */
  isStreaming?: boolean;
  readingMaterialId?: string;
  readingMaterialRevision?: number;
  events?: StreamEvent[];
  language?: string;
  /** Assistant message id, used to anchor inline answer cards and their chips. */
  messageId?: number;
}

function AssistantResponseImpl({
  content,
  className = "text-[16px] leading-[1.75]",
  isStreaming = false,
  readingMaterialId,
  readingMaterialRevision,
  events,
  language,
  messageId,
}: AssistantResponseProps) {
  const displayContent = useSmoothStreamText(content, isStreaming);
  // A locator becomes interactive only when this turn's persisted reading-tool
  // events prove it belongs to the material that was open for the turn. The
  // currently open material is used only for an extra range check; it never
  // supplies identity for a historical answer.
  const { material } = useReading();
  const verifiedLocators = useMemo(
    () =>
      verifiedReadingLocators(
        events,
        readingMaterialId,
        readingMaterialRevision,
      ),
    [events, readingMaterialId, readingMaterialRevision],
  );
  const citedContent = useMemo(() => {
    if (
      material?.unit === "segment" &&
      (!readingMaterialId || material.material_id === readingMaterialId) &&
      (!readingMaterialRevision ||
        material.revision === readingMaterialRevision)
    ) {
      return linkifyMediaTimestamps(displayContent);
    }
    return readingMaterialId && verifiedLocators.size > 0
      ? linkifyLocatorCitations(displayContent, {
          materialId: readingMaterialId,
          materialRevision: readingMaterialRevision,
          allowedLocators: verifiedLocators,
          ...(material?.material_id === readingMaterialId &&
          (!readingMaterialRevision ||
            material.revision === readingMaterialRevision)
            ? { maxLocator: material.unit_count }
            : {}),
        })
      : displayContent;
  }, [
    displayContent,
    material,
    readingMaterialId,
    readingMaterialRevision,
    verifiedLocators,
  ]);
  const segments = useMemo(
    () => parseModelThinkingSegments(stripArtifactAnnotations(citedContent)),
    [citedContent],
  );

  // Decide whether the message has anything worth rendering. We consider both
  // ordinary markdown segments and model-thinking blocks: a turn that only
  // ever produced a <think> scratchpad should still render the collapsed card
  // instead of dropping the assistant bubble entirely.
  const hasRenderableSegment = useMemo(() => {
    return segments.some((segment) => {
      if (segment.kind === "think") return segment.content.trim().length > 0;
      return splitAnswerMarkers(segment.content).some(
        (part) => part.type === "answer" || hasVisibleMarkdownContent(part.content),
      );
    });
  }, [segments]);

  // EduTrilha: botões para imprimir a folha do aluno / do professor.
  const folhas = useMemo(
    () => (isStreaming ? [] : extrairFolhas(content)),
    [content, isStreaming],
  );
  // Imprimir está sempre disponível numa resposta de verdade (não em cumprimentos).
  const podeImprimir =
    !isStreaming && content.trim().length >= MIN_CARACTERES_PARA_IMPRIMIR;

  if (!hasRenderableSegment) return null;

  // role="article" lets screen-reader users locate each assistant turn as a
  // structured landmark. aria-live="polite" + aria-atomic="false" announces
  // streamed-in content as the user pauses, without re-reading the whole
  // bubble each token. Together this is the minimal pattern that turns a
  // silent stream into an audible one. ``lang`` scopes the reply's language
  // to the message text so the ``:lang()`` CJK font stacks in globals.css
  // apply to chat prose without touching surrounding chrome.
  return (
    <div
      role="article"
      aria-live="polite"
      aria-atomic="false"
      className={className}
      lang={contentLang(language)}
    >
      {segments.map((segment, index) => {
        if (segment.kind === "think") {
          return (
            <ModelThinkingCard
              key={`think-${index}`}
              content={segment.content}
              closed={segment.closed}
            />
          );
        }
        const repairedContent = isStreaming
          ? repairMalformedStrongEmphasis(segment.content)
          : repairChineseEmphasis(
              repairMalformedStrongEmphasis(segment.content),
              language,
            );

        const parts = splitAnswerMarkers(repairedContent);
        if (
          !parts.some(
            (part) =>
              part.type === "answer" || hasVisibleMarkdownContent(part.content),
          )
        ) {
          return <Fragment key={`text-${index}`} />;
        }

        return (
          <Fragment key={`text-${index}`}>
            {parts.map((part, partIndex) =>
              part.type === "answer" ? (
                <AnswerCard
                  key={`answer-${index}-${partIndex}-${part.id}`}
                  messageId={messageId}
                  questionId={part.id}
                  question={precedingQuestion(parts, partIndex)}
                  disabled={isStreaming || messageId === undefined}
                />
              ) : hasVisibleMarkdownContent(part.content) ? (
                // EduTrilha: as linhas [[figura:ID]] do banco de questões viram a imagem também na conversa.
                partirEmFiguras(part.content).map((trecho, k) =>
                  trecho.figura ? (
                    <FiguraDaQuestao key={`fig-${index}-${partIndex}-${k}`} id={trecho.figura} />
                  ) : hasVisibleMarkdownContent(trecho.texto) ? (
                    (() => {
                      // EduTrilha: a linha "Fonte: ..." do fim fica menor e sem serifa, com menos destaque.
                      const { corpo, fonte } = separarFonte(trecho.texto);
                      return (
                        <Fragment key={`text-${index}-${partIndex}-${k}`}>
                          {hasVisibleMarkdownContent(corpo) ? (
                            <MarkdownRenderer
                              content={corpo}
                              variant="prose"
                              learningTextSize={16}
                              className="text-[var(--foreground)]"
                            />
                          ) : null}
                          {fonte ? (
                            <p className="et-fonte-da-resposta mt-3 font-sans text-[12px] leading-[1.5] text-[var(--muted-foreground)]">
                              {pedacosDaFonte(fonte, temPagina).map((p, j) =>
                                "href" in p ? (
                                  <a
                                    key={j}
                                    href={p.href}
                                    target="_blank"
                                    rel="noopener"
                                    title="Abrir a fonte em outra aba"
                                    className="underline decoration-[var(--muted-foreground)]/40 underline-offset-2 hover:text-[var(--foreground)] hover:decoration-current"
                                  >
                                    {p.arquivo}
                                  </a>
                                ) : (
                                  <Fragment key={j}>{p.texto}</Fragment>
                                ),
                              )}
                            </p>
                          ) : null}
                        </Fragment>
                      );
                    })()
                  ) : null,
                )
              ) : null,
            )}
          </Fragment>
        );
      })}
      {podeImprimir && folhas.length === 0 && (
        // Resposta sem folhas: impressão genérica, discreta (não é material de sala).
        <div className="mt-3 flex justify-end print:hidden">
          {/* Só o ícone (pedido de 24/12); o nome vem no Tooltip e no aria-label. */}
          <Tooltip label="Imprimir esta resposta" side="top">
            <button
              type="button"
              aria-label="Imprimir esta resposta"
              onClick={() => abrirImpressao(respostaInteira(content))}
              className="inline-flex h-8 w-8 items-center justify-center rounded-lg text-[var(--muted-foreground)] transition hover:bg-[var(--muted)] hover:text-[var(--foreground)]"
            >
              <Printer size={16} aria-hidden />
            </button>
          </Tooltip>
        </div>
      )}
      {podeImprimir && folhas.length > 0 && (
        <div className="mt-6 rounded-2xl border-2 border-[var(--primary)]/40 bg-[var(--primary)]/[0.06] p-4 print:hidden">
          <div className="mb-3 flex items-center gap-2 text-[15px] font-semibold text-[var(--foreground)]">
            <Printer size={20} aria-hidden />
            Material pronto para imprimir
          </div>
          <div className="flex flex-wrap gap-3">
            {(["aluno", "professor"] as const).map((tipo) => {
              const f = folhas.find((x) => x.tipo === tipo);
              const base =
                "flex min-w-[220px] flex-1 items-center gap-3 rounded-xl px-5 py-4 text-left shadow-md transition focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--ring)]";
              const titulo = tipo === "aluno" ? "Folha do aluno" : "Folha do professor";
              if (!f) {
                // A folha do aluno nunca vai sozinha: se o gabarito não veio, o botão avisa em vez de sumir.
                return (
                  <div
                    key={tipo}
                    className={`${base} cursor-not-allowed border-2 border-dashed border-[var(--primary)]/40 text-[var(--muted-foreground)] shadow-none`}
                  >
                    <Printer size={28} aria-hidden className="shrink-0 opacity-50" />
                    <span className="flex flex-col">
                      <span className="text-[17px] font-bold leading-tight">{titulo}</span>
                      <span className="text-[12.5px] font-medium">
                        Não veio nesta resposta. Peça: &ldquo;inclua a folha do professor com gabarito&rdquo;
                      </span>
                    </span>
                  </div>
                );
              }
              return (
                <button
                  key={tipo}
                  type="button"
                  onClick={() => abrirImpressao(f)}
                  className={
                    tipo === "aluno"
                      ? `${base} bg-[var(--primary)] text-[var(--primary-foreground)] hover:-translate-y-0.5 hover:shadow-lg`
                      : `${base} border-2 border-[var(--primary)] bg-[var(--background)] text-[var(--primary)] hover:-translate-y-0.5 hover:bg-[var(--primary)]/10 hover:shadow-lg`
                  }
                >
                  <Printer size={28} aria-hidden className="shrink-0" />
                  <span className="flex flex-col">
                    <span className="text-[17px] font-bold leading-tight">{titulo}</span>
                    <span className="text-[12.5px] font-medium opacity-85">
                      {tipo === "aluno" ? "Para entregar à turma, sem gabarito" : "Com gabarito e resolução"}
                    </span>
                  </span>
                </button>
              );
            })}
            <button
              type="button"
              onClick={() => abrirImpressao(respostaInteira(content))}
              className="self-center rounded-lg px-3 py-2 text-[13px] font-medium text-[var(--muted-foreground)] underline underline-offset-2 transition hover:text-[var(--foreground)]"
            >
              Imprimir tudo
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

// Memoize so completed messages don't re-parse markdown when an
// unrelated streaming sibling updates the parent — the streaming
// message gets a fresh ``msg.content`` per delta and re-renders
// naturally, but every other bubble keeps its previous render output.
const AssistantResponse = memo(AssistantResponseImpl);
AssistantResponse.displayName = "AssistantResponse";
export default AssistantResponse;
