// EduTrilha: impressão do material do especialista.
// Sempre há uma forma de imprimir: a "Folha do aluno" e a "Folha do professor" quando a resposta
// as traz (títulos padronizados pela alma, aceitando variações), ou a resposta inteira.

export type TipoFolha = "aluno" | "professor" | "tudo";

export interface Folha {
  tipo: TipoFolha;
  titulo: string;
  conteudo: string;
  /** `[ID]` das questões do banco citadas na resposta: a impressão refaz as folhas a partir deles. */
  ids?: string[];
}

export const CHAVE_IMPRESSAO = "edutrilha:imprimir";

/** Respostas muito curtas (cumprimento, pergunta) não ganham o botão de imprimir. */
export const MIN_CARACTERES_PARA_IMPRIMIR = 400;

// "## Folha do aluno", "### Versão do professor", "**Material do aluno**", "## 2. Folha da professora"...
const ALUNO = /\b(aluno|aluna|alunos|estudante|estudantes)\b/i;
const PROFESSOR = /\b(professor|professora|docente)\b/i;
const NATUREZA = /\b(folha|vers[ãa]o|material|caderno|atividade)\b/i;

interface Titulo {
  indice: number;
  nivel: number; // 1..6 para "#", 7 para linha só em negrito
  tipo: "aluno" | "professor";
  texto: string;
}

function lerTitulo(linha: string, indice: number): Titulo | null {
  const t = linha.trim();
  let nivel = 0;
  let texto = "";
  const h = /^(#{1,6})\s+(.*)$/.exec(t);
  if (h) {
    nivel = h[1].length;
    texto = h[2];
  } else {
    const b = /^\*\*([^*]+)\*\*:?$/.exec(t);
    if (!b) return null;
    nivel = 7;
    texto = b[1];
  }
  texto = texto.replace(/\*\*/g, "").replace(/^\d+[.)]\s*/, "").trim();
  if (texto.length > 80 || !NATUREZA.test(texto)) return null;
  const aluno = ALUNO.test(texto);
  const prof = PROFESSOR.test(texto);
  if (aluno === prof) return null; // nenhum, ou os dois no mesmo título
  return { indice, nivel, tipo: aluno ? "aluno" : "professor", texto };
}

const ID_DO_BANCO = /\[([A-Z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+)\]/g;

/** `[ID]` de questões do banco (ex.: MT9-5A26F4, T-LP9-8CAC4E-3) na ordem em que aparecem, sem repetir. */
export function idsDoBanco(markdown: string): string[] {
  const ids: string[] = [];
  for (const m of markdown.matchAll(ID_DO_BANCO)) if (!ids.includes(m[1])) ids.push(m[1]);
  return ids;
}

/** Folhas encontradas na resposta (0, 1 ou 2). Cada uma vai do título até o próximo título de nível igual ou superior. */
export function extrairFolhas(markdown: string): Folha[] {
  const ids = idsDoBanco(markdown);
  return extrairFolhasSemIds(markdown).map((f) => (ids.length > 0 ? { ...f, ids } : f));
}

function extrairFolhasSemIds(markdown: string): Folha[] {
  const linhas = markdown.split("\n");
  const folhas: Folha[] = [];
  for (let i = 0; i < linhas.length; i += 1) {
    const t = lerTitulo(linhas[i], i);
    if (!t || folhas.some((f) => f.tipo === t.tipo)) continue;
    let fim = linhas.length;
    for (let j = i + 1; j < linhas.length; j += 1) {
      const h = /^(#{1,6})\s/.exec(linhas[j]);
      const outra = lerTitulo(linhas[j], j);
      // Título "##" (ou "#") termina no próximo do mesmo nível; "###" e negrito só terminam
      // num título mais forte ou na outra folha (assim "Erros comuns" fica na folha do professor).
      const limite = t.nivel <= 2 ? t.nivel : Math.min(t.nivel, 7) - 1;
      if ((h && h[1].length <= limite) || (outra && outra.tipo !== t.tipo)) {
        fim = j;
        break;
      }
    }
    const conteudo = linhas.slice(i + 1, fim).join("\n").trim();
    if (conteudo.length < 40) continue;
    folhas.push({ tipo: t.tipo, titulo: t.texto, conteudo });
  }
  return folhas.length > 0 ? folhas : folhasPeloGabarito(linhas);
}

// Resposta sem títulos de folha, mas com uma seção "Gabarito" (ou "do professor") no fim:
// o que vem antes é a folha do aluno; a do professor leva tudo, com o gabarito.
function folhasPeloGabarito(linhas: string[]): Folha[] {
  const GAB = /\bgabarito\b|\b(do|para o) professor\b/i;
  for (let i = 1; i < linhas.length; i += 1) {
    const t = linhas[i].trim().replace(/^#{1,6}\s+/, "").replace(/\*\*/g, "").replace(/:$/, "").trim();
    const ehTitulo = /^#{1,6}\s/.test(linhas[i].trim()) || /^\*\*[^*]+\*\*:?$/.test(linhas[i].trim());
    if (!ehTitulo || t.length > 60 || !GAB.test(t)) continue;
    const aluno = linhas.slice(0, i).join("\n").trim();
    const tudo = linhas.join("\n").trim();
    if (aluno.length < 200) return [];
    return [
      { tipo: "aluno", titulo: "Folha do aluno", conteudo: aluno },
      { tipo: "professor", titulo: "Folha do professor (com gabarito)", conteudo: tudo },
    ];
  }
  return [];
}

const MARCADOR_FIGURA = /\[\[figura:([A-Za-z0-9_-]+)\]\]/g;

/** Parte o texto nos marcadores `[[figura:ID]]` que o banco de questões coloca antes de cada questão com figura. */
export function partirEmFiguras(markdown: string): { texto: string; figura?: string }[] {
  const partes: { texto: string; figura?: string }[] = [];
  let ultimo = 0;
  for (const m of markdown.matchAll(MARCADOR_FIGURA)) {
    const antes = markdown.slice(ultimo, m.index);
    if (antes.trim()) partes.push({ texto: antes });
    partes.push({ texto: "", figura: m[1] });
    ultimo = (m.index ?? 0) + m[0].length;
  }
  const resto = markdown.slice(ultimo);
  if (resto.trim() || partes.length === 0) partes.push({ texto: resto });
  return partes;
}

/** A resposta inteira, para quando não há folhas separadas. */
export function respostaInteira(markdown: string): Folha {
  const primeiro = /^#{1,6}\s+(.+)$/m.exec(markdown);
  return {
    tipo: "tudo",
    titulo: (primeiro?.[1] ?? "Material para imprimir").replace(/\*\*/g, "").trim(),
    conteudo: markdown.trim(),
  };
}

export function abrirImpressao(folha: Folha): void {
  try {
    localStorage.setItem(CHAVE_IMPRESSAO, JSON.stringify(folha));
  } catch {
    return;
  }
  // Se o navegador bloquear a nova aba (pop-up), abre na própria aba: o botão nunca fica "morto".
  const aba = window.open("/imprimir", "_blank");
  if (!aba) window.location.assign("/imprimir");
}
