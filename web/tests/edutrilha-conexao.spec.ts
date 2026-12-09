/** Diagnóstico de queda de conexão (spec identidade visual, 9). */
import { readFileSync } from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";

import {
  DIAGNOSIS_MESSAGES,
  diagnoseConnectionLoss,
} from "@/features/edutrilha/connection-diagnosis";

const resp = (status: number, body: unknown = {}) =>
  Promise.resolve(new Response(JSON.stringify(body), { status }));

describe("diagnoseConnectionLoss", () => {
  it("servidor fora do ar", async () => {
    expect(await diagnoseConnectionLoss(() => Promise.reject(new Error("x")) as never)).toBe(
      "unreachable",
    );
  });
  it("erro 5xx conta como inalcançável", async () => {
    expect(await diagnoseConnectionLoss((() => resp(502)) as never)).toBe("unreachable");
  });
  it("401 e não autenticado são sessão vencida", async () => {
    expect(await diagnoseConnectionLoss((() => resp(401)) as never)).toBe("session-expired");
    expect(
      await diagnoseConnectionLoss(
        (() => resp(200, { enabled: true, authenticated: false })) as never,
      ),
    ).toBe("session-expired");
  });
  it("servidor bem e sessão válida: bloqueio da conexão em tempo real", async () => {
    expect(
      await diagnoseConnectionLoss(
        (() => resp(200, { enabled: true, authenticated: true })) as never,
      ),
    ).toBe("realtime-blocked");
  });
  it("cada causa tem sua mensagem", () => {
    expect(new Set(Object.values(DIAGNOSIS_MESSAGES)).size).toBe(3);
  });
  it("a ligação no chat continua no lugar", () => {
    const src = readFileSync(
      path.resolve(__dirname, "../features/chat/ChatStateAdapter.tsx"),
      "utf8",
    );
    expect(src).toContain("connectionLossHint");
  });
});
