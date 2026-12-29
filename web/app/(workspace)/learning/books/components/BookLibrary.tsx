'use client'

import { pageGridClass } from '@/components/layout/FeaturePage'
import { libraryItemKey } from '@/lib/learning-library'
import { Estante } from '@/features/edutrilha/livros/Estante'
import { SEM_LIVROS_PUBLICADOS } from '@/features/edutrilha/livros/CaminhosDoProfessor'

import {
  LearningShell,
  LearningEmptyState,
  LearningErrorState,
  LearningSkeleton,
} from '@/components/learning/LearningShell'

import { useMemo, useState } from 'react'
import {
  BookOpen,
  Clock3,
  FileText,
  GraduationCap,
  Layers,
  Loader2,
  Plus,
  Search,
  Sparkles,
  Trash2,
} from 'lucide-react'
import { useTranslation } from 'react-i18next'

import type { Book, BookStatus } from '@/lib/book-types'
import { formatRelativeTime } from '@/lib/relative-time'
import Tooltip from '@/shared/ui/Tooltip'

const STATUS_STYLES: Record<BookStatus, { label: string; className: string; dot: string }> = {
  draft: {
    label: 'Draft',
    className: 'bg-amber-50 text-amber-700 dark:bg-amber-500/10 dark:text-amber-300',
    dot: 'bg-amber-500',
  },
  spine_ready: {
    label: 'Outline',
    className: 'bg-sky-50 text-sky-700 dark:bg-sky-500/10 dark:text-sky-300',
    dot: 'bg-sky-500',
  },
  compiling: {
    label: 'Compiling',
    className: 'bg-violet-50 text-violet-700 dark:bg-violet-500/10 dark:text-violet-300',
    dot: 'bg-violet-500 animate-pulse',
  },
  paused: {
    label: 'Paused',
    className: 'bg-amber-50 text-amber-700 dark:bg-amber-500/10 dark:text-amber-300',
    dot: 'bg-amber-500',
  },
  ready: {
    label: 'Ready',
    className: 'bg-emerald-50 text-emerald-700 dark:bg-emerald-500/10 dark:text-emerald-300',
    dot: 'bg-emerald-500',
  },
  error: {
    label: 'Error',
    className: 'bg-rose-50 text-rose-700 dark:bg-rose-500/10 dark:text-rose-300',
    dot: 'bg-rose-500',
  },
  archived: {
    label: 'Archived',
    className: 'bg-zinc-100 text-zinc-600 dark:bg-zinc-500/10 dark:text-zinc-400',
    dot: 'bg-zinc-400',
  },
}

export interface BookLibraryProps {
  books: Book[]
  loading: boolean
  error?: string | null
  onRetry?: () => void
  canCreate: boolean
  onNewBook: () => void
  onSelectBook: (id: string) => void
  onDeleteBook: (id: string) => void
}

export default function BookLibrary({
  books,
  loading,
  error,
  onRetry,
  canCreate,
  onNewBook,
  onSelectBook,
  onDeleteBook,
}: BookLibraryProps) {
  const { t, i18n } = useTranslation()
  const [query, setQuery] = useState('')
  const [pendingDeleteId, setPendingDeleteId] = useState<string | null>(null)

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    if (!q) return books
    return books.filter(b => {
      const t = (b.title || '').toLowerCase()
      const d = (b.description || '').toLowerCase()
      return t.includes(q) || d.includes(q)
    })
  }, [books, query])

  const stats = useMemo(() => {
    const total = books.length
    const ready = books.filter(b => b.status === 'ready').length
    const inProgress = books.filter(
      b =>
        b.status === 'compiling' ||
        b.status === 'paused' ||
        b.status === 'spine_ready' ||
        b.status === 'draft'
    ).length
    const chapters = books.reduce((acc, b) => acc + (b.chapter_count || 0), 0)
    return { total, ready, inProgress, chapters }
  }, [books])

  return (
    <LearningShell
      title={t('Books')}
      subtitle={t('Generate, browse and study your AI-authored books.')}
      action={
        canCreate && (
          <button
            type="button"
            onClick={onNewBook}
            className="inline-flex h-8 items-center gap-1.5 rounded-lg bg-[var(--primary)] px-3 text-xs font-semibold text-[var(--primary-foreground)]"
          >
            <Plus size={14} />
            {t('New book')}
          </button>
        )
      }
    >
      <div
        className="mb-6 flex flex-wrap items-center gap-x-5 gap-y-3"
        role="search"
        aria-label={t('Search books')}
      >
        <div className="relative min-w-48 flex-1 sm:max-w-sm">
          <Search
            size={14}
            className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-[var(--muted-foreground)]"
          />
          <input
            aria-label={t('Search books')}
            value={query}
            onChange={event => setQuery(event.target.value)}
            placeholder={t('Search books')}
            className="h-9 w-full rounded-lg border border-[var(--border)] bg-[var(--background)] pl-9 pr-3 text-sm outline-none focus:border-primary focus:ring-2 focus:ring-primary/15"
          />
        </div>
      </div>
      <div>
        {/* Stats row */}
        <div className="mb-6 grid grid-cols-2 gap-3 sm:grid-cols-4">
          <StatCard icon={<BookOpen size={14} />} label={t('Total books')} value={stats.total} />
          <StatCard
            icon={<Sparkles size={14} />}
            label={t('Ready')}
            value={stats.ready}
            accent="text-emerald-600 dark:text-emerald-400"
          />
          <StatCard
            icon={<Loader2 size={14} />}
            label={t('In progress')}
            value={stats.inProgress}
            accent="text-violet-600 dark:text-violet-400"
          />
          <StatCard icon={<Layers size={14} />} label={t('Chapters')} value={stats.chapters} />
        </div>

        {/* Section heading */}
        <div className="mb-3 flex items-end justify-between">
          <div>
            <div className="text-[11px] font-semibold uppercase tracking-[0.16em] text-[var(--muted-foreground)]">
              {t('My library')}
            </div>
            <div className="text-xs text-[var(--muted-foreground)]/80">
              {t('{{shown}} of {{total}} books', {
                shown: filtered.length,
                total: books.length,
              })}
              {query ? ` · ${t('matching “{{query}}”', { query })}` : ''}
            </div>
          </div>
        </div>

        {error && <LearningErrorState message={error} onRetry={onRetry} />}
        {loading ? (
          <LearningSkeleton />
        ) : books.length === 0 ? (
          error ? null : (
            <EmptyState onNewBook={canCreate ? onNewBook : undefined} />
          )
        ) : filtered.length === 0 ? (
          <div className="rounded-xl border border-dashed border-[var(--border)] bg-[var(--secondary)]/30 px-6 py-12 text-center text-sm text-[var(--muted-foreground)]">
            {t('No books match “{{query}}”.', { query })}
          </div>
        ) : (
          // fork (EduTrilha): estante em prateleira, spec 20261228-1625-capa-por-ia (D6)
          <Estante livros={filtered} onSelectBook={onSelectBook} onDeleteBook={onDeleteBook} />
        )}
      </div>
    </LearningShell>
  )
}

function StatCard({
  icon,
  label,
  value,
  accent,
}: {
  icon: React.ReactNode
  label: string
  value: number
  accent?: string
}) {
  return (
    <div className="rounded-xl border border-[var(--border)] bg-[var(--secondary)]/40 px-4 py-3">
      <div className="flex items-center gap-1.5 text-[11px] font-medium uppercase tracking-wider text-[var(--muted-foreground)]">
        <span className={accent || 'text-[var(--muted-foreground)]'}>{icon}</span>
        {label}
      </div>
      <div className={`mt-1 text-xl font-semibold ${accent || 'text-[var(--foreground)]'}`}>
        {value}
      </div>
    </div>
  )
}

function EmptyState({ onNewBook }: { onNewBook?: () => void }) {
  const { t } = useTranslation()
  return (
    <LearningEmptyState
      icon={<BookOpen size={28} />}
      title={t('No books yet')}
      // fork (EduTrilha): quem só lê não cria livro; vê o aviso dos publicados (spec 20261228-0008, D4).
      description={onNewBook ? t(
        'Create your first AI-generated book from a knowledge base, chat selections or simply a topic.'
      ) : SEM_LIVROS_PUBLICADOS}
      action={
        onNewBook && (
          <button
            type="button"
            onClick={onNewBook}
            className="inline-flex h-8 items-center gap-1.5 rounded-lg bg-[var(--primary)] px-3 text-sm text-[var(--primary-foreground)]"
          >
            <Plus size={14} />
            {t('New book')}
          </button>
        )
      }
    />
  )
}
