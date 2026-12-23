import { redirect } from "next/navigation";

// fork (EduTrilha): o uso da equipe agora fica na tela de professores (specs/20261223-1130-tela-de-professores).
export default function Page() {
  redirect("/professores");
}
