/**
 * fork (EduTrilha): "EduTrilha Tutor" escrito, no lugar de `public/brand/color-word.png`,
 * que tem o fim cortado no próprio arquivo ("EduTrilha Tuto"). Mesmo azul e mesmo peso da
 * imagem: "EduTrilha" em negrito, "Tutor" normal.
 */
export function NomeDoTutor({ className = "text-[17px]" }: { className?: string }) {
  return (
    <span className={`whitespace-nowrap leading-none tracking-tight text-[#2563eb] ${className}`}>
      <span className="font-extrabold">EduTrilha</span> <span className="font-normal">Tutor</span>
    </span>
  );
}
