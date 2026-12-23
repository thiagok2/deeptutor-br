/**
 * Nome a mostrar. Conta do EduTrilha tem um usuário técnico (`edu_<id>`), que
 * não deve aparecer na tela.
 */
export function displayName(account: {
  username?: string;
  full_name?: string;
  display_name?: string | null;
  linked?: boolean;
}): string {
  if (account.display_name) return account.display_name;
  if (account.linked && account.full_name) return account.full_name;
  return account.username ?? "";
}

/** CPF com pontos e traço (000.000.000-00); devolve o texto como veio se não tiver 11 dígitos. */
export function formatarCpf(cpf: string): string {
  const d = cpf.replace(/\D/g, "");
  return d.length === 11 ? `${d.slice(0, 3)}.${d.slice(3, 6)}.${d.slice(6, 9)}-${d.slice(9)}` : cpf;
}
