/**
 * Fork (EduTrilha): senha provisória que o admin passa para a pessoa ao redefinir a senha dela
 * (spec 20261227-2030-redefinir-senha-pela-tela). A pessoa troca no primeiro acesso.
 */

/** Igual à regra do backend (AdminResetPasswordRequest). */
export const SENHA_MINIMA = 8;

const LETRAS = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKMNPQRSTUVWXYZ";
const DIGITOS = "23456789";
/** Sem 0/O/o e 1/l/I/i, que se confundem ao ditar ou copiar à mão. */
export const ALFABETO_SENHA = LETRAS + DIGITOS;

function sorteio(limite: number): number {
  const buf = new Uint32Array(1);
  // Rejeição para não enviesar o módulo.
  const teto = Math.floor(0x100000000 / limite) * limite;
  for (;;) {
    crypto.getRandomValues(buf);
    if (buf[0] < teto) return buf[0] % limite;
  }
}

/** Senha legível, com pelo menos uma letra e um dígito. */
export function gerarSenhaProvisoria(tamanho = 10): string {
  const n = Math.max(tamanho, SENHA_MINIMA);
  for (;;) {
    let senha = "";
    for (let i = 0; i < n; i++) senha += ALFABETO_SENHA[sorteio(ALFABETO_SENHA.length)];
    if (/[a-zA-Z]/.test(senha) && /[0-9]/.test(senha)) return senha;
  }
}

/** O `detail` da rota PUT /api/auth/users/{username}/password em português. */
export function mensagemDoErro(detalhe: unknown): string {
  const texto =
    typeof detalhe === "string"
      ? detalhe
      : Array.isArray(detalhe) && detalhe.length > 0
        ? String((detalhe[0] as { msg?: unknown })?.msg ?? "")
        : "";
  if (/at least 8 characters/i.test(texto)) {
    return `A senha precisa ter pelo menos ${SENHA_MINIMA} caracteres.`;
  }
  if (/troca a senha no EduTrilha/i.test(texto)) return "Esta conta troca a senha no EduTrilha.";
  if (/user not found/i.test(texto)) return "Conta não encontrada. Atualize a lista.";
  if (/only available for local/i.test(texto)) {
    return "A troca de senha não está disponível neste ambiente.";
  }
  return "Não foi possível redefinir a senha. Tente de novo.";
}
