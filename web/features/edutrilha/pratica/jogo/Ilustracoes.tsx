"use client";

/**
 * fork (EduTrilha): ilustrações próprias em SVG com animação CSS (spec 20261227-1343, ponto 3a): trem chegando à
 * estação, foguete, mapa, montanha com bandeira e troféu. Nada baixado de fora.
 */

export type Momento = "indo_bem" | "sequencia" | "recuperando" | "dificil" | "fim";

const AZUL = "#1d4ed8";
const VERDE = "#10b981";
const OURO = "#f59e0b";

function Trem() {
  return (
    <svg viewBox="0 0 200 120" className="h-full w-full">
      <rect x="0" y="100" width="200" height="4" fill="#94a3b8" />
      {Array.from({ length: 12 }, (_, i) => (
        <rect key={i} x={4 + i * 17} y="104" width="10" height="3" fill="#cbd5e1" />
      ))}
      <g>
        <rect x="130" y="52" width="58" height="48" rx="3" fill="#e0e7ff" stroke={AZUL} strokeWidth="2" />
        <path d="M124 54 L159 32 L194 54 Z" fill={AZUL} />
        <rect x="140" y="38" width="38" height="10" rx="2" fill="white" />
        <text x="159" y="46" fontSize="7" fontWeight="700" textAnchor="middle" fill={AZUL}>ESTAÇÃO</text>
        <rect x="150" y="72" width="18" height="28" fill="white" stroke={AZUL} />
      </g>
      <g style={{ animation: "et-anda 1.2s ease-out both" }}>
        <circle cx="28" cy="40" r="5" fill="#e2e8f0" style={{ animation: "et-fumaca 1.4s ease-out infinite" }} />
        <circle cx="32" cy="34" r="4" fill="#e2e8f0" style={{ animation: "et-fumaca 1.4s .5s ease-out infinite" }} />
        <rect x="24" y="44" width="10" height="14" fill="#334155" />
        <rect x="14" y="56" width="70" height="34" rx="6" fill={AZUL} />
        <rect x="56" y="44" width="30" height="46" rx="4" fill="#1e40af" />
        <rect x="62" y="50" width="18" height="14" rx="2" fill="#bfdbfe" />
        <rect x="20" y="64" width="30" height="6" rx="3" fill={OURO} />
        {[26, 52, 76].map((cx) => (
          <g key={cx} style={{ transformOrigin: `${cx}px 94px`, animation: "et-giro 1.2s linear" }}>
            <circle cx={cx} cy="94" r="8" fill="#1e293b" />
            <circle cx={cx} cy="94" r="3" fill="#94a3b8" />
          </g>
        ))}
      </g>
    </svg>
  );
}

function Foguete() {
  return (
    <svg viewBox="0 0 200 120" className="h-full w-full">
      {[
        [20, 20],
        [170, 30],
        [40, 90],
        [150, 95],
        [100, 12],
        [185, 70],
      ].map(([x, y], i) => (
        <circle key={i} cx={x} cy={y} r={i % 2 ? 1.6 : 2.4} fill={OURO} className="et-flutua" style={{ animationDelay: `${i * 0.3}s` }} />
      ))}
      <g style={{ animation: "et-decola 1.6s ease-in-out infinite" }}>
        <path d="M100 10 C120 30 122 62 116 84 L84 84 C78 62 80 30 100 10 Z" fill="white" stroke={AZUL} strokeWidth="3" />
        <circle cx="100" cy="44" r="9" fill="#bfdbfe" stroke={AZUL} strokeWidth="3" />
        <path d="M84 70 L68 92 L86 86 Z" fill={AZUL} />
        <path d="M116 70 L132 92 L114 86 Z" fill={AZUL} />
        <path d="M90 86 L100 112 L110 86 Z" fill={OURO} className="et-chama" style={{ transformOrigin: "100px 86px" }} />
        <path d="M95 86 L100 100 L105 86 Z" fill="#fde68a" />
      </g>
    </svg>
  );
}

function Mapa() {
  return (
    <svg viewBox="0 0 200 120" className="h-full w-full">
      <path d="M30 18 L75 10 L125 20 L170 12 L170 104 L125 112 L75 102 L30 110 Z" fill="#fef9c3" stroke="#ca8a04" strokeWidth="2" />
      <path d="M75 10 L75 102 M125 20 L125 112" stroke="#eab308" strokeWidth="1.5" strokeDasharray="3 3" />
      <path
        d="M45 92 C60 70 80 88 95 66 S130 40 150 34"
        fill="none"
        stroke={AZUL}
        strokeWidth="4"
        strokeLinecap="round"
        strokeDasharray="300"
        style={{ animation: "et-traco 1.6s ease-out both" }}
      />
      <circle cx="45" cy="92" r="5" fill={VERDE} />
      <g className="et-flutua">
        <path d="M150 34 C150 20 166 20 166 34 C166 44 158 50 158 56 C158 50 150 44 150 34 Z" transform="translate(-8 -22)" fill="#ef4444" />
        <circle cx="150" cy="22" r="3.5" fill="white" />
      </g>
    </svg>
  );
}

function Montanha() {
  return (
    <svg viewBox="0 0 200 120" className="h-full w-full">
      <path d="M0 110 L60 50 L95 80 L140 20 L200 110 Z" fill="#cbd5e1" />
      <path d="M140 20 L124 44 L134 40 L142 48 L150 40 L156 44 Z" fill="white" />
      <path d="M0 110 L60 50 L80 68 L40 110 Z" fill="#94a3b8" />
      <line x1="140" y1="20" x2="140" y2="0" stroke="#334155" strokeWidth="2.5" />
      <path d="M141 1 L166 7 L141 14 Z" fill={OURO} style={{ animation: "et-bandeira 1s ease-in-out infinite", transformOrigin: "141px 7px" }} />
      <path d="M30 108 C60 96 90 100 112 70 S135 40 138 26" fill="none" stroke={AZUL} strokeWidth="3" strokeDasharray="300" strokeLinecap="round" style={{ animation: "et-traco 1.6s ease-out both" }} />
    </svg>
  );
}

function Trofeu() {
  return (
    <svg viewBox="0 0 200 120" className="h-full w-full">
      <g style={{ transformOrigin: "100px 52px", animation: "et-giro 12s linear infinite" }}>
        {Array.from({ length: 12 }, (_, i) => (
          <path key={i} d="M100 52 L96 0 L104 0 Z" fill="#fde68a" opacity=".55" transform={`rotate(${i * 30} 100 52)`} />
        ))}
      </g>
      <g className="et-pulo">
        <path d="M74 20 L126 20 L122 54 C120 66 110 72 100 72 C90 72 80 66 78 54 Z" fill={OURO} stroke="#b45309" strokeWidth="2" />
        <path d="M76 26 C58 26 58 50 80 52" fill="none" stroke="#b45309" strokeWidth="4" />
        <path d="M124 26 C142 26 142 50 120 52" fill="none" stroke="#b45309" strokeWidth="4" />
        <rect x="94" y="72" width="12" height="14" fill="#b45309" />
        <rect x="80" y="86" width="40" height="10" rx="2" fill={AZUL} />
        <path d="M100 30 L104 40 L114 40 L106 46 L109 56 L100 50 L91 56 L94 46 L86 40 L96 40 Z" fill="#fef3c7" />
      </g>
    </svg>
  );
}

const DESENHOS: Record<Momento, () => React.JSX.Element> = {
  indo_bem: Trem,
  sequencia: Foguete,
  recuperando: Mapa,
  dificil: Montanha,
  fim: Trofeu,
};

export function Ilustracao({ momento, className = "" }: { momento: Momento; className?: string }) {
  const Desenho = DESENHOS[momento];
  return (
    <div className={`et-anim mx-auto h-32 w-56 ${className}`} role="img" aria-label={`Ilustração: ${momento.replace("_", " ")}`} data-momento={momento}>
      <Desenho />
    </div>
  );
}

/** O momento pelo histórico do aluno no quiz: sequência longa, acabou de acertar uma difícil, indo bem, recuperando. */
export function momentoDoIntervalo(acertos: boolean[], sequencia: number, ultimaDificil: boolean): Momento {
  if (ultimaDificil) return "dificil";
  if (sequencia >= 3) return "sequencia";
  const certas = acertos.filter(Boolean).length;
  if (acertos.length && certas / acertos.length >= 0.6) return "indo_bem";
  return "recuperando";
}
