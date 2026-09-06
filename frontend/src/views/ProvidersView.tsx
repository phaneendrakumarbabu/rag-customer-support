import React from 'react'
import { Cpu, Sliders, CheckCircle2, Sparkles } from 'lucide-react'
import { settingsApi } from '../api'
import type { Settings as SettingsType } from '../api'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'

const StatusBadge: React.FC<{ status: string }> = ({ status }) => {
  const isOk = status === 'LOCAL' || status === 'CLOUD' || status === 'CONFIGURED'
  return (
    <span className={`text-[10px] font-mono font-semibold px-2 py-0.5 rounded border uppercase ${
      isOk
        ? 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/20'
        : 'bg-[var(--muted)] text-[var(--muted-foreground)] border-[var(--border)]'
    }`}>
      {status}
    </span>
  )
}

const Slider: React.FC<{
  label: string
  description: string
  value: number
  min: number
  max: number
  step: number
  onChange: (v: number) => void
  suffix?: string
}> = ({ label, description, value, min, max, step, onChange, suffix = '' }) => (
  <div className="space-y-2 p-3.5 rounded-[var(--radius-lg)] bg-[var(--muted)]/40 border border-[var(--border)] w-full">
    <div className="flex items-center justify-between gap-2">
      <div>
        <p className="text-xs font-semibold text-[var(--foreground)]">{label}</p>
        <p className="text-[11px] text-[var(--muted-foreground)]">{description}</p>
      </div>
      <span className="font-mono text-xs font-semibold px-2.5 py-0.5 bg-[var(--card)] border border-[var(--border)] rounded-[var(--radius-sm)] text-[var(--foreground)] flex-shrink-0 tabular-nums">
        {value}{suffix}
      </span>
    </div>
    <input
      type="range"
      min={min}
      max={max}
      step={step}
      value={value}
      onChange={e => onChange(parseFloat(e.target.value))}
      className="w-full accent-[var(--primary)] h-1.5 cursor-pointer"
    />
  </div>
)

const ProvidersView: React.FC = () => {
  const qc = useQueryClient()
  const { data: settings, isLoading } = useQuery<SettingsType>({
    queryKey: ['settings'],
    queryFn: settingsApi.get,
  })

  const patchMut = useMutation({
    mutationFn: (data: Partial<SettingsType>) => settingsApi.patch(data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['settings'] }),
  })

  const generators = settings?.providers.filter(p => p.name.startsWith('generator:')) || []
  const embedders = settings?.providers.filter(p => p.name.startsWith('embedder:')) || []

  const patch = (data: Partial<SettingsType>) => patchMut.mutate(data)

  return (
    <div className="h-full overflow-y-auto p-4 sm:p-8 bg-[var(--background)] w-full">
      <div className="max-w-6xl w-full mx-auto space-y-6 animate-fade-in">

        {/* Page Header */}
        <div className="p-4.5 rounded-[var(--radius-xl)] glass-card shadow-2xs w-full">
          <h1 className="text-sm sm:text-base font-semibold text-[var(--foreground)] tracking-tight">
            AI Providers & Parameters
          </h1>
          <p className="text-xs text-[var(--muted-foreground)] mt-0.5">
            Manage active LLM generators, embedding models, vector store connections, and retrieval thresholds.
          </p>
        </div>

        {isLoading ? (
          <div className="space-y-3 w-full">{[1, 2, 3].map(i => <div key={i} className="h-28 shimmer rounded-xl" />)}</div>
        ) : settings ? (
          <div className="space-y-6 w-full">

            {/* Generator Providers Grid */}
            <section className="p-4.5 rounded-[var(--radius-xl)] glass-card space-y-3.5 shadow-2xs w-full">
              <div className="flex items-center gap-2 border-b border-[var(--border)] pb-2.5">
                <Cpu size={15} className="text-[var(--foreground)]" />
                <h2 className="text-xs font-semibold text-[var(--foreground)] uppercase tracking-wider">
                  Generator LLM Providers
                </h2>
              </div>
              {patchMut.isError && (
                <p className="text-xs text-rose-600 dark:text-rose-400">
                  {(patchMut.error as Error)?.message || 'Failed to update provider. Check configuration.'}
                </p>
              )}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 w-full">
                {generators.map(p => {
                  const name = p.name.replace('generator:', '')
                  const disabled = p.status === 'NOT_CONFIGURED'
                  return (
                    <div
                      key={p.name}
                      onClick={() => !disabled && patch({ generator_provider: name })}
                      className={`p-4 rounded-[var(--radius-lg)] border transition-all flex flex-col justify-between space-y-3 w-full ${
                        disabled
                          ? 'opacity-60 cursor-not-allowed bg-[var(--card)] border-[var(--border)]'
                          : 'cursor-pointer'
                      } ${
                        p.selected
                          ? 'bg-[var(--muted)] border-[var(--ring)] shadow-2xs ring-1 ring-[var(--ring)]'
                          : 'bg-[var(--card)] border-[var(--border)] hover:border-[var(--muted-foreground)]'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-semibold text-[var(--foreground)] capitalize">{name}</span>
                        <StatusBadge status={p.status} />
                      </div>
                      <p className="font-mono text-[11px] text-[var(--muted-foreground)] truncate">{p.model}</p>
                      <div className="flex items-center gap-1.5 pt-1 text-[10px] font-mono">
                        {p.selected ? (
                          <span className="text-emerald-600 dark:text-emerald-400 font-semibold flex items-center gap-1">
                            <CheckCircle2 size={12} /> Active Generator
                          </span>
                        ) : disabled ? (
                          <span className="text-[var(--muted-foreground)]">Set GEMINI_API_KEY in .env</span>
                        ) : (
                          <span className="text-[var(--muted-foreground)]">Click to activate</span>
                        )}
                      </div>
                    </div>
                  )
                })}
              </div>
            </section>

            {/* Embedder Providers Grid */}
            <section className="p-4.5 rounded-[var(--radius-xl)] glass-card space-y-3.5 shadow-2xs w-full">
              <div className="flex items-center gap-2 border-b border-[var(--border)] pb-2.5">
                <Sparkles size={15} className="text-[var(--foreground)]" />
                <h2 className="text-xs font-semibold text-[var(--foreground)] uppercase tracking-wider">
                  Embedding Model Providers
                </h2>
              </div>
              <p className="text-[11px] text-[var(--muted-foreground)]">
                Changing the embedder requires a knowledge-base rebuild so vectors match the new model.
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 w-full">
                {embedders.map(p => {
                  const name = p.name.replace('embedder:', '')
                  const disabled = p.status === 'NOT_CONFIGURED'
                  return (
                    <div
                      key={p.name}
                      onClick={() => !disabled && patch({ embedder_provider: name })}
                      className={`p-3.5 rounded-[var(--radius-lg)] border flex flex-col justify-between space-y-2 w-full ${
                        disabled ? 'opacity-60 cursor-not-allowed' : 'cursor-pointer'
                      } ${
                        p.selected
                          ? 'bg-[var(--muted)] border-[var(--ring)] ring-1 ring-[var(--ring)]'
                          : 'bg-[var(--card)] border-[var(--border)] hover:border-[var(--muted-foreground)]'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-semibold text-[var(--foreground)] capitalize">{name}</span>
                        <StatusBadge status={p.status} />
                      </div>
                      <p className="font-mono text-[10px] text-[var(--muted-foreground)] truncate">{p.model}</p>
                    </div>
                  )
                })}
              </div>
            </section>

            {/* Retrieval Configuration Knobs */}
            <section className="p-4.5 rounded-[var(--radius-xl)] glass-card space-y-3.5 shadow-2xs w-full">
              <div className="flex items-center gap-2 border-b border-[var(--border)] pb-2.5">
                <Sliders size={15} className="text-[var(--foreground)]" />
                <h2 className="text-xs font-semibold text-[var(--foreground)] uppercase tracking-wider">
                  Retrieval Pipeline Hyperparameters
                </h2>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 w-full">
                <Slider
                  label="Dense Vector Top-K"
                  description="Number of candidate chunks retrieved from Qdrant via cosine distance"
                  value={settings.dense_top_k}
                  min={1} max={20} step={1}
                  onChange={v => patch({ dense_top_k: v })}
                />
                <Slider
                  label="Sparse Keyword Top-K"
                  description="Number of candidate chunks retrieved from BM25 Okapi index"
                  value={settings.sparse_top_k}
                  min={1} max={20} step={1}
                  onChange={v => patch({ sparse_top_k: v })}
                />
                <Slider
                  label="Final Context Top-K"
                  description="Maximum chunks included in the LLM prompt context window"
                  value={settings.final_top_k}
                  min={1} max={10} step={1}
                  onChange={v => patch({ final_top_k: v })}
                />
                <Slider
                  label="RRF K Constant"
                  description="Reciprocal Rank Fusion smoothing parameter (default: 60)"
                  value={settings.rrf_k}
                  min={1} max={200} step={1}
                  onChange={v => patch({ rrf_k: v })}
                />
                <Slider
                  label="Min Relevance Threshold"
                  description="Minimum normalized score required to pass reranking"
                  value={settings.min_relevance_score}
                  min={0} max={1} step={0.01}
                  onChange={v => patch({ min_relevance_score: v })}
                />
              </div>
            </section>

          </div>
        ) : (
          <p className="text-xs text-[var(--muted-foreground)]">Failed to load providers settings.</p>
        )}
      </div>
    </div>
  )
}

export default ProvidersView
