"use client";

/**
 * fork (EduTrilha): "🔗 Link e QR Code" na página do quiz (specs/20261227-1532-ajustes-do-acompanhamento, D9).
 * O link leva o aluno à entrada com o código da turma já preenchido; depois do nome, o quiz abre sozinho.
 * O QR vem do servidor em SVG; sem o pacote `qrcode` lá (501), a janela mostra só o link.
 */

import { useEffect, useRef, useState } from "react";

import { ErroDaPratica, linkDoQuiz, professor, quizProfessor } from "../api";

type Estado =
  | { tipo: "carregando" }
  | { tipo: "sem_codigo" }
  | { tipo: "erro"; mensagem: string }
  | { tipo: "pronto"; link: string; codigo: string; svg: string | null };

const botao =
  "rounded-lg border border-slate-300 bg-white px-2.5 py-1 text-[12.5px] text-slate-700 hover:bg-slate-50 disabled:opacity-50";

/** O SVG vai num `<img>` (data URL): assim nada do arquivo roda na página. */
function srcDoSvg(svg: string): string {
  return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
}

export function LinkDoQuiz({ turmaId, quizId, nome }: { turmaId: string; quizId: string; nome: string }) {
  const [aberto, setAberto] = useState(false);
  const [cheia, setCheia] = useState(false);
  const [estado, setEstado] = useState<Estado>({ tipo: "carregando" });
  const [copiado, setCopiado] = useState(false);
  const gatilho = useRef<HTMLButtonElement>(null);
  const fechar = useRef<HTMLButtonElement>(null);

  function abrir() {
    setAberto(true);
    setCopiado(false);
    setEstado({ tipo: "carregando" });
    const origem = window.location.origin;
    professor
      .turma(turmaId)
      .then(async (t) => {
        if (!t.codigo) return setEstado({ tipo: "sem_codigo" });
        const link = linkDoQuiz(origem, t.codigo.codigo, quizId);
        let svg: string | null = null;
        try {
          svg = await quizProfessor.qr(quizId, origem);
        } catch (x) {
          if (x instanceof ErroDaPratica && x.status === 409) return setEstado({ tipo: "sem_codigo" });
          svg = null; // sem QR (ex.: 501), o link basta
        }
        setEstado({ tipo: "pronto", link, codigo: t.codigo.codigo, svg });
      })
      .catch((x) => setEstado({ tipo: "erro", mensagem: x instanceof ErroDaPratica ? x.message : "Algo deu errado." }));
  }

  function sair() {
    setAberto(false);
    setCheia(false);
    gatilho.current?.focus();
  }

  useEffect(() => {
    if (!aberto) return;
    fechar.current?.focus();
    const tecla = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      if (cheia) setCheia(false);
      else {
        setAberto(false);
        gatilho.current?.focus();
      }
    };
    window.addEventListener("keydown", tecla);
    return () => window.removeEventListener("keydown", tecla);
  }, [aberto, cheia]);

  async function copiar(link: string) {
    try {
      await navigator.clipboard.writeText(link);
      setCopiado(true);
    } catch {
      setCopiado(false);
    }
  }

  return (
    <>
      <button ref={gatilho} type="button" className={`${botao} font-semibold text-[#1d4ed8]`} onClick={abrir}>
        🔗 Link e QR Code
      </button>
      {aberto && !cheia ? (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4"
          onMouseDown={(e) => {
            if (e.target === e.currentTarget) sair();
          }}
        >
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="link-do-quiz-titulo"
            className="w-full max-w-md rounded-2xl bg-white p-5 shadow-xl"
          >
            <div className="flex items-start justify-between gap-3">
              <h2 id="link-do-quiz-titulo" className="text-[17px] font-bold text-slate-900">
                Link e QR Code do quiz
              </h2>
              <button ref={fechar} type="button" className={botao} onClick={sair}>
                Fechar
              </button>
            </div>
            <p className="mt-1 text-[13px] text-slate-500">
              O aluno abre o link (ou lê o QR com a câmera), toca no nome e cai direto no quiz.
            </p>
            {estado.tipo === "carregando" ? <p className="mt-4 text-slate-500">Preparando o link…</p> : null}
            {estado.tipo === "erro" ? (
              <p role="alert" className="mt-4 rounded-lg bg-rose-50 px-3 py-2 text-rose-800">
                {estado.mensagem}
              </p>
            ) : null}
            {estado.tipo === "sem_codigo" ? (
              <p role="alert" className="mt-4 rounded-lg bg-amber-50 px-3 py-2 text-amber-900">
                A turma não tem código ativo. Gere um código na prática da turma e volte aqui.
              </p>
            ) : null}
            {estado.tipo === "pronto" ? (
              <>
                {estado.svg ? (
                  // eslint-disable-next-line @next/next/no-img-element -- SVG gerado na hora, sem otimização a fazer
                  <img
                    src={srcDoSvg(estado.svg)}
                    alt={`QR Code do quiz ${nome}`}
                    className="mx-auto mt-4 aspect-square w-64 max-w-full"
                  />
                ) : (
                  <p className="mt-4 text-[13px] text-slate-500">O QR Code não está disponível agora; use o link.</p>
                )}
                <p className="mt-3 text-center text-[13px] text-slate-600">
                  Código da turma: <span className="font-mono font-semibold tracking-widest">{estado.codigo}</span>
                </p>
                <div className="mt-3 flex items-center gap-2">
                  <input
                    readOnly
                    value={estado.link}
                    aria-label="Link do quiz"
                    onFocus={(e) => e.currentTarget.select()}
                    className="min-w-0 flex-1 rounded-lg border border-slate-300 px-2 py-1.5 text-[12.5px] text-slate-700"
                  />
                  <button type="button" className={botao} onClick={() => void copiar(estado.link)}>
                    {copiado ? "Copiado!" : "Copiar"}
                  </button>
                </div>
                {estado.svg ? (
                  <button type="button" className={`${botao} mt-3 w-full py-2`} onClick={() => setCheia(true)}>
                    Abrir em tela cheia
                  </button>
                ) : null}
              </>
            ) : null}
          </div>
        </div>
      ) : null}
      {aberto && cheia && estado.tipo === "pronto" && estado.svg ? (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={`QR Code do quiz ${nome} em tela cheia`}
          className="fixed inset-0 z-50 flex flex-col items-center justify-center gap-4 bg-white p-6"
        >
          <p className="text-[clamp(20px,3vw,34px)] font-bold text-slate-900">{nome}</p>
          {/* eslint-disable-next-line @next/next/no-img-element -- SVG gerado na hora */}
          <img src={srcDoSvg(estado.svg)} alt="QR Code do quiz" className="aspect-square h-[min(70vh,90vw)]" />
          <p className="text-[clamp(16px,2.2vw,26px)] text-slate-700">
            Ou entre em <span className="font-semibold">{window.location.host}/aluno</span> com o código{" "}
            <span className="font-mono font-bold tracking-widest">{estado.codigo}</span>
          </p>
          <button type="button" className={botao} onClick={() => setCheia(false)}>
            Voltar
          </button>
        </div>
      ) : null}
    </>
  );
}
