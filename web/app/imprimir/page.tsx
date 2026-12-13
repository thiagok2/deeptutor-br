"use client";

// EduTrilha: página limpa para imprimir a folha do aluno ou do professor.
import { useEffect, useState } from "react";

import MarkdownRenderer from "@/components/common/MarkdownRenderer";
import { CHAVE_IMPRESSAO, type Folha } from "@/lib/folhas-impressao";

export default function ImprimirPage() {
  const [folha, setFolha] = useState<Folha | null>(null);
  const [vazio, setVazio] = useState(false);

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
    <main style={{ maxWidth: 780, margin: "0 auto", padding: "24px 32px", background: "#fff", color: "#111" }}>
      <style>{`
        @media print { .nao-imprimir { display: none !important; } @page { margin: 16mm; } }
        /* o app trava a rolagem do body: a página rola por conta própria */
        .folha { position: fixed; inset: 0; overflow-y: auto; background: #fff; }
        @media print { .folha { position: static; overflow: visible; } }
      `}</style>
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
      <MarkdownRenderer content={folha.conteudo} variant="prose" className="text-[#111]" />
    </main>
    </div>
  );
}
