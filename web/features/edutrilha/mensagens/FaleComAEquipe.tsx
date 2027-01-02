"use client";

/**
 * fork (EduTrilha): o botão flutuante do Fale com a equipe (specs/20270102-1410-fale-com-a-equipe). Para o professor e
 * o gestor abre a janela com "Escrever" e "Minhas mensagens", e o número são as respostas ainda não lidas. Para o
 * administrador leva à lista, e o número são as mensagens à espera de resposta.
 */

import { Mail } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";

import { BOTAO_FLUTUANTE } from "../brand/botaoFlutuante";
import { Janela } from "../brand/Janela";
import { VERSAO } from "../novidades/versao";
import { usePapel } from "../papel/usePapel";
import { useListaGuiada } from "../useListaGuiada";
import { aoMudar, avisarMudanca, mensagens, quando, TAMANHO_MAXIMO, TIPOS, type MinhaMensagem, type Tipo } from "./api";

export const TELA_DAS_MENSAGENS = "/mensagens";
const INTERVALO = 60_000;
const LUGAR = `${BOTAO_FLUTUANTE} right-12 md:top-[calc(40%-2.75rem)]`;

/** O número do botão: lido ao abrir, ao trocar de tela ou voltar à janela (no máximo uma vez por minuto). */
function useAviso(ligado: boolean): number {
  const caminho = usePathname();
  const [numero, setNumero] = useState(0);
  const lidoEm = useRef(0);
  const ler = useCallback(() => {
    lidoEm.current = Date.now();
    mensagens.aviso().then(
      (r) => setNumero(r.numero),
      () => undefined, // sem o servidor, o número fica como estava
    );
  }, []);
  useEffect(() => {
    if (ligado && Date.now() - lidoEm.current > INTERVALO) ler();
  }, [ligado, caminho, ler]);
  useEffect(() => {
    if (!ligado) return;
    const voltou = () => {
      if (document.visibilityState === "visible" && Date.now() - lidoEm.current > INTERVALO) ler();
    };
    document.addEventListener("visibilitychange", voltou);
    const parar = aoMudar(ler);
    return () => {
      document.removeEventListener("visibilitychange", voltou);
      parar();
    };
  }, [ligado, ler]);
  return numero;
}

function Numero({ n }: { n: number }) {
  if (!n) return null;
  return (
    <span
      data-testid="mensagens-aviso"
      aria-hidden="true"
      className="absolute -right-1 -top-1 flex h-[18px] min-w-[18px] items-center justify-center rounded-full border-2 border-white bg-[#dc2626] px-1 text-[10px] font-bold leading-none text-white"
    >
      {n > 99 ? "99+" : n}
    </span>
  );
}

export function FaleComAEquipe() {
  const admin = useListaGuiada() === null;
  const papel = usePapel();
  const pessoa = !admin && !papel.carregando && (papel.docente || papel.gestor);
  const numero = useAviso(admin || pessoa);
  const [aberto, setAberto] = useState(false);
  // O rascunho mora aqui: fechar a janela sem querer não apaga o que a pessoa escreveu.
  const [rascunho, setRascunho] = useState<Rascunho>({ tipo: "", texto: "" });
  const botao = useRef<HTMLButtonElement>(null);

  if (admin) {
    return (
      <Link
        href={TELA_DAS_MENSAGENS}
        prefetch={false}
        title="Mensagens dos usuários"
        aria-label={`Mensagens dos usuários${numero ? `: ${numero} sem resposta` : ""}`}
        className={LUGAR}
      >
        <Mail size={17} strokeWidth={1.9} aria-hidden="true" />
        <Numero n={numero} />
      </Link>
    );
  }
  if (!pessoa) return null;
  return (
    <>
      <button
        ref={botao}
        type="button"
        aria-haspopup="dialog"
        title="Fale com a equipe"
        aria-label={`Fale com a equipe${numero ? `: ${numero} ${numero === 1 ? "resposta nova" : "respostas novas"}` : ""}`}
        onClick={() => setAberto(true)}
        className={LUGAR}
      >
        <Mail size={17} strokeWidth={1.9} aria-hidden="true" />
        <Numero n={numero} />
      </button>
      {aberto ? (
        <JanelaDeMensagens
          comecaEm={numero ? "minhas" : "escrever"}
          rascunho={rascunho}
          setRascunho={setRascunho}
          fechar={() => {
            setAberto(false);
            botao.current?.focus();
          }}
        />
      ) : null}
    </>
  );
}

interface Rascunho {
  tipo: Tipo | "";
  texto: string;
}
type Aba = "escrever" | "minhas";
const ABAS: [Aba, string][] = [
  ["escrever", "Escrever"],
  ["minhas", "Minhas mensagens"],
];

function JanelaDeMensagens({
  comecaEm,
  rascunho,
  setRascunho,
  fechar,
}: {
  comecaEm: Aba;
  rascunho: Rascunho;
  setRascunho: (r: Rascunho) => void;
  fechar: () => void;
}) {
  const [aba, setAba] = useState<Aba>(comecaEm);
  return (
    <Janela
      titulo="Fale com a equipe"
      apoio="Conte um erro, uma sugestão ou um elogio. A resposta chega aqui mesmo."
      fechar={fechar}
      abas={
        <div role="tablist" aria-label="Fale com a equipe" className="mt-3 flex gap-5">
          {ABAS.map(([chave, rotulo]) => (
            <button
              key={chave}
              type="button"
              role="tab"
              aria-selected={aba === chave}
              onClick={() => setAba(chave)}
              className={`-mb-px border-b-2 pb-2 text-[13.5px] font-semibold ${
                aba === chave
                  ? "border-[#2563eb] text-[#1d4ed8] dark:text-[#bfd3ff]"
                  : "border-transparent text-[var(--muted-foreground)] hover:text-[var(--foreground)]"
              }`}
            >
              {rotulo}
            </button>
          ))}
        </div>
      }
    >
      {aba === "escrever" ? (
        <Escrever rascunho={rascunho} setRascunho={setRascunho} verMinhas={() => setAba("minhas")} />
      ) : (
        <Minhas />
      )}
    </Janela>
  );
}

function Escrever({ rascunho, setRascunho, verMinhas }: { rascunho: Rascunho; setRascunho: (r: Rascunho) => void; verMinhas: () => void }) {
  const caminho = usePathname() || "";
  const [enviando, setEnviando] = useState(false);
  const [enviada, setEnviada] = useState(false);
  const [erro, setErro] = useState("");
  const { tipo, texto } = rascunho;
  const pronto = Boolean(tipo && texto.trim()) && !enviando;

  const enviar = async () => {
    if (!tipo || !pronto) return;
    setEnviando(true);
    setErro("");
    try {
      await mensagens.enviar({ tipo, texto: texto.trim(), tela: caminho, versao: VERSAO.numero });
      setRascunho({ tipo: "", texto: "" });
      setEnviada(true);
    } catch (e) {
      setErro((e as Error).message);
    } finally {
      setEnviando(false);
    }
  };

  if (enviada) {
    return (
      <div role="status" className="py-4 text-center">
        <p className="text-[15px] font-semibold text-[#1e3a8a] dark:text-[#bfd3ff]">Mensagem enviada. Obrigado!</p>
        <p className="mt-1 text-[13px] text-[var(--muted-foreground)]">Quando houver resposta, um número aparece neste botão.</p>
        <div className="mt-4 flex justify-center gap-2">
          <button type="button" onClick={verMinhas} className={BOTAO_CHEIO}>
            Ver minhas mensagens
          </button>
          <button type="button" onClick={() => setEnviada(false)} className={BOTAO_VAZIO}>
            Escrever outra
          </button>
        </div>
      </div>
    );
  }
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        void enviar();
      }}
    >
      <fieldset>
        <legend className="text-[13px] font-semibold">Sobre o que é?</legend>
        <div className="mt-2 flex flex-wrap gap-2">
          {(Object.keys(TIPOS) as Tipo[]).map((t) => (
            <label
              key={t}
              className={`cursor-pointer rounded-full border px-3.5 py-1.5 text-[13px] font-medium transition focus-within:outline focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-[#2563eb] ${
                tipo === t
                  ? "border-[#2563eb] bg-[#dbe7fd] text-[#1d4ed8] dark:bg-[#1e3a8a]/50 dark:text-[#bfd3ff]"
                  : "border-[var(--border)] hover:border-[#2563eb]/50"
              }`}
            >
              <input
                type="radio"
                name="tipo-da-mensagem"
                value={t}
                checked={tipo === t}
                onChange={() => setRascunho({ tipo: t, texto })}
                className="sr-only"
              />
              {TIPOS[t]}
            </label>
          ))}
        </div>
      </fieldset>
      <label className="mt-4 block text-[13px] font-semibold" htmlFor="texto-da-mensagem">
        Sua mensagem
      </label>
      <textarea
        id="texto-da-mensagem"
        value={texto}
        maxLength={TAMANHO_MAXIMO}
        rows={6}
        onChange={(e) => setRascunho({ tipo, texto: e.target.value })}
        placeholder={tipo === "ERRO" ? "O que você estava fazendo e o que aconteceu?" : "Escreva com as suas palavras."}
        className={`mt-2 ${CAIXA}`}
      />
      <p className="mt-1.5 text-[12px] leading-snug text-[var(--muted-foreground)]">
        Não escreva nome nem dados de alunos. Vão junto: seu nome, perfil, rede, escola e a tela em que você está.
        {texto.length > TAMANHO_MAXIMO - 200 ? ` Restam ${TAMANHO_MAXIMO - texto.length} letras.` : ""}
      </p>
      {erro ? (
        <p role="alert" className="mt-3 rounded-md bg-amber-500/10 p-3 text-[13px]">
          {erro}
        </p>
      ) : null}
      <div className="mt-4 flex justify-end">
        <button type="submit" disabled={!pronto} className={BOTAO_CHEIO}>
          {enviando ? "Enviando…" : "Enviar"}
        </button>
      </div>
    </form>
  );
}

function Minhas() {
  const [lista, setLista] = useState<MinhaMensagem[] | null>(null);
  const [erro, setErro] = useState("");
  useEffect(() => {
    let vivo = true;
    mensagens.minhas().then(
      (r) => {
        if (!vivo) return;
        setLista(r.mensagens);
        // O destaque "Nova" continua nesta abertura; o aviso do botão some.
        if (r.mensagens.some((m) => m.nao_lida)) void mensagens.marcarLidas(r.lido_em).then(avisarMudanca, () => undefined);
      },
      (e: Error) => {
        if (vivo) setErro(e.message);
      },
    );
    return () => {
      vivo = false;
    };
  }, []);

  if (erro) {
    return (
      <p role="alert" className="rounded-md bg-amber-500/10 p-3 text-[13px]">
        {erro}
      </p>
    );
  }
  if (!lista) return <p className="py-4 text-center text-[13px] text-[var(--muted-foreground)]">Carregando…</p>;
  if (!lista.length) {
    return <p className="py-4 text-center text-[13px] text-[var(--muted-foreground)]">Você ainda não escreveu nenhuma mensagem.</p>;
  }
  return (
    <ul className="space-y-3">
      {lista.map((m) => (
        <li key={m.id} className="rounded-xl border border-[var(--border)] p-3">
          <p className="text-[12px] text-[var(--muted-foreground)]">
            <strong className="font-semibold text-[#1d4ed8] dark:text-[#bfd3ff]">{TIPOS[m.tipo]}</strong> · {quando(m.criada_em)}
          </p>
          <p className={TEXTO}>{m.texto}</p>
          {m.resposta ? (
            <div className="mt-2.5 rounded-lg bg-[#eef4ff] p-3 dark:bg-[#1e3a8a]/30">
              <p className="text-[12px] text-[var(--muted-foreground)]">
                <strong className="font-semibold text-[#1e3a8a] dark:text-[#bfd3ff]">Resposta da equipe</strong> · {quando(m.respondida_em)}
                {m.nao_lida ? (
                  <span className="ml-2 rounded-full bg-[#dc2626] px-2 py-0.5 text-[11px] font-semibold text-white">Nova</span>
                ) : null}
              </p>
              <p className={TEXTO}>{m.resposta}</p>
            </div>
          ) : (
            <p className="mt-2 text-[12px] text-[var(--muted-foreground)]">Ainda sem resposta.</p>
          )}
        </li>
      ))}
    </ul>
  );
}

export const TEXTO = "mt-1 whitespace-pre-wrap text-[14px] leading-relaxed [overflow-wrap:anywhere]";
export const CAIXA =
  "w-full rounded-xl border border-[var(--border)] bg-[var(--background)] px-3 py-2.5 text-[14px] leading-relaxed outline-none focus:border-[#2563eb]";
export const BOTAO_CHEIO =
  "rounded-full bg-[#2563eb] px-4 py-2 text-[13.5px] font-semibold text-white transition hover:bg-[#1d4ed8] disabled:cursor-not-allowed disabled:opacity-50";
export const BOTAO_VAZIO =
  "rounded-full border border-[var(--border)] px-4 py-2 text-[13.5px] font-medium transition hover:border-[#2563eb]/50 disabled:opacity-50";
