import React from 'react'
import { Activity, Database, Cpu, Clock, AlertCircle, Server, Layers, RefreshCw } from 'lucide-react'
import { healthApi } from '../api'
import type { HealthStatus } from '../api'
import { useQuery } from '@tanstack/react-query'

const StatusDot: React.FC<{ ok: boolean }> = ({ ok }) => (
  <div className={`w-2.5 h-2.5 rounded-full ${ok ? 'bg-emerald-500 shadow-xs' : 'bg-rose-500 shadow-xs'}`} />
)

const ServiceCard: React.FC<{
  label: string
  sublabel: string
  status: string
  ok: boolean
  icon: React.ReactNode
}> = ({ label, sublabel, status, ok, icon }) => (
  <div className="p-4.5 rounded-[var(--radius-xl)] glass-card flex flex-col justify-between space-y-3 shadow-2xs w-full">
    <div className="flex items-center justify-between">
      <div className="w-9 h-9 rounded-lg bg-[var(--muted)] text-[var(--foreground)] flex items-center justify-center border border-[var(--border)]">
        {icon}
      </div>
      <div className="flex items-center gap-1.5 font-mono text-[10px] uppercase font-semibold">
        <StatusDot ok={ok} />
        <span className={ok ? 'text-emerald-600 dark:text-emerald-400' : 'text-rose-600 dark:text-rose-400'}>
          {ok ? 'Operational' : 'Degraded'}
        </span>
      </div>
    </div>
    <div>
      <p className="text-xs font-semibold text-[var(--foreground)]">{label}</p>
      <p className="text-[11px] text-[var(--muted-foreground)] font-mono truncate">{sublabel}</p>
    </div>
    <div className="pt-2 border-t border-[var(--border)] flex items-center justify-between text-[10px] font-mono text-[var(--muted-foreground)]">
      <span>Status output</span>
      <span className="font-semibold text-[var(--foreground)] tabular-nums">{status}</span>
    </div>
  </div>
)

const SystemHealthView: React.FC = () => {
  const { data: health, isLoading, error, refetch } = useQuery<HealthStatus>({
    queryKey: ['health'],
    queryFn: healthApi.get,
    refetchInterval: 10_000,
  })

  const formatUptime = (secs: number) => {
    const h = Math.floor(secs / 3600)
    const m = Math.floor((secs % 3600) / 60)
    const s = Math.floor(secs % 60)
    if (h > 0) return `${h}h ${m}m`
    if (m > 0) return `${m}m ${s}s`
    return `${s}s`
  }

  return (
    <div className="h-full overflow-y-auto p-4 sm:p-8 bg-[var(--background)] w-full">
      <div className="max-w-6xl w-full mx-auto space-y-6 animate-fade-in">

        {/* Page Header */}
        <div className="flex items-center justify-between p-4.5 rounded-[var(--radius-xl)] glass-card shadow-2xs w-full">
          <div>
            <h1 className="text-sm sm:text-base font-semibold text-[var(--foreground)] tracking-tight">
              System Operations & Service Health
            </h1>
            <p className="text-xs text-[var(--muted-foreground)] mt-0.5 font-mono">
              Live status, vector index sizes, cache capacity, and runtime dependencies
            </p>
          </div>
          <button
            onClick={() => refetch()}
            className="flex items-center gap-1.5 text-xs font-medium px-3.5 py-2 bg-[var(--muted)] border border-[var(--border)] rounded-[var(--radius-md)] text-[var(--foreground)] hover:bg-[var(--accent)] transition-colors cursor-pointer"
          >
            <RefreshCw size={13} />
            <span>Refresh</span>
          </button>
        </div>

        {isLoading && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 w-full">
            {[1, 2, 3, 4, 5, 6].map(i => <div key={i} className="h-32 shimmer rounded-xl" />)}
          </div>
        )}

        {error && (
          <div className="p-4 rounded-xl bg-[var(--card)] border border-[var(--destructive)] text-[var(--destructive)] text-xs flex items-center gap-2 w-full">
            <AlertCircle size={15} />
            <span>Backend server unreachable at http://localhost:8000. Ensure Uvicorn server is running.</span>
          </div>
        )}

        {health && (
          <div className="space-y-6 animate-fade-in w-full">

            {/* Overall System Health Status Banner */}
            <div className={`p-4.5 rounded-[var(--radius-xl)] border flex items-center justify-between shadow-2xs w-full ${
              health.status === 'healthy'
                ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-900 dark:text-emerald-100'
                : 'bg-rose-500/10 border-rose-500/30 text-rose-900 dark:text-rose-100'
            }`}>
              <div className="flex items-center gap-3">
                <div className={`w-9 h-9 rounded-lg flex items-center justify-center flex-shrink-0 ${
                  health.status === 'healthy' ? 'bg-emerald-500/20 text-emerald-500' : 'bg-rose-500/20 text-rose-500'
                }`}>
                  <Activity size={18} />
                </div>
                <div>
                  <p className="text-xs font-semibold">
                    {health.status === 'healthy' ? 'All Core Pipeline Services Operational' : 'Service Degradation Detected'}
                  </p>
                  <p className="text-[11px] font-mono opacity-80 tabular-nums">
                    Process Uptime: {formatUptime(health.uptime_seconds)} · Auto-polling every 10s
                  </p>
                </div>
              </div>
              <div className="text-right font-mono hidden sm:block">
                <span className={`text-xs font-semibold px-3 py-1 rounded-full ${
                  health.status === 'healthy'
                    ? 'text-emerald-600 dark:text-emerald-400 bg-emerald-500/10 border border-emerald-500/20'
                    : 'text-amber-700 dark:text-amber-400 bg-amber-500/10 border border-amber-500/20'
                }`}>
                  {health.status === 'healthy' ? 'Healthy' : 'Degraded'}
                </span>
              </div>
            </div>

            {/* Service Cards Grid */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 w-full">
              <ServiceCard
                label="Qdrant Vector Database"
                sublabel="Dense vector store & payload search"
                status={health.qdrant}
                ok={health.qdrant.startsWith('ok')}
                icon={<Database size={15} />}
              />
              <ServiceCard
                label="Ollama LLM Host"
                sublabel="Local Ollama HTTP daemon"
                status={health.ollama}
                ok={health.ollama === 'ok'}
                icon={<Cpu size={15} />}
              />
              <ServiceCard
                label="Google Gemini"
                sublabel="Cloud generator & embeddings"
                status={health.gemini || 'not_configured'}
                ok={health.gemini === 'configured'}
                icon={<Server size={15} />}
              />
            </div>

            {/* Metrics Breakdown Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 font-mono w-full">
              <div className="p-4.5 rounded-[var(--radius-xl)] glass-card space-y-1.5 shadow-2xs w-full">
                <p className="text-[10px] uppercase font-semibold text-[var(--muted-foreground)]">BM25 Sparse Index Capacity</p>
                <p className="text-2xl font-bold text-[var(--foreground)] tabular-nums">{health.bm25_chunks.toLocaleString()} Chunks</p>
                <p className="text-[11px] text-[var(--muted-foreground)]">Tokenized Okapi index loaded from disk</p>
              </div>

              <div className="p-4.5 rounded-[var(--radius-xl)] glass-card space-y-1.5 shadow-2xs w-full">
                <p className="text-[10px] uppercase font-semibold text-[var(--muted-foreground)]">Embedding Cache Hits</p>
                <p className="text-2xl font-bold text-[var(--foreground)] tabular-nums">{health.embedding_cache_size.toLocaleString()} Vectors</p>
                <p className="text-[11px] text-[var(--muted-foreground)]">Cached provider|model|sha256 keys</p>
              </div>
            </div>

            {/* Active Pipeline Registry Configuration (Base Surface) */}
            {health.pipeline && (
              <div className="p-4.5 rounded-[var(--radius-xl)] bg-[var(--card)] border border-[var(--border)] space-y-3.5 shadow-2xs w-full">
                <div className="flex items-center gap-2 border-b border-[var(--border)] pb-2.5">
                  <Layers size={15} className="text-[var(--foreground)]" />
                  <h2 className="text-xs font-semibold text-[var(--foreground)] uppercase tracking-wider">
                    Active Pipeline Component Registry
                  </h2>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs font-mono w-full">
                  {Object.entries(health.pipeline).map(([stage, info]: [string, unknown]) => {
                    const stageInfo = info as { selected?: string; available?: string[] }
                    return (
                      <div key={stage} className="flex items-center justify-between p-3 rounded-[var(--radius-md)] bg-[var(--muted)]/50 border border-[var(--border)]">
                        <span className="text-[var(--muted-foreground)] capitalize">{stage}</span>
                        <span className="font-semibold text-[var(--foreground)]">{stageInfo?.selected || '-'}</span>
                      </div>
                    )
                  })}
                </div>
              </div>
            )}

            {/* Operations Audit Trail */}
            <div className="p-4.5 rounded-[var(--radius-xl)] bg-[var(--card)] border border-[var(--border)] space-y-3.5 shadow-2xs w-full">
              <div className="flex items-center gap-2 border-b border-[var(--border)] pb-2.5">
                <Clock size={15} className="text-[var(--foreground)]" />
                <h2 className="text-xs font-semibold text-[var(--foreground)] uppercase tracking-wider">
                  Recent Operations Audit Trail
                </h2>
              </div>
              <div className="space-y-2 text-xs font-mono text-[var(--muted-foreground)] w-full">
                <div className="flex items-center justify-between py-1.5 border-b border-[var(--border)]/60">
                  <span className="text-[var(--foreground)]">FastAPI Uvicorn application lifecycle started</span>
                  <span className="text-[10px]">System startup</span>
                </div>
                <div className="flex items-center justify-between py-1.5 border-b border-[var(--border)]/60">
                  <span className="text-[var(--foreground)]">Manager Registry active selections initialized</span>
                  <span className="text-[10px]">Config loaded</span>
                </div>
                <div className="flex items-center justify-between py-1.5">
                  <span className="text-[var(--foreground)]">Embedding SQLite cache connection established</span>
                  <span className="text-[10px]">Cache ready</span>
                </div>
              </div>
            </div>

          </div>
        )}

      </div>
    </div>
  )
}

export default SystemHealthView
