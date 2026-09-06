import React, { useState } from 'react'
import { Search as SearchIcon, ChevronDown, ChevronUp, Layers, Cpu, Sparkles, Filter, CheckCircle2 } from 'lucide-react'
import { retrievalApi } from '../api'
import type { ChatResponse } from '../api'

interface ResultItem {
  chunk: Record<string, unknown>
  score: number
}

const ScoreBadge: React.FC<{ score: number; accentClass?: string }> = ({ score, accentClass = '' }) => (
  <span className={`font-mono text-[11px] tabular-nums px-2 py-0.5 rounded border font-semibold ${accentClass}`}>
    {score.toFixed(4)}
  </span>
)

interface ResultColumnProps {
  items: ResultItem[]
  label: string
  tag: string
  accentBorder: string
  tagBg: string
  badgeAccent: string
  icon: React.ReactNode
  stageNumber: number
}

const ResultColumn: React.FC<ResultColumnProps> = ({
  items, label, tag, accentBorder, tagBg, badgeAccent, icon, stageNumber
}) => {
  const [expanded, setExpanded] = useState(false)
  const show = expanded ? items : items.slice(0, 3)

  return (
    <div className={`glass-card rounded-[var(--radius-xl)] p-4 space-y-3 shadow-2xs w-full flex flex-col justify-between border-t-2 ${accentBorder} relative`}>
      <div className="space-y-3">
        {/* Stage Header */}
        <div className="flex items-center justify-between border-b border-[var(--border)] pb-2.5">
          <div className="flex items-center gap-2 min-w-0">
            <span className="w-5 h-5 rounded-full bg-[var(--muted)] border border-[var(--border)] flex items-center justify-center font-mono text-[10px] font-bold text-[var(--muted-foreground)]">
              {stageNumber}
            </span>
            <div className="flex items-center gap-1.5 min-w-0">
              <div className="text-[var(--foreground)]">{icon}</div>
              <span className={`text-[10px] font-mono font-semibold uppercase px-2 py-0.5 rounded border ${tagBg}`}>
                {tag}
              </span>
              <span className="text-xs font-semibold text-[var(--foreground)] truncate">{label}</span>
            </div>
          </div>
          <span className="text-[11px] font-mono text-[var(--muted-foreground)] flex-shrink-0 tabular-nums">{items.length} items</span>
        </div>

        {!items.length ? (
          <p className="text-xs text-[var(--muted-foreground)] italic py-6 text-center">No candidates in this stage.</p>
        ) : (
          <div className="space-y-2">
            {show.map((item, i) => {
              const c = item.chunk
              return (
                <div key={i} className="bg-[var(--muted)]/40 border border-[var(--border)] rounded-[var(--radius-md)] p-3 space-y-1.5 hover:border-[var(--ring)] transition-all">
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <p className="text-xs font-semibold text-[var(--foreground)] font-mono truncate">
                        {String(c.source_file || 'unknown')}
                      </p>
                      <p className="text-[10px] text-[var(--muted-foreground)] truncate">
                        {String(c.section_heading || 'General')}
                      </p>
                    </div>
                    <ScoreBadge score={item.score} accentClass={badgeAccent} />
                  </div>
                  <p className="text-[11px] text-[var(--foreground)] leading-relaxed line-clamp-3 font-sans">
                    {String(c.content || '').slice(0, 180)}
                    {String(c.content || '').length > 180 ? '…' : ''}
                  </p>
                </div>
              )
            })}
          </div>
        )}
      </div>

      {items.length > 3 && (
        <button
          onClick={() => setExpanded(!expanded)}
          className="flex items-center gap-1 text-[11px] font-mono text-[var(--muted-foreground)] hover:text-[var(--foreground)] transition-colors pt-2 cursor-pointer"
        >
          {expanded ? <><ChevronUp size={12} /> Show top 3</> : <><ChevronDown size={12} /> View all ({items.length})</>}
        </button>
      )}
    </div>
  )
}

const RetrievalInspectorView: React.FC = () => {
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<ChatResponse | null>(null)
  const [error, setError] = useState('')

  const inspect = async () => {
    if (!query.trim() || loading) return
    setLoading(true)
    setError('')
    setResult(null)
    try {
      const res = await retrievalApi.inspect(query)
      setResult(res)
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="h-full overflow-y-auto p-4 sm:p-8 bg-[var(--background)] w-full">
      <div className="max-w-7xl w-full mx-auto space-y-6 animate-fade-in">

        {/* Page Header */}
        <div className="p-4.5 rounded-[var(--radius-xl)] glass-card shadow-2xs w-full">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-sm sm:text-base font-semibold text-[var(--foreground)] tracking-tight flex items-center gap-2">
                <Layers size={16} className="text-indigo-500" />
                Hybrid Retrieval Pipeline Inspector
              </h1>
              <p className="text-xs text-[var(--muted-foreground)] mt-0.5">
                Trace query optimization, dual-channel Dense + Sparse retrieval, RRF rank fusion, and score-threshold reranking.
              </p>
            </div>
            <div className="hidden sm:flex items-center gap-2 text-xs font-mono text-[var(--muted-foreground)]">
              <span className="px-2 py-0.5 bg-[var(--muted)] border border-[var(--border)] rounded text-[10px] font-semibold text-blue-600 dark:text-blue-400">Dense</span>
              <span>+</span>
              <span className="px-2 py-0.5 bg-[var(--muted)] border border-[var(--border)] rounded text-[10px] font-semibold text-amber-600 dark:text-amber-400">Sparse</span>
              <span>➔</span>
              <span className="px-2 py-0.5 bg-[var(--muted)] border border-[var(--border)] rounded text-[10px] font-semibold text-purple-600 dark:text-purple-400">RRF</span>
              <span>➔</span>
              <span className="px-2 py-0.5 bg-[var(--muted)] border border-[var(--border)] rounded text-[10px] font-semibold text-emerald-600 dark:text-emerald-400">Context</span>
            </div>
          </div>
        </div>

        {/* Query Input Box */}
        <div className="flex gap-2.5 w-full">
          <div className="flex-1 relative">
            <SearchIcon size={14} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-[var(--muted-foreground)]" />
            <input
              value={query}
              onChange={e => setQuery(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && inspect()}
              placeholder="Type a customer question to trace retrieval (e.g. 'How do I reset 2FA?')"
              className="w-full bg-[var(--card)] border border-[var(--border)] rounded-[var(--radius-lg)] pl-10 pr-4 py-2.5 text-xs sm:text-sm text-[var(--foreground)] placeholder-[var(--muted-foreground)] outline-none focus:border-[var(--ring)] transition-colors font-sans"
            />
          </div>
          <button
            onClick={inspect}
            disabled={!query.trim() || loading}
            className="px-5 py-2.5 bg-[var(--primary)] text-[var(--primary-foreground)] text-xs font-semibold rounded-[var(--radius-lg)] hover:opacity-90 disabled:opacity-30 transition-opacity cursor-pointer flex-shrink-0"
          >
            {loading ? 'Inspecting…' : 'Inspect Query'}
          </button>
        </div>

        {error && (
          <div className="text-xs text-[var(--destructive)] bg-[var(--card)] border border-[var(--destructive)] rounded-xl p-3.5 w-full">
            {error}
          </div>
        )}

        {loading && (
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 w-full">
            {[1, 2, 3, 4].map(i => <div key={i} className="h-56 shimmer rounded-[var(--radius-xl)]" />)}
          </div>
        )}

        {result && (
          <div className="space-y-6 animate-fade-in w-full">
            {/* Query Optimization Card */}
            <div className="p-4.5 rounded-[var(--radius-xl)] glass-card space-y-3 shadow-2xs w-full">
              <p className="text-[10px] font-mono font-semibold uppercase tracking-wider text-[var(--muted-foreground)] flex items-center gap-1.5">
                <Sparkles size={12} className="text-indigo-500" />
                Stage 0: Intent Classification & Query Rewrite
              </p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs font-mono">
                <div className="p-3 rounded-[var(--radius-md)] bg-[var(--muted)]/50 border border-[var(--border)] space-y-1">
                  <p className="text-[10px] text-[var(--muted-foreground)] uppercase">Original Query</p>
                  <p className="text-[var(--foreground)] font-medium">{result.query}</p>
                </div>
                <div className="p-3 rounded-[var(--radius-md)] bg-[var(--muted)]/50 border border-[var(--border)] space-y-1">
                  <p className="text-[10px] text-[var(--muted-foreground)] uppercase">Optimized Search Query</p>
                  <p className="text-[var(--foreground)] font-medium">{result.rewritten_query || result.query}</p>
                </div>
              </div>
              {result.intent && (
                <div className="flex items-center gap-2 text-xs pt-1">
                  <span className="text-[11px] text-[var(--muted-foreground)] font-mono">Classified Intent:</span>
                  <span className="text-[10px] font-mono px-2.5 py-0.5 bg-[var(--muted)] text-[var(--foreground)] border border-[var(--border)] rounded font-semibold uppercase">
                    {result.intent}
                  </span>
                </div>
              )}
            </div>

            {/* Connected Retrieval Flow Pipeline */}
            <div className="relative">
              {/* Desktop Flow Connector Line */}
              <div className="hidden xl:block absolute top-1/2 left-0 right-0 h-0.5 bg-[var(--border)] -translate-y-1/2 z-0" />

              <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 w-full relative z-10">
                <ResultColumn
                  stageNumber={1}
                  items={result.retrieval.dense}
                  label="Dense Vector"
                  tag="QDRANT"
                  accentBorder="border-blue-500"
                  tagBg="bg-blue-500/10 text-blue-600 dark:text-blue-400 border-blue-500/20"
                  badgeAccent="bg-blue-500/10 text-blue-600 dark:text-blue-400 border-blue-500/20"
                  icon={<Cpu size={14} />}
                />
                <ResultColumn
                  stageNumber={2}
                  items={result.retrieval.sparse}
                  label="Sparse Keyword"
                  tag="BM25"
                  accentBorder="border-amber-500"
                  tagBg="bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/20"
                  badgeAccent="bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/20"
                  icon={<Filter size={14} />}
                />
                <ResultColumn
                  stageNumber={3}
                  items={result.retrieval.fused}
                  label="RRF Rank Fusion"
                  tag="RRF-60"
                  accentBorder="border-purple-500"
                  tagBg="bg-purple-500/10 text-purple-600 dark:text-purple-400 border-purple-500/20"
                  badgeAccent="bg-purple-500/10 text-purple-600 dark:text-purple-400 border-purple-500/20"
                  icon={<Layers size={14} />}
                />
                <ResultColumn
                  stageNumber={4}
                  items={result.retrieval.final}
                  label="Final Context"
                  tag="TOP-K"
                  accentBorder="border-emerald-500"
                  tagBg="bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/20"
                  badgeAccent="bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/20"
                  icon={<CheckCircle2 size={14} />}
                />
              </div>
            </div>

            {/* Pipeline Execution Timings */}
            {result.timings && Object.keys(result.timings).length > 0 && (
              <div className="p-4.5 rounded-[var(--radius-xl)] glass-card space-y-2.5 shadow-2xs w-full">
                <p className="text-[10px] font-mono font-semibold uppercase tracking-wider text-[var(--muted-foreground)]">
                  Pipeline Execution Latency Breakdown
                </p>
                <div className="flex flex-wrap gap-2 text-xs font-mono">
                  {Object.entries(result.timings).map(([k, v]) => (
                    <div key={k} className="px-3.5 py-1.5 rounded-[var(--radius-md)] bg-[var(--muted)] border border-[var(--border)] tabular-nums">
                      <span className="text-[var(--muted-foreground)]">{k}: </span>
                      <span className="text-[var(--foreground)] font-semibold">{v}ms</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

      </div>
    </div>
  )
}

export default RetrievalInspectorView
