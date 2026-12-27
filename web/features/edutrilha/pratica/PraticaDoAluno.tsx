'use client'

/**
 * fork (EduTrilha): a Prática do aluno (specs/20261227-0037-pratica-do-aluno, D9). Fora do AppShell do DeepTutor:
 * sem menu, sem chat. Uma questão por vez; o gabarito e a resolução só chegam depois de "Confirmar".
 */

import { useRouter, useSearchParams } from 'next/navigation'
import { useCallback, useEffect, useRef, useState } from 'react'

import { Logo } from '@/components/branding/Logo'

import {
  aluno,
  COMPONENTES,
  quizAluno,
  type QuizDoAluno as QuizDaLista,
  ErroDaPratica,
  guardarAviso,
  type InicioDoAluno,
  type QuestaoPublica,
  type Resultado,
} from './api'
import { CartaoDaQuestao } from './CartaoDaQuestao'
import {
  ConfirmarLivre,
  FaixaDoQuiz,
  OutrosPendentes,
  pendentes,
  QuizDoAluno,
  QuizEmDestaque,
  RevisarQuizzes,
} from './QuizDoAluno'

type Estado =
  | { tipo: 'carregando' }
  | { tipo: 'erro'; mensagem: string }
  | { tipo: 'pronto'; inicio: InicioDoAluno }

export function PraticaDoAluno() {
  const router = useRouter()
  // O router fica numa ref: as buscas não podem depender da identidade dele (senão, um router novo a cada
  // renderização faria a busca da próxima questão rodar em laço).
  const rotas = useRef(router)
  rotas.current = router
  const [estado, setEstado] = useState<Estado>({ tipo: 'carregando' })
  const [componente, setComponente] = useState<string>('')
  const [descritores, setDescritores] = useState<{ codigo: string; descricao: string }[]>([])
  const [descritor, setDescritor] = useState('')
  const [questao, setQuestao] = useState<QuestaoPublica | null>(null)
  const [vazio, setVazio] = useState(false)
  const [escolha, setEscolha] = useState<string | null>(null)
  const [resultado, setResultado] = useState<Resultado | null>(null)
  const [ocupado, setOcupado] = useState(false)
  const [aviso, setAviso] = useState<string | null>(null)
  const [quizzes, setQuizzes] = useState<QuizDaLista[]>([])
  const [quizAberto, setQuizAberto] = useState<string | null>(null)
  // Quiz em primeiro lugar (spec 20261227-1638, D4): com quiz pendente, a prática livre fica atrás de um link e de
  // uma confirmação. A escolha vale só nesta visita. A prática livre só busca questão depois que a lista de quizzes
  // chegou, para não gastar uma questão da ordem do aluno sem ele ver.
  const [quizzesProntos, setQuizzesProntos] = useState(false)
  const [livre, setLivre] = useState(false)
  const [confirmando, setConfirmando] = useState(false)
  const fecharConfirmacao = useCallback(() => setConfirmando(false), [])
  // Link do quiz (spec 20261227-1532, D9): `?quiz=` abre o quiz uma vez, se ele estiver na lista do aluno.
  const quizDoLink = useSearchParams().get('quiz')
  const linkTratado = useRef(false)
  const [avisoDoLink, setAvisoDoLink] = useState<string | null>(null)

  const tratar = useCallback((x: unknown) => {
    if (x instanceof ErroDaPratica && x.status === 401) {
      guardarAviso(x)
      rotas.current.replace('/aluno')
      return
    }
    setAviso(x instanceof ErroDaPratica ? x.message : 'Algo deu errado. Tente de novo.')
  }, [])

  const carregarInicio = useCallback(async () => {
    try {
      const inicio = await aluno.inicio()
      setEstado({ tipo: 'pronto', inicio })
      setComponente(
        atual => atual || inicio.componentes.find(c => c.liberadas > 0)?.componente || ''
      )
      // Os quizzes não podem derrubar a prática livre: se falharem, a lista só fica vazia.
      quizAluno
        .lista()
        .then(r => {
          const lista = Array.isArray(r?.quizzes) ? r.quizzes : []
          setQuizzes(lista)
          setQuizzesProntos(true)
          if (quizDoLink && !linkTratado.current) {
            linkTratado.current = true
            const doLink = lista.find(q => q.id === quizDoLink)
            if (doLink && doLink.estado !== 'agendado') setQuizAberto(doLink.id)
            else setAvisoDoLink('Este quiz ainda não abriu ou não é da sua turma.')
          }
        })
        .catch(() => {
          setQuizzes([])
          setQuizzesProntos(true)
        })
    } catch (x) {
      if (x instanceof ErroDaPratica && x.status === 401) {
        guardarAviso(x)
        return rotas.current.replace('/aluno')
      }
      setEstado({
        tipo: 'erro',
        mensagem: x instanceof ErroDaPratica ? x.message : 'Algo deu errado.',
      })
    }
  }, [quizDoLink])

  useEffect(() => {
    void carregarInicio()
  }, [carregarInicio])

  const proxima = useCallback(
    async (pular?: string) => {
      if (!componente) return
      setOcupado(true)
      setAviso(null)
      try {
        const r = await aluno.proxima(componente, descritor, pular)
        setQuestao(r.questao)
        setVazio(!r.questao)
        setEscolha(null)
        setResultado(null)
      } catch (x) {
        tratar(x)
      } finally {
        setOcupado(false)
      }
    },
    [componente, descritor, tratar]
  )

  useEffect(() => {
    if (!componente) return
    setDescritor('')
    aluno
      .descritores(componente)
      .then(r => setDescritores(r.descritores))
      .catch(() => setDescritores([]))
  }, [componente])

  const pendentesAgora = pendentes(quizzes)
  const mostrarLivre = quizzesProntos && (pendentesAgora.length === 0 || livre)

  useEffect(() => {
    if (mostrarLivre) void proxima()
  }, [proxima, mostrarLivre])

  async function confirmar() {
    if (!questao || !escolha) return
    setOcupado(true)
    setAviso(null)
    try {
      setResultado(await aluno.responder(questao.questao, escolha))
      void carregarInicio()
    } catch (x) {
      tratar(x)
    } finally {
      setOcupado(false)
    }
  }

  async function sair() {
    try {
      await aluno.sair()
    } finally {
      router.replace('/aluno')
    }
  }

  if (estado.tipo === 'carregando')
    return <main className="p-10 text-center text-[14px]">Abrindo a Prática…</main>
  if (estado.tipo === 'erro')
    return (
      <main className="p-10 text-center text-[14px]">
        <p>{estado.mensagem}</p>
        <button type="button" onClick={() => void carregarInicio()} className="mt-3 underline">
          Tentar de novo
        </button>
      </main>
    )

  const { inicio } = estado
  const comLiberacao = inicio.componentes.filter(c => c.liberadas > 0)
  const atual = inicio.componentes.find(c => c.componente === componente)

  return (
    <main className="min-h-dvh bg-[var(--background)] text-[var(--foreground)]">
      <header className="border-b border-[var(--border)]">
        <div className="mx-auto flex max-w-3xl items-center justify-between gap-3 px-4 py-3">
          <Logo size={24} textClassName="text-base" />
          <div className="flex items-center gap-3 text-[13px]">
            <span className="text-right">
              <span className="block font-medium">{inicio.nome}</span>
              <span className="block text-[var(--muted-foreground)]">{inicio.turma.nome}</span>
            </span>
            <button
              type="button"
              onClick={sair}
              className="rounded-lg border border-[var(--border)] px-3 py-1.5 font-semibold hover:border-[var(--primary)]"
            >
              Sair
            </button>
          </div>
        </div>
      </header>

      <div className="mx-auto max-w-3xl px-4 py-6">
        {quizAberto ? (
          <QuizDoAluno
            quizId={quizAberto}
            tratar={tratar}
            voltar={() => {
              setQuizAberto(null)
              void carregarInicio()
            }}
          />
        ) : (
          <>
            {avisoDoLink ? (
              <p role="status" className="mb-4 rounded-lg bg-amber-50 px-3 py-2 text-[14px] text-amber-900">
                {avisoDoLink}
              </p>
            ) : null}
            {mostrarLivre && livre && pendentesAgora[0] ? (
              <FaixaDoQuiz quiz={pendentesAgora[0]} abrir={setQuizAberto} />
            ) : null}
            {!quizzesProntos ? (
              <p className="p-6 text-center text-[14px]">Abrindo…</p>
            ) : !mostrarLivre ? (
              <>
                <QuizEmDestaque quiz={pendentesAgora[0]} abrir={setQuizAberto} />
                <OutrosPendentes quizzes={pendentesAgora.slice(1)} abrir={setQuizAberto} />
                <RevisarQuizzes quizzes={quizzes} abrir={setQuizAberto} />
                {comLiberacao.length ? (
                  <p className="mt-8 text-center">
                    <button
                      type="button"
                      onClick={() => setConfirmando(true)}
                      className="text-[13px] text-[var(--muted-foreground)] underline underline-offset-2"
                    >
                      Quero praticar livre antes
                    </button>
                  </p>
                ) : null}
                {confirmando ? (
                  <ConfirmarLivre
                    quiz={pendentesAgora[0]}
                    fazerQuiz={() => {
                      setConfirmando(false)
                      setQuizAberto(pendentesAgora[0].id)
                    }}
                    praticarLivre={() => {
                      setConfirmando(false)
                      setLivre(true)
                    }}
                    fechar={fecharConfirmacao}
                  />
                ) : null}
              </>
            ) : comLiberacao.length === 0 ? (
              <p className="rounded-xl border border-[var(--border)] p-6 text-center text-[15px]">
                Seu professor ainda não liberou questões. Volte mais tarde.
              </p>
            ) : (
              <>
                <div
                  className="flex flex-wrap items-center gap-2"
                  role="tablist"
                  aria-label="Componente"
                >
                  {comLiberacao.map(c => (
                    <button
                      key={c.componente}
                      type="button"
                      role="tab"
                      aria-selected={c.componente === componente}
                      onClick={() => setComponente(c.componente)}
                      className={`rounded-full px-4 py-1.5 text-[14px] font-semibold ${
                        c.componente === componente
                          ? 'bg-[var(--primary)] text-[var(--primary-foreground)]'
                          : 'border border-[var(--border)]'
                      }`}
                    >
                      {COMPONENTES[c.componente] ?? c.nome}
                    </button>
                  ))}
                  {descritores.length > 1 ? (
                    <select
                      value={descritor}
                      onChange={e => setDescritor(e.target.value)}
                      aria-label="Assunto"
                      className="ml-auto max-w-[60%] rounded-lg border border-[var(--border)] bg-transparent px-2 py-1.5 text-[13px]"
                    >
                      <option value="">Todos os assuntos</option>
                      {descritores.map(d => (
                        <option key={d.codigo} value={d.codigo}>
                          {d.codigo}
                          {d.descricao ? ` · ${d.descricao.slice(0, 70)}` : ''}
                        </option>
                      ))}
                    </select>
                  ) : null}
                </div>

                {atual ? (
                  <p className="mt-3 text-[13px] text-[var(--muted-foreground)]">
                    Você já fez {atual.feitas} {atual.feitas === 1 ? 'questão' : 'questões'} de{' '}
                    {COMPONENTES[atual.componente]}
                    {atual.feitas ? ` e acertou ${atual.certas} de primeira` : ''}.
                  </p>
                ) : null}

                {vazio ? (
                  <p className="mt-6 rounded-xl border border-[var(--border)] p-6 text-center">
                    Não há questões para este assunto.
                  </p>
                ) : questao ? (
                  <CartaoDaQuestao
                    questao={questao}
                    escolha={escolha}
                    escolher={setEscolha}
                    resultado={resultado}
                    ocupado={ocupado}
                    confirmar={confirmar}
                    seguir={() => void proxima(questao.questao)}
                  />
                ) : (
                  <p className="mt-6 text-center text-[14px]">Carregando questão…</p>
                )}
              </>
            )}
            {mostrarLivre ? <RevisarQuizzes quizzes={quizzes} abrir={setQuizAberto} /> : null}
          </>
        )}

        {aviso ? (
          <p role="alert" className="mt-4 rounded-lg bg-red-50 px-3 py-2 text-[14px] text-red-800">
            {aviso}
          </p>
        ) : null}
      </div>
    </main>
  )
}
