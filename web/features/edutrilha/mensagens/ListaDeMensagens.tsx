"use client";

/**
 * fork (EduTrilha): as mensagens dos usuários, para o administrador (specs/20270102-1410-fale-com-a-equipe, R3). Da mais
 * nova para a mais antiga. No computador, a lista à esquerda e a mensagem à direita; no celular, uma de cada vez.
 */

import { Archive, ArchiveRestore, ArrowLeft } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { CabecalhoDaPagina } from "../brand/CabecalhoDaPagina";
import { PAINEL_DA_PAGINA } from "../brand/painel";
import { EXPLICACAO } from "../brand/tela";
import { ROTULO_PERFIL } from "../identidade/useFicha";
import { ProtegeRotaDeAdmin } from "../SoAdmin";
import {
  avisarMudanca,
  mensagens,
  quando,
  SITUACOES,
  TAMANHO_MAXIMO,
  TIPOS,
  type MensagemRecebida,
  type Situacao,
  type Tipo,
} from "./api";
import { BOTAO_CHEIO, BOTAO_VAZIO, CAIXA, TEXTO } from "./FaleComAEquipe";

const COR_DA_SITUACAO: Record<Situacao, string> = {
  NOVA: "bg-[#dbe7fd] text-[#1d4ed8] dark:bg-[#1e3a8a]/50 dark:text-[#bfd3ff]",
  RESPONDIDA: "bg-emerald-500/15 text-emerald-800 dark:text-emerald-300",
  ARQUIVADA: "bg-[var(--muted)] text-[var(--muted-foreground)]",
};

function SeloDaSituacao({ situacao }: { situacao: Situacao }) {
  return <span className={`shrink-0 rounded-full px-2 py-0.5 text-[11px] font-semibold ${COR_DA_SITUACAO[situacao]}`}>{SITUACOES[situacao]}</span>;
}

const deOnde = (m: MensagemRecebida) => m.rede_nome || "Rede não informada";
const SELETOR = "rounded-lg border border-[var(--border)] bg-[var(--card)] px-2.5 py-1.5 text-[13px]";

export function ListaDeMensagens() {
  const [situacao, setSituacao] = useState<Situacao | "">("");
  const [tipo, setTipo] = useState<Tipo | "">("");
  const [lista, setLista] = useState<MensagemRecebida[] | null>(null);
  const [haMais, setHaMais] = useState(false);
  const [erro, setErro] = useState("");
  const [aberta, setAberta] = useState<number | null>(null);
  const filtro = useRef(0); // resposta de um filtro antigo não entra na lista do novo

  useEffect(() => {
    const vez = ++filtro.current;
    mensagens.listar(situacao, tipo).then(
      (r) => {
        if (vez !== filtro.current) return;
        setLista(r.mensagens);
        setHaMais(r.ha_mais);
        setErro("");
      },
      (e: Error) => {
        if (vez === filtro.current) setErro(e.message);
      },
    );
  }, [situacao, tipo]);

  const filtrar = (f: () => void) => {
    setLista(null);
    setAberta(null);
    f();
  };
  const maisAntigas = async () => {
    const vez = filtro.current;
    try {
      const r = await mensagens.listar(situacao, tipo, lista?.at(-1)?.id);
      if (vez !== filtro.current) return;
      setLista((l) => [...(l ?? []), ...r.mensagens]);
      setHaMais(r.ha_mais);
    } catch (e) {
      setErro((e as Error).message);
    }
  };
  // A mensagem mexida continua à vista com a situação nova, mesmo que já não caiba no filtro.
  const trocar = (m: MensagemRecebida) => {
    setLista((l) => l?.map((x) => (x.id === m.id ? m : x)) ?? null);
    avisarMudanca();
  };
  const escolhida = lista?.find((m) => m.id === aberta) ?? null;

  return (
    <ProtegeRotaDeAdmin>
      <div className="h-full overflow-y-auto">
        <div className={`mx-auto max-w-6xl ${PAINEL_DA_PAGINA}`}>
          <div className={escolhida ? "max-md:hidden" : ""}>
            <CabecalhoDaPagina titulo="Mensagens" />
            <p className={`mt-1 ${EXPLICACAO}`}>Erros, sugestões e elogios de professores e gestores, da mais nova para a mais antiga.</p>
            <div className="mt-4 flex flex-wrap gap-2">
              <select aria-label="Situação" value={situacao} onChange={(e) => filtrar(() => setSituacao(e.target.value as Situacao | ""))} className={SELETOR}>
                <option value="">Novas e respondidas</option>
                <option value="NOVA">Só novas</option>
                <option value="RESPONDIDA">Só respondidas</option>
                <option value="ARQUIVADA">Arquivadas</option>
              </select>
              <select aria-label="Tipo" value={tipo} onChange={(e) => filtrar(() => setTipo(e.target.value as Tipo | ""))} className={SELETOR}>
                <option value="">Todos os tipos</option>
                {(Object.keys(TIPOS) as Tipo[]).map((t) => (
                  <option key={t} value={t}>
                    {TIPOS[t]}
                  </option>
                ))}
              </select>
            </div>
          </div>
          {erro ? (
            <p role="alert" className="mt-4 rounded-md bg-amber-500/10 p-3 text-[13px]">
              {erro}
            </p>
          ) : null}
          <div className="mt-4 md:grid md:grid-cols-[minmax(0,2fr)_minmax(0,3fr)] md:items-start md:gap-5">
            <div className={escolhida ? "max-md:hidden" : ""}>
              {lista === null && !erro ? <p className="py-6 text-[13px] text-[var(--muted-foreground)]">Carregando…</p> : null}
              {lista?.length === 0 ? <p className="py-6 text-[13px] text-[var(--muted-foreground)]">Nenhuma mensagem aqui.</p> : null}
              <ul aria-label="Mensagens" className="space-y-2">
                {lista?.map((m) => (
                  <li key={m.id}>
                    <button
                      type="button"
                      aria-current={m.id === aberta}
                      onClick={() => setAberta(m.id)}
                      className={`w-full rounded-xl border p-3 text-left transition hover:border-[#2563eb]/50 ${
                        m.id === aberta ? "border-[#2563eb] bg-[#eef4ff] dark:bg-[#1e3a8a]/30" : "border-[var(--border)] bg-[var(--card)]"
                      }`}
                    >
                      <span className="flex items-center justify-between gap-2">
                        <span className="min-w-0 truncate text-[14px] font-semibold">{m.nome || "Sem nome"}</span>
                        <SeloDaSituacao situacao={m.situacao} />
                      </span>
                      <span className="mt-0.5 block text-[12px] text-[var(--muted-foreground)]">
                        {TIPOS[m.tipo]} · {deOnde(m)} · {quando(m.criada_em)}
                      </span>
                      <span className="mt-1 line-clamp-2 text-[13px] leading-snug [overflow-wrap:anywhere]">{m.texto}</span>
                    </button>
                  </li>
                ))}
              </ul>
              {haMais ? (
                <button type="button" onClick={() => void maisAntigas()} className={`mt-3 ${BOTAO_VAZIO}`}>
                  Ver mais antigas
                </button>
              ) : null}
            </div>
            {escolhida ? (
              <Aberta key={escolhida.id} mensagem={escolhida} trocar={trocar} voltar={() => setAberta(null)} />
            ) : lista?.length ? (
              <p className="rounded-xl border border-dashed border-[var(--border)] p-8 text-center text-[13px] text-[var(--muted-foreground)] max-md:hidden">
                Escolha uma mensagem para ler e responder.
              </p>
            ) : null}
          </div>
        </div>
      </div>
    </ProtegeRotaDeAdmin>
  );
}

function Aberta({ mensagem: m, trocar, voltar }: { mensagem: MensagemRecebida; trocar: (m: MensagemRecebida) => void; voltar: () => void }) {
  const [texto, setTexto] = useState(m.resposta ?? "");
  const [ocupado, setOcupado] = useState(false);
  const [aviso, setAviso] = useState<{ erro: boolean; texto: string } | null>(null);
  const agir = async (f: () => Promise<MensagemRecebida>, feito: string) => {
    setOcupado(true);
    setAviso(null);
    try {
      trocar(await f());
      setAviso({ erro: false, texto: feito });
    } catch (e) {
      setAviso({ erro: true, texto: (e as Error).message });
    } finally {
      setOcupado(false);
    }
  };
  const arquivada = m.situacao === "ARQUIVADA";
  const dados: [string, string][] = [
    ["Perfil", ROTULO_PERFIL[m.perfil] ?? m.perfil],
    ["Rede", deOnde(m)],
    ["Escola", m.escola_nome],
    ["Enviada em", quando(m.criada_em)],
    ["Tela", m.tela],
    ["Versão", m.versao],
  ];
  return (
    <section aria-label={`Mensagem de ${m.nome || "usuário"}`} className="rounded-2xl border border-[var(--border)] bg-[var(--card)] p-4 sm:p-5">
      <button type="button" onClick={voltar} className="mb-3 inline-flex items-center gap-1 text-[13px] font-medium text-[#1d4ed8] md:hidden">
        <ArrowLeft size={15} aria-hidden="true" /> Todas as mensagens
      </button>
      <div className="flex items-start justify-between gap-3">
        <h2 className="text-[16px] font-semibold text-[#1e3a8a] dark:text-[#bfd3ff]">
          {TIPOS[m.tipo]} · {m.nome || "Sem nome"}
        </h2>
        <SeloDaSituacao situacao={m.situacao} />
      </div>
      <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-3 gap-y-0.5 text-[12.5px]">
        {dados
          .filter(([, v]) => v)
          .map(([r, v]) => (
            <div key={r} className="contents">
              <dt className="text-[var(--muted-foreground)]">{r}</dt>
              <dd className="min-w-0 [overflow-wrap:anywhere]">{v}</dd>
            </div>
          ))}
      </dl>
      <p className={`border-t border-[var(--border)] pt-3 ${TEXTO} !mt-3`}>{m.texto}</p>
      <label htmlFor="resposta-da-mensagem" className="mt-4 block text-[13px] font-semibold">
        {m.resposta ? `Sua resposta (${quando(m.respondida_em)})` : "Responder"}
      </label>
      <textarea
        id="resposta-da-mensagem"
        rows={5}
        value={texto}
        maxLength={TAMANHO_MAXIMO}
        onChange={(e) => setTexto(e.target.value)}
        className={`mt-2 ${CAIXA}`}
      />
      {m.resposta ? <p className="mt-1 text-[12px] text-[var(--muted-foreground)]">Ao corrigir, a pessoa é avisada de novo.</p> : null}
      {aviso ? (
        <p role={aviso.erro ? "alert" : "status"} className={`mt-3 rounded-md p-2.5 text-[13px] ${aviso.erro ? "bg-amber-500/10" : "bg-emerald-500/10"}`}>
          {aviso.texto}
        </p>
      ) : null}
      <div className="mt-3 flex flex-wrap justify-between gap-2">
        <button
          type="button"
          disabled={ocupado}
          onClick={() => void agir(() => mensagens.arquivar(m.id, !arquivada), arquivada ? "Mensagem desarquivada." : "Mensagem arquivada.")}
          className={`inline-flex items-center gap-1.5 ${BOTAO_VAZIO}`}
        >
          {arquivada ? <ArchiveRestore size={15} aria-hidden="true" /> : <Archive size={15} aria-hidden="true" />}
          {arquivada ? "Desarquivar" : "Arquivar"}
        </button>
        <button
          type="button"
          disabled={ocupado || !texto.trim() || texto.trim() === m.resposta}
          onClick={() => void agir(() => mensagens.responder(m.id, texto.trim()), "Resposta enviada.")}
          className={BOTAO_CHEIO}
        >
          {m.resposta ? "Corrigir resposta" : "Enviar resposta"}
        </button>
      </div>
    </section>
  );
}
