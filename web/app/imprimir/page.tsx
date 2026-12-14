"use client";

// EduTrilha: página limpa para imprimir a folha do aluno ou do professor.
import { useEffect, useState } from "react";

import MarkdownRenderer from "@/components/common/MarkdownRenderer";
import { apiUrl, requestBlob } from "@/lib/api";
import { fetchAuthStatus } from "@/lib/auth";
import { ROTULO_PERFIL } from "@/features/edutrilha/identidade/useFicha";
import { CHAVE_IMPRESSAO, partirEmFiguras, type Folha } from "@/lib/folhas-impressao";

/** Figura de uma questão do banco: busca o SVG no servidor (com a sessão) e desenha como imagem isolada. */
function Figura({ id }: { id: string }) {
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
  if (!url) return <p className="nao-imprimir">Carregando figura…</p>;
  // eslint-disable-next-line @next/next/no-img-element
  return <img src={url} alt={`Figura da questão ${id}`} style={{ maxWidth: "100%", maxHeight: 280, margin: "8px 0", breakInside: "avoid" }} />;
}

export default function ImprimirPage() {
  const [folha, setFolha] = useState<Folha | null>(null);
  const [vazio, setVazio] = useState(false);
  // Quem imprimiu e quando: sai no rodapé de todas as páginas, para dividir a responsabilidade pelo material.
  const [rodape, setRodape] = useState("");

  useEffect(() => {
    let vivo = true;
    void fetchAuthStatus().then((st) => {
      if (!vivo) return;
      const nome = st?.display_name || st?.username || "";
      const perfil = st?.perfil ? ROTULO_PERFIL[st.perfil] ?? "" : "";
      const quando = new Date().toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
      setRodape(["Impresso por", [nome, perfil].filter(Boolean).join(" · ") || "usuário não identificado", "em " + quando].join(" "));
    });
    return () => {
      vivo = false;
    };
  }, []);

  useEffect(() => {
    try {
      const bruto = localStorage.getItem(CHAVE_IMPRESSAO);
      if (bruto) setFolha(JSON.parse(bruto) as Folha);
      else setVazio(true);
    } catch {
      setVazio(true);
    }
  }, []);

  if (vazio) return <p style={{ padding: 24 }}>Nada para imprimir. Volte à conversa e escolha a folha.</p>;
  if (!folha) return null;

  return (
    <div className="folha">
    <main className="conteudo-folha" style={{ maxWidth: 780, margin: "0 auto", padding: "24px 32px 48px", background: "transparent", color: "#111" }}>
      <style>{`
        @media print { .nao-imprimir { display: none !important; } @page { margin: 16mm; } }
        /* o app trava a rolagem do body: a página rola por conta própria */
        .folha { position: fixed; inset: 0; overflow-y: auto; background: #fff; }
        @media print { .folha { position: static; overflow: visible; } }
        /* marca-d'água e rodapé: elementos fixos se repetem em cada página impressa */
        .marca-dagua { position: fixed; inset: 0; z-index: 0; pointer-events: none; display: flex; align-items: center; justify-content: center; overflow: hidden; }
        .marca-dagua span { transform: rotate(-30deg); font-size: 110px; font-weight: 900; letter-spacing: 0.2em; color: rgba(30, 58, 138, 0.07); white-space: nowrap; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
        .rodape-impressao { position: fixed; left: 0; right: 0; bottom: 0; z-index: 2; padding: 4px 16px; font-size: 10.5px; color: #475569; border-top: 1px solid #cbd5e1; background: #fff; display: flex; justify-content: space-between; gap: 12px; }
        main.conteudo-folha { position: relative; z-index: 1; padding-bottom: 48px; }
      `}</style>
      <div className="marca-dagua" aria-hidden="true"><span>EDUTRILHA</span></div>
      <div className="rodape-impressao"><span>{rodape}</span><span>EduTrilha Tutor · material gerado com apoio de IA, revisar antes de usar</span></div>
      <div className="nao-imprimir" style={{ marginBottom: 16 }}>
        <button
          onClick={() => window.print()}
          style={{ padding: "8px 16px", border: "1px solid #888", borderRadius: 6, cursor: "pointer" }}
        >
          Imprimir
        </button>
      </div>
      <h1 style={{ fontSize: 22, fontWeight: 700, marginBottom: 4 }}>{folha.titulo}</h1>
      {folha.tipo === "aluno" ? (
        <p style={{ margin: "0 0 16px" }}>Nome: ______________________________ &nbsp; Turma: ________ &nbsp; Data: ___/___/_____</p>
      ) : folha.tipo === "professor" ? (
        <p style={{ margin: "0 0 16px", fontStyle: "italic" }}>Material do professor. Não distribuir aos alunos.</p>
      ) : (
        <p style={{ margin: "0 0 16px", fontStyle: "italic" }}>Material completo (inclui orientações ao professor). Confira antes de distribuir aos alunos.</p>
      )}
      {partirEmFiguras(folha.conteudo).map((parte, i) =>
        parte.figura ? (
          <Figura key={i} id={parte.figura} />
        ) : (
          <MarkdownRenderer key={i} content={parte.texto} variant="prose" className="text-[#111]" />
        ),
      )}
    </main>
    </div>
  );
}
