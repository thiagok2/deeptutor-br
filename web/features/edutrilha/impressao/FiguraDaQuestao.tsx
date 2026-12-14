"use client";

// EduTrilha: figura de uma questão do banco (SVG validado no servidor), na conversa e na impressão.
import { useEffect, useState } from "react";

import { apiUrl, requestBlob } from "@/lib/api";

/** Busca o SVG no servidor (com a sessão) e desenha como imagem isolada. */
export function FiguraDaQuestao({ id, naImpressao = false }: { id: string; naImpressao?: boolean }) {
  const [url, setUrl] = useState<string | null>(null);
  const [erro, setErro] = useState(false);
  useEffect(() => {
    let objeto: string | null = null;
    let vivo = true;
    requestBlob(apiUrl(`/api/edutrilha/contexto/figura/${encodeURIComponent(id)}.svg`))
      .then((b) => {
        if (!vivo) return;
        objeto = URL.createObjectURL(b);
        setUrl(objeto);
      })
      .catch(() => vivo && setErro(true));
    return () => {
      vivo = false;
      if (objeto) URL.revokeObjectURL(objeto);
    };
  }, [id]);
  if (erro) return <p style={{ fontStyle: "italic" }}>[Figura da questão {id} indisponível]</p>;
  if (!url) return <p className={naImpressao ? "nao-imprimir" : "text-[13px] opacity-60"}>Carregando figura…</p>;
  // eslint-disable-next-line @next/next/no-img-element
  return (
    <img
      src={url}
      alt={`Figura da questão ${id}`}
      style={{ maxWidth: "100%", maxHeight: naImpressao ? 280 : 320, margin: "8px 0", breakInside: "avoid", background: "#fff", borderRadius: 6 }}
    />
  );
}
