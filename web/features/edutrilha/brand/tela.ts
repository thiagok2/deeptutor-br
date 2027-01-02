/**
 * fork (EduTrilha): o padrão único de tela (specs/20261231-1253-ajustes-de-layout-e-ux, D3).
 *
 * Um lugar só para a folha da página, a escala de títulos e o cartão compacto, para as telas do fork não divergirem e
 * não desperdiçarem espaço, principalmente no celular (até 640 px) e no tablet (até 1024 px). Tela nova do fork usa
 * estas classes; tela antiga passa a usar quando for mexida.
 *
 * Escala: título da página > título de seção > título de cartão > etiqueta. As cores são as do azul suave (sem
 * degradê azul-marinho, ver a memória "azul suave").
 */

/**
 * A folha branca da página. No celular, margem de 8 px de cada lado e folga pequena; no computador, a folga de sempre.
 * A faixa de cor no alto continua (identidade do fork). Fundo, borda e sombra ficam no theme.css (`.et-folha`), junto
 * com a folha das páginas do upstream: o Tailwind descarta `bg-[var(--card)]/[0.97]` sem avisar, e a folha ficava sem
 * fundo nenhum.
 */
export const FOLHA_DA_PAGINA =
  "et-folha relative my-3 w-[calc(100%-1rem)] rounded-xl p-4 " +
  "sm:my-5 sm:w-[calc(100%-2rem)] sm:rounded-2xl " +
  "sm:p-6 lg:my-6 lg:p-8 " +
  "before:absolute before:inset-x-0 before:top-0 before:h-1 before:rounded-t-xl sm:before:rounded-t-2xl " +
  "before:bg-gradient-to-r before:from-[var(--primary)] before:to-[#60a5fa]";

/** O `<h1>` da página: claramente o maior da tela (22 px no celular, 30 px no computador). */
export const TITULO_DA_PAGINA =
  "text-[22px] font-bold leading-tight tracking-tight text-[#1e3a8a] sm:text-[26px] lg:text-[30px] dark:text-[#bfd3ff]";

/** O mesmo título nas telas de folha sempre branca (`et-folha-clara`: turma, aluno, quiz, banco de questões). */
export const TITULO_DA_FOLHA_CLARA =
  "text-[22px] font-bold leading-tight tracking-tight text-[#1e3a8a] sm:text-[26px] lg:text-[30px]";

/** O `<h2>` de uma seção da página. */
export const TITULO_DA_SECAO = "text-[16px] font-semibold leading-snug text-[#1e3a8a] lg:text-[18px] dark:text-[#bfd3ff]";

/** O título de um cartão. */
export const TITULO_DO_CARTAO =
  "text-[15px] font-semibold leading-snug text-[#1e3a8a] lg:text-[16px] dark:text-[#bfd3ff]";

/** Etiqueta pequena ao lado do título: rede, período, estado. Menor que o título de cartão. */
export const ETIQUETA =
  "inline-flex items-center gap-1.5 rounded-full bg-[#1e3a8a]/[0.07] px-2.5 py-0.5 text-[12px] font-medium " +
  "text-[#1e3a8a] lg:text-[13px] dark:bg-[#bfd3ff]/10 dark:text-[#bfd3ff]";

/** Etiqueta secundária (período, contagem): sem fundo, mais apagada. */
export const ETIQUETA_SUAVE = "inline-flex items-center gap-1.5 text-[12px] text-[var(--muted-foreground)] lg:text-[13px]";

/** Texto de apoio: explicação curta de um cartão ou de uma seção. */
export const EXPLICACAO = "text-[13px] leading-snug text-[var(--muted-foreground)] lg:text-[13.5px]";

/** Cartão de ação compacto (forma): ícone, título e uma ou duas linhas. Mesma altura numa fileira. */
export const CARTAO_COMPACTO =
  "flex h-full min-h-[76px] w-full items-center gap-3 rounded-2xl border-2 p-3 text-left transition sm:min-h-[88px] " +
  "sm:gap-4 sm:p-4";

/** Cores do cartão que abre alguma coisa. */
export const CARTAO_ATIVO =
  "border-[#2563eb]/15 bg-gradient-to-br from-white to-[#f1f6ff] hover:-translate-y-0.5 hover:border-[#2563eb]/60 " +
  "hover:shadow-[0_12px_30px_-14px_rgba(37,99,235,0.6)] dark:from-[#1e3a8a]/30 dark:to-[#1e3a8a]/10";

/** Cores do cartão indisponível (sem turma, sem parceiro, carregando). */
export const CARTAO_FECHADO = "cursor-not-allowed border-[var(--border)] bg-[var(--card)] opacity-70";

/** Forma do quadradinho do ícone dentro do cartão compacto. */
export const ICONE_BASE = "flex h-9 w-9 shrink-0 items-center justify-center rounded-xl sm:h-10 sm:w-10";

/** O quadradinho do ícone no cartão ativo. */
export const ICONE_DO_CARTAO = `${ICONE_BASE} bg-[#dbe7fd] text-[#1d4ed8] dark:bg-[#1e3a8a]/40 dark:text-[#bfd3ff]`;

/** O quadradinho do ícone no cartão fechado. */
export const ICONE_FECHADO = `${ICONE_BASE} bg-slate-100 text-slate-400 dark:bg-slate-800`;

/** Quadro de um número (painéis): rótulo pequeno, número e uma linha de detalhe. */
export const QUADRO_DO_NUMERO =
  "relative flex min-h-[88px] flex-col gap-1 rounded-2xl border border-[#dbe6fb] bg-gradient-to-br from-white " +
  "to-[#eef4ff] px-4 py-3 text-[#1e3a8a] shadow-[0_8px_24px_-18px_rgba(30,58,138,0.35)] sm:min-h-[104px] " +
  "dark:border-[#1e3a8a]/40 dark:from-[#1e3a8a]/25 dark:to-[#1e3a8a]/10 dark:text-[#dbe6ff]";

/** O rótulo do quadro de número. */
export const ROTULO_DO_QUADRO =
  "flex items-center gap-2 text-[12.5px] font-medium text-[#3b5590] sm:text-[13px] dark:text-[#bfd3ff]";

/** O número do quadro: grande, mas abaixo do título da página. */
export const NUMERO_DO_QUADRO =
  "text-[24px] font-bold leading-tight tabular-nums text-[#1e3a8a] sm:text-[28px] dark:text-white";

/** A linha de detalhe do quadro de número. */
export const DETALHE_DO_QUADRO = "text-[12px] leading-snug text-[var(--muted-foreground)]";

/**
 * Grades dos painéis, pela largura da FOLHA (container query no `theme.css`), não da janela: com a barra lateral
 * aberta, o tablet deixa pouco espaço e as colunas da janela espremiam os cartões.
 */
export const GRADE_DE_3 = "et-grade et-grade-3"; // 1 → 2 (480 px) → 3 (720 px)
export const GRADE_DE_2 = "et-grade et-grade-2"; // 1 → 2 (480 px)
export const GRADE_DE_NUMEROS_4 = "et-grade et-grade-numeros-4"; // 2 → 4 (640 px)
export const GRADE_DE_NUMEROS_5 = "et-grade et-grade-numeros-4 et-grade-numeros-5"; // 2 → 4 (640 px) → 5 (900 px)
export const GRADE_DE_NUMEROS_6 = "et-grade et-grade-numeros-6"; // 2 → 3 (480 px): duas linhas de três

/** O quadro de número que leva a uma tela: o mesmo realce do cartão ao passar o mouse. */
export const QUADRO_CLICAVEL =
  "transition hover:-translate-y-0.5 hover:border-[#2563eb]/50 hover:shadow-[0_12px_30px_-14px_rgba(37,99,235,0.55)] " +
  "focus-within:border-[#2563eb]/60";

/** O quadro em destaque: linha inteira (theme.css), fundo azul suave e borda mais forte que os vizinhos. */
export const QUADRO_EM_DESTAQUE = "et-quadro-destaque !border-[#2563eb]/45 !bg-none !bg-[#dbe7fd] dark:!bg-[#1e3a8a]/40";

/**
 * O link que cobre o quadro inteiro (o quadro precisa de `relative`). Fica embaixo dos botões do quadro (o "i" usa
 * `z-10`), para não haver botão dentro de link.
 */
export const LINK_QUE_COBRE = "absolute inset-0 z-0 rounded-2xl focus:outline-none focus-visible:ring-2 focus-visible:ring-[#2563eb]";
