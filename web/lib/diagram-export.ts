/** Baixar e imprimir diagramas já desenhados na tela (SVG). */

export function findSvg(root: ParentNode | null | undefined): SVGSVGElement | null {
  return root ? root.querySelector("svg") : null;
}

function sizeOf(svg: SVGSVGElement): { w: number; h: number } {
  const vb = svg.viewBox?.baseVal;
  if (vb && vb.width > 0 && vb.height > 0) return { w: vb.width, h: vb.height };
  const box = svg.getBoundingClientRect();
  return { w: Math.max(1, box.width), h: Math.max(1, box.height) };
}

/** Cópia autônoma do SVG: com tamanho fixo e namespace, para abrir fora da página. */
export function svgToString(svg: SVGSVGElement): string {
  const clone = svg.cloneNode(true) as SVGSVGElement;
  const { w, h } = sizeOf(svg);
  clone.setAttribute("xmlns", "http://www.w3.org/2000/svg");
  clone.setAttribute("width", String(Math.round(w)));
  clone.setAttribute("height", String(Math.round(h)));
  clone.style.maxWidth = "none";
  return new XMLSerializer().serializeToString(clone);
}

function saveBlob(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function downloadSvg(svg: SVGSVGElement, name = "diagrama") {
  saveBlob(new Blob([svgToString(svg)], { type: "image/svg+xml;charset=utf-8" }), `${name}.svg`);
}

/** PNG em alta resolução com fundo branco. Falha (rejeita) se o navegador bloquear o desenho. */
export async function downloadPng(svg: SVGSVGElement, name = "diagrama") {
  const { w, h } = sizeOf(svg);
  const scale = 2;
  const url = URL.createObjectURL(
    new Blob([svgToString(svg)], { type: "image/svg+xml;charset=utf-8" }),
  );
  try {
    const img = new Image();
    await new Promise<void>((ok, fail) => {
      img.onload = () => ok();
      img.onerror = () => fail(new Error("imagem"));
      img.src = url;
    });
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(w * scale);
    canvas.height = Math.round(h * scale);
    const ctx = canvas.getContext("2d");
    if (!ctx) throw new Error("canvas");
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    const blob = await new Promise<Blob | null>((ok) => canvas.toBlob(ok, "image/png"));
    if (!blob) throw new Error("png");
    saveBlob(blob, `${name}.png`);
  } finally {
    URL.revokeObjectURL(url);
  }
}

/** Imprime só o diagrama (num quadro oculto, sem depender de pop-up). */
export function printSvg(svg: SVGSVGElement, title = "Diagrama") {
  const frame = document.createElement("iframe");
  frame.setAttribute("aria-hidden", "true");
  frame.style.cssText = "position:fixed;right:0;bottom:0;width:0;height:0;border:0;";
  document.body.appendChild(frame);
  const doc = frame.contentDocument;
  if (!doc) {
    frame.remove();
    return;
  }
  doc.open();
  doc.write(
    `<!doctype html><html><head><meta charset="utf-8"><title>${title}</title>` +
      `<style>@page{margin:12mm}body{margin:0;display:flex;justify-content:center}` +
      `svg{max-width:100%;height:auto}</style></head><body>${svgToString(svg)}</body></html>`,
  );
  doc.close();
  const limpar = () => window.setTimeout(() => frame.remove(), 500);
  frame.contentWindow?.addEventListener("afterprint", limpar);
  window.setTimeout(() => {
    frame.contentWindow?.focus();
    frame.contentWindow?.print();
  }, 150);
}
