/**
 * Fork (EduTrilha): o erro técnico de uma resposta que falhou ("[openai (api.openai.com)] HTTP 429 ...") não vai para
 * a tela; a pessoa vê uma frase simples e o detalhe fica no console do navegador, para quem desenvolve (pedido de 24/12).
 *
 * Mensagens que o próprio servidor já escreveu para a pessoa (por exemplo, a de limite de uso) passam como estão.
 */

const TECNICO =
  /HTTP\s*\d{3}|\b[1-5]\d{2}\b.*(error|erro)|\[[^\]]*\]|https?:\/\/|api\.|traceback|exception|error|errno|timeout|timed out|rate.?limit|quota|status code|connection|ECONN|stack|\{.*\}|<[a-z]+[ >]/i;

const OCUPADO = /\b429\b|rate.?limit|too many requests|overloaded|\b529\b|\b503\b|capacity/i;
const DEMOROU = /timeout|timed out|\b504\b|deadline/i;

const jaNoConsole = new Set<string>();

function avisarNoConsole(detalhe: string) {
  if (jaNoConsole.has(detalhe)) return;
  jaNoConsole.add(detalhe);
  console.error("[EduTrilha] a resposta falhou:", detalhe);
}

/** A frase que aparece na tela no lugar de `detalhe`; o detalhe técnico vai para o console. */
export function erroAmigavel(detalhe: string | null | undefined, padrao: string): string {
  const texto = (detalhe ?? "").trim();
  if (!texto) return padrao;
  if (!TECNICO.test(texto)) return texto;
  avisarNoConsole(texto);
  if (OCUPADO.test(texto)) return "O assistente está com muita procura agora. Tente de novo em instantes.";
  if (DEMOROU.test(texto)) return "A resposta demorou demais. Tente de novo.";
  return "Não consegui responder agora. Tente de novo em instantes.";
}
