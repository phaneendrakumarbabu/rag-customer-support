import React from 'react'
import { Settings as SettingsIcon, Key, Shield, Info } from 'lucide-react'
import { settingsApi } from '../api'
import type { Settings } from '../api'
import { useQuery } from '@tanstack/react-query'

const ConfigRow: React.FC<{ label: string; description?: string; value: string; status?: string }> = ({
  label, description, value, status
}) => {
  return (
    <div className="flex items-center justify-between py-3 border-b border-[var(--border)] last:border-0 text-xs w-full">
      <div>
        <p className="font-semibold text-[var(--foreground)]">{label}</p>
        {description && <p className="text-[11px] text-[var(--muted-foreground)]">{description}</p>}
      </div>
      <div className="flex items-center gap-2 font-mono flex-shrink-0">
        <span className="text-[var(--foreground)] bg-[var(--muted)] px-2.5 py-0.5 rounded border border-[var(--border)] font-semibold tabular-nums">
          {value}
        </span>
        {status && (
          <span className={`text-[10px] font-semibold px-2 py-0.5 rounded border uppercase ${
            status === 'LOCAL' || status === 'CONFIGURED'
              ? 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/20'
              : 'bg-[var(--muted)] text-[var(--muted-foreground)] border-[var(--border)]'
          }`}>
            {status}
          </span>
        )}
      </div>
    </div>
  )
}

const SettingsView: React.FC = () => {
  const { data: settings, isLoading } = useQuery<Settings>({
    queryKey: ['settings'],
    queryFn: settingsApi.get,
  })

  return (
    <div className="h-full overflow-y-auto p-4 sm:p-8 bg-[var(--background)] w-full">
      <div className="max-w-6xl w-full mx-auto space-y-6 animate-fade-in">

        {/* Page Header */}
        <div className="p-4.5 rounded-[var(--radius-xl)] glass-card shadow-2xs w-full">
          <h1 className="text-sm sm:text-base font-semibold text-[var(--foreground)] tracking-tight">
            Pipeline Settings & Environment Configuration
          </h1>
          <p className="text-xs text-[var(--muted-foreground)] mt-0.5 font-mono">
            Active manager selections, API key verification, and agent guardrails
          </p>
        </div>

        {isLoading ? (
          <div className="space-y-3 w-full">{[1, 2, 3, 4].map(i => <div key={i} className="h-24 shimmer rounded-xl" />)}</div>
        ) : settings ? (
          <div className="space-y-6 w-full">

            {/* Active Pipeline Stage Providers (Base Surface) */}
            <section className="p-4.5 rounded-[var(--radius-xl)] bg-[var(--card)] border border-[var(--border)] space-y-2 shadow-2xs w-full">
              <div className="flex items-center gap-2 border-b border-[var(--border)] pb-2.5 mb-1">
                <SettingsIcon size={15} className="text-[var(--foreground)]" />
                <h2 className="text-xs font-semibold text-[var(--foreground)] uppercase tracking-wider">
                  Active Manager Selections
                </h2>
              </div>
              <ConfigRow label="Generator Provider" description="LLM used for draft answer generation & evaluation" value={settings.generator_provider} />
              <ConfigRow label="Embedder Provider" description="Model used for text vectorization & caching" value={settings.embedder_provider} />
              <ConfigRow label="Retriever Manager" description="Search engine architecture (Hybrid Dense+Sparse)" value={settings.retriever_provider} />
              <ConfigRow label="Chunker Strategy" description="Document segmentation strategy (Sentence / Markdown)" value={settings.chunker_provider} />
            </section>

            {/* API Keys Verification (Masked for Security) Level 1 Glass Card */}
            <section className="p-4.5 rounded-[var(--radius-xl)] glass-card space-y-2 shadow-2xs w-full">
              <div className="flex items-center gap-2 border-b border-[var(--border)] pb-2.5 mb-1">
                <Key size={15} className="text-[var(--foreground)]" />
                <h2 className="text-xs font-semibold text-[var(--foreground)] uppercase tracking-wider">
                  Cloud API Credentials & Security
                </h2>
              </div>
              {settings.providers
                .filter(p => p.name.startsWith('generator:'))
                .map(p => {
                  const name = p.name.replace('generator:', '')
                  const displayStatus = p.status === 'LOCAL' ? 'LOCAL' :
                    p.status === 'NOT_CONFIGURED' ? 'NOT CONFIGURED' : p.status
                  return (
                    <ConfigRow
                      key={p.name}
                      label={`${name.charAt(0).toUpperCase() + name.slice(1)} Key`}
                      description={`Required if GENERATOR_PROVIDER=${name}`}
                      value={p.status === 'LOCAL' ? 'Local / No Key Needed' :
                        p.status === 'NOT_CONFIGURED' ? 'Not Configured' : '••••••••••••••••'}
                      status={displayStatus}
                    />
                  )
                })}
            </section>

            {/* Agent Guardrails & Thresholds (Base Surface) */}
            <section className="p-4.5 rounded-[var(--radius-xl)] bg-[var(--card)] border border-[var(--border)] space-y-2 shadow-2xs w-full">
              <div className="flex items-center gap-2 border-b border-[var(--border)] pb-2.5 mb-1">
                <Shield size={15} className="text-[var(--foreground)]" />
                <h2 className="text-xs font-semibold text-[var(--foreground)] uppercase tracking-wider">
                  LangGraph Agent Guardrails
                </h2>
              </div>
              <ConfigRow label="Max Agent Retries" description="Maximum re-generation attempts if groundedness fails" value={String(settings.max_agent_retries)} />
              <ConfigRow label="Groundedness Score Threshold" description="Minimum confidence score required for factual pass" value={String(settings.groundedness_threshold)} />
              <ConfigRow label="Rerank Min Relevance" description="Minimum score threshold for retrieved context chunks" value={String(settings.min_relevance_score)} />
            </section>

            {/* Note banner */}
            <div className="p-4 rounded-[var(--radius-xl)] bg-[var(--muted)]/50 border border-[var(--border)] flex items-start gap-3 text-xs text-[var(--muted-foreground)] w-full">
              <Info size={16} className="text-[var(--foreground)] flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-semibold text-[var(--foreground)] mb-0.5">Editing Environment Secrets</p>
                <p className="leading-relaxed">
                  To update API keys or change default providers, modify the <code className="font-mono bg-[var(--card)] px-1.5 py-0.5 rounded border border-[var(--border)] text-[var(--foreground)]">.env</code> file in your project root and restart the backend server. Runtime retrieval hyperparameters can be tuned live from the Providers view.
                </p>
              </div>
            </div>

          </div>
        ) : (
          <p className="text-xs text-[var(--muted-foreground)]">Failed to load settings.</p>
        )}
      </div>
    </div>
  )
}

export default SettingsView
