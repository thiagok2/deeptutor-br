/**
 * fork (EduTrilha): o menu lateral começa compacto para o usuário comum
 * (specs/20261222-2346-ajustes-tela-do-chat, requisito 3).
 *
 * Só vale enquanto a pessoa não escolheu: quem abre ou fecha o menu grava a
 * escolha em ``SIDEBAR_COLLAPSED_STORAGE_KEY`` e ela passa a valer. O
 * administrador continua com o menu aberto por padrão.
 */
import { SIDEBAR_COLLAPSED_STORAGE_KEY } from "@/context/app-shell-storage";
import { fetchAuthStatus } from "@/lib/auth";
import { browserStorage } from "@/shared/storage";

export function jaEscolheuOMenu(): boolean {
  try {
    return browserStorage.readRaw("local", SIDEBAR_COLLAPSED_STORAGE_KEY) !== null;
  } catch {
    return true; // sem armazenamento: não mexe no padrão
  }
}

/** ``true`` quando o menu deve começar compacto para quem entrou. */
export async function menuComecaCompacto(): Promise<boolean> {
  if (jaEscolheuOMenu()) return false;
  const status = await fetchAuthStatus();
  return Boolean(status?.authenticated && !status.is_admin);
}
