/**
 * A marca na moldura da área de conteúdo: faixa de cor no alto, véu azul que
 * desce do canto e, por cima de tudo, um fundo de ondas e brilho no estilo do
 * login do EduTrilha (versão clara).
 *
 * O fundo fica POR CIMA do conteúdo, com `mix-blend-multiply`: o corpo do chat
 * tem fundo opaco, então uma camada atrás não aparecia. Multiplicar um azul
 * claro sobre branco só tinge, e o texto continua legível. Não captura clique.
 * O `main` que o recebe precisa ser `relative isolate`.
 *
 * Na conversa com mensagens o fundo e a assinatura vertical ficam mais suaves (theme.css, .et-fundo-ondas): a marca
 * continua lá, sem disputar atenção com o texto (pedido de 24/12).
 *
 * No celular (abaixo de 768 px) as ondas e a faixa de cor do alto somem (theme.css, spec 20261231-1253 D4).
 */
export function BrandBackdrop() {
  return (
    <>
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-x-0 top-0 -z-10 h-64 bg-gradient-to-b from-[#2563eb]/[0.10] via-[#2563eb]/[0.03] to-transparent"
      />
      <div
        aria-hidden="true"
        className="et-fundo-ondas pointer-events-none absolute inset-0 z-[5] bg-cover bg-bottom bg-no-repeat mix-blend-multiply"
        style={{ backgroundImage: "url(/brand/fundo-claro.svg)" }}
      />
      <div
        aria-hidden="true"
        className="et-fundo-faixa pointer-events-none absolute inset-x-0 top-0 z-20 h-[3px] bg-gradient-to-r from-[#1e40af] via-[#3b82f6] to-[#818cf8]"
      />
      <span
        aria-hidden="true"
        className="et-fundo-assinatura pointer-events-none absolute bottom-16 right-2 z-[6] hidden select-none text-[11px] font-black uppercase tracking-[0.6em] text-[#2563eb]/35 [writing-mode:vertical-rl] md:block"
      >
        EduTrilha Tutor
      </span>
    </>
  );
}
