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
