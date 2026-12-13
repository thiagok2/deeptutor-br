/**
 * Ilustração de fundo da Home: uma sala de aula com alunos felizes, bem suave.
 * Fica atrás de tudo, sem interação, continua (mais suave) durante a conversa e esmaece nas bordas para não
 * disputar atenção com o campo de mensagem. Para trocar a arte, substitua `public/edutrilha/fundo-sala.svg`.
 */
export default function FundoEducacional({ suave = false }: { suave?: boolean }) {
  return (
    <div aria-hidden="true" className="pointer-events-none absolute inset-0 -z-10 select-none overflow-hidden">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src="/edutrilha/fundo-sala.svg"
        alt=""
        draggable={false}
        className={`absolute bottom-0 left-1/2 w-[min(1500px,100%)] -translate-x-1/2 ${suave ? "opacity-[0.16] dark:opacity-[0.06]" : "opacity-[0.28] dark:opacity-[0.10]"}`}
        style={{
          // some nas bordas e no alto: a atenção continua no centro
          maskImage:
            "linear-gradient(to top, black 0%, black 22%, transparent 58%), linear-gradient(to right, transparent 0%, black 18%, black 82%, transparent 100%)",
          WebkitMaskImage:
            "linear-gradient(to top, black 0%, black 22%, transparent 58%), linear-gradient(to right, transparent 0%, black 18%, black 82%, transparent 100%)",
          maskComposite: "intersect",
          WebkitMaskComposite: "source-in",
        }}
      />
    </div>
  );
}
