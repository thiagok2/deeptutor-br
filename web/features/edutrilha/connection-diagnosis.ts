/**
 * Diz ao professor POR QUE a conexão caiu, em vez de só "tente novamente".
 * O erro genérico escondia causas bem diferentes (sessão vencida, rede da
 * escola, extensão do navegador) e cada uma tem um remédio próprio.
 *
 * Consulta /api/auth/status, que é HTTP simples e não depende do WebSocket:
 *   - não respondeu  -> o servidor não está ao alcance (rede, VPN, bloqueio);
 *   - não autenticado -> a sessão venceu;
 *   - autenticado    -> o servidor está bem, então o que caiu foi a conexão
 *                       em tempo real (extensão, antivírus ou proxy).
 */

export type ConnectionDiagnosis = "unreachable" | "session-expired" | "realtime-blocked";

export const DIAGNOSIS_MESSAGES: Record<ConnectionDiagnosis, string> = {
  unreachable:
    "Não foi possível falar com o servidor. Verifique sua internet, VPN ou a rede da escola e tente de novo.",
  "session-expired": "Sua sessão terminou. Entre novamente para continuar.",
  "realtime-blocked":
    "O servidor está no ar, mas a conexão em tempo real foi interrompida. Isso costuma ser extensão do navegador, antivírus ou proxy: teste em uma janela anônima.",
};

const TIMEOUT_MS = 4000;

export async function diagnoseConnectionLoss(
  fetchImpl: typeof fetch = fetch,
): Promise<ConnectionDiagnosis> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    const response = await fetchImpl("/api/auth/status", {
      credentials: "include",
      cache: "no-store",
      signal: controller.signal,
    });
    if (response.status === 401) return "session-expired";
    if (!response.ok) return "unreachable";
    const body = (await response.json()) as { enabled?: boolean; authenticated?: boolean };
    if (body.enabled && !body.authenticated) return "session-expired";
    return "realtime-blocked";
  } catch {
    return "unreachable";
  } finally {
    clearTimeout(timer);
  }
}

export async function connectionLossHint(): Promise<string> {
  return DIAGNOSIS_MESSAGES[await diagnoseConnectionLoss()];
}
