import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import DiagramActions from "@/components/DiagramActions";
import { svgToString } from "@/lib/diagram-export";

vi.mock("react-i18next", () => ({ useTranslation: () => ({ t: (k: string) => k }) }));

function svgEl() {
  const el = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  el.setAttribute("viewBox", "0 0 200 100");
  el.setAttribute("style", "max-width: 100%");
  return el as SVGSVGElement;
}

describe("ações do diagrama", () => {
  it("o SVG exportado é autônomo: namespace e tamanho fixos", () => {
    const out = svgToString(svgEl());
    expect(out).toContain('xmlns="http://www.w3.org/2000/svg"');
    expect(out).toContain('width="200"');
    expect(out).toContain('height="100"');
  });

  it("oferece expandir, baixar e imprimir", () => {
    const expand = vi.fn();
    render(<DiagramActions getSvg={() => null} onExpand={expand} />);
    fireEvent.click(screen.getByText("Expandir"));
    expect(expand).toHaveBeenCalled();
    expect(screen.getByText("Baixar imagem")).toBeTruthy();
    expect(screen.getByText("SVG")).toBeTruthy();
    expect(screen.getByText("Imprimir")).toBeTruthy();
  });
});
