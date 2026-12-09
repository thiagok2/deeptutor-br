"use client";

/**
 * O livro que abre e folheia, do EduTrilha (`TrocandoDeEscola.tsx`). Só o
 * desenho; o movimento está em `livro.css`. O desenho não é lido por leitor de
 * tela: quem informa é o texto que o acompanha.
 */

import type { CSSProperties } from "react";
import "./livro.css";

/** Segundos até a capa terminar de abrir: as folhas só começam depois. */
const ABERTURA = 1.7;
/** Uma folha a cada tanto — o ritmo de quem lê, não de quem procura. */
const COMPASSO = 1.5;
const FOLHAS = [0, 1, 2];
/** As linhas de texto de uma página, em % da largura: um título e o corpo. */
const LINHAS = [58, 86, 78, 90, 70, 82, 64];

const MARCA = "/favicon.svg";
const LOGOTIPO = "/brand/logo.svg";

function Pagina({
  lado,
  className = "",
}: {
  lado: "esquerda" | "direita";
  className?: string;
}) {
  const direita = lado === "direita";
  return (
    <div
      className={`${direita ? "rounded-r-md" : "rounded-l-md"} overflow-hidden border border-slate-200 bg-white ${className}`}
    >
      <div
        className={`space-y-[5%] pt-[9%] ${direita ? "pr-[12%] pl-[14%]" : "pr-[14%] pl-[12%]"}`}
      >
        <div className="mb-[7%] flex items-center gap-[4%]">
          {/* eslint-disable-next-line @next/next/no-img-element -- SVG estático */}
          <img src={MARCA} alt="" className="w-[9%] opacity-80" />
          <span className="block h-1.5 w-[28%] rounded bg-[#bfdbfe]" />
        </div>
        {LINHAS.map((largura, i) => (
          <span
            key={i}
            className={`block rounded ${i === 0 ? "h-2 bg-slate-300" : "h-1.5 bg-slate-200"}`}
            style={{ width: `${largura}%` }}
          />
        ))}
      </div>
      <span
        className={`et-livro-sombra ${direita ? "et-livro-sombra-frente" : "et-livro-sombra-verso"} absolute inset-0`}
      />
    </div>
  );
}

export function LivroCarregando({
  className = "w-[min(32rem,88vw)]",
}: {
  className?: string;
}) {
  return (
    <div aria-hidden="true" className={`et-livro ${className}`}>
      <div className="relative aspect-[3/2] w-full" style={{ perspective: "1600px" }}>
        <div className="et-livro-miolo absolute inset-y-0 left-1/2 w-1/2 rounded-r-md">
          <Pagina lado="direita" className="absolute inset-0" />
        </div>

        {FOLHAS.map((i) => (
          <div
            key={i}
            className="et-livro-folha absolute inset-y-0 left-1/2 w-1/2"
            style={{ "--atraso": `${ABERTURA + i * COMPASSO}s` } as CSSProperties}
          >
            <Pagina lado="direita" className="et-livro-face absolute inset-0" />
            <Pagina
              lado="esquerda"
              className="et-livro-face et-livro-face-verso absolute inset-0"
            />
          </div>
        ))}

        <div className="et-livro-capa absolute inset-y-0 left-1/2 w-1/2">
          <div className="et-livro-face absolute inset-0 overflow-hidden rounded-r-lg bg-[#1d4ed8]">
            <span className="absolute inset-y-0 left-0 w-[6%] bg-[#1e3a8a]/70" />
            <div className="absolute inset-x-[14%] top-[14%] rounded-sm bg-[#eff6ff] px-[7%] py-[7%]">
              {/* eslint-disable-next-line @next/next/no-img-element -- SVG estático */}
              <img src={LOGOTIPO} alt="" className="w-full" />
            </div>
            {/* eslint-disable-next-line @next/next/no-img-element -- SVG estático */}
            <img
              src={MARCA}
              alt=""
              className="absolute bottom-[8%] right-[8%] w-[22%] opacity-25"
            />
            <span className="et-livro-sombra et-livro-sombra-frente absolute inset-0" />
          </div>
          <div className="et-livro-face et-livro-face-verso absolute inset-0 overflow-hidden rounded-l-lg border border-slate-200 bg-slate-100">
            {/* eslint-disable-next-line @next/next/no-img-element -- SVG estático */}
            <img
              src={MARCA}
              alt=""
              className="absolute left-1/2 top-1/2 w-[36%] -translate-x-1/2 -translate-y-1/2 opacity-10"
            />
            <span className="et-livro-sombra et-livro-sombra-verso absolute inset-0" />
          </div>
        </div>
      </div>
    </div>
  );
}
