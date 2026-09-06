import React, { useState } from 'react'
import { Play, TrendingUp, AlertCircle, CheckCircle2, XCircle, BarChart3, Filter } from 'lucide-react'
import { evaluationApi } from '../api'
import type { EvalSummary } from '../api'
import { useQuery, useMutation } from '@tanstack/react-query'

const MetricCard: React.FC<{ label: string; value: number; target?: number; suffix?: string }> = ({
  label, value, target, suffix = ''
}) => {
  const pct = Math.round(value * 100)
  const isOk = target ? value >= target : true
  return (
    <div className="p-4 rounded-[var(--radius-xl)] glass-card space-y-1 shadow-2xs w-full">
      <p className="text-[11px] font-medium text-[var(--muted-foreground)] uppercase tracking-wider">{label}</p>
      <div className="flex items-baseline justify-between">
        <span className={`text-2xl font-mono font-bold tracking-tight tabular-nums ${
          isOk ? 'text-[var(--foreground)]' : 'text-[var(--destructive)]'
        }`}>
          {suffix === '%' ? `${pct}%` : value.toFixed(3)}
        </span>
        {target !== undefined && (
          <span className="text-[10px] font-mono text-[var(--muted-foreground)] tabular-nums">Target ≥ {target.toFixed(2)}</span>
        )}
      </div>
    </div>
  )
}

const EvaluationView: React.FC = () => {
  const [datasetPath, setDatasetPath] = useState('data/eval_set/qa.json')
  const [selectedCategory, setSelectedCategory] = useState<string>('all')

  const { data: latestEval, isLoading: latestLoading, refetch } =
    useQuery<EvalSummary>({
      queryKey: ['eval-latest'],
      queryFn: evaluationApi.latest,
      retry: false,
    })

  const runMut = useMutation({
    mutationFn: () => evaluationApi.run(datasetPath),
    onSuccess: () => refetch(),
  })

  const data = runMut.data || latestEval

  const categories = data?.cases ? Array.from(new Set(data.cases.map(c => String(c.category || 'general')))) : []

  const filteredCases = data?.cases ? data.cases.filter(c => {
    return selectedCategory === 'all' || String(c.category || 'general') === selectedCategory
  }) : []

  return (
    <div className="h-full overflow-y-auto p-4 sm:p-8 bg-[var(--background)] w-full">
      <div className="max-w-6xl w-full mx-auto space-y-6 animate-fade-in">

        {/* Page Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4.5 rounded-[var(--radius-xl)] glass-card shadow-2xs w-full">
          <div>
            <h1 className="text-sm sm:text-base font-semibold text-[var(--foreground)] tracking-tight">
              RAG Quality Evaluation Dashboard
            </h1>
            <p className="text-xs text-[var(--muted-foreground)] mt-0.5 font-mono">
              Heuristic & Groundedness evaluation on test dataset ({datasetPath})
            </p>
          </div>
          <div className="flex items-center gap-2">
            <input
              value={datasetPath}
              onChange={e => setDatasetPath(e.target.value)}
              className="text-xs font-mono bg-[var(--muted)] border border-[var(--border)] rounded-[var(--radius-md)] px-3 py-1.5 text-[var(--foreground)] outline-none w-52 focus:border-[var(--ring)] transition-colors"
              placeholder="Dataset path"
            />
            <button
              onClick={() => runMut.mutate()}
              disabled={runMut.isPending}
              className="flex items-center gap-1.5 px-3.5 py-1.5 bg-[var(--primary)] text-[var(--primary-foreground)] text-xs font-semibold rounded-[var(--radius-md)] hover:opacity-90 disabled:opacity-50 transition-opacity cursor-pointer flex-shrink-0"
            >
              <Play size={13} className={runMut.isPending ? 'animate-pulse' : ''} />
              <span>{runMut.isPending ? 'Evaluating…' : 'Run Evaluation'}</span>
            </button>
          </div>
        </div>

        {runMut.isError && (
          <div className="text-xs text-[var(--destructive)] bg-[var(--card)] border border-[var(--destructive)] rounded-xl p-3.5 flex items-center gap-2 w-full">
            <AlertCircle size={14} />
            <span>{String((runMut.error as Error)?.message)}</span>
          </div>
        )}

        {data ? (
          <div className="space-y-6 animate-fade-in w-full">

            {/* Solid High-Contrast Overall Pass Banner */}
            <div className={`p-4.5 rounded-[var(--radius-xl)] border flex items-center justify-between shadow-2xs w-full ${
              data.overall_pass
                ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-900 dark:text-emerald-100'
                : 'bg-rose-500/10 border-rose-500/30 text-rose-900 dark:text-rose-100'
            }`}>
              <div className="flex items-center gap-3">
                <div className={`w-9 h-9 rounded-lg flex items-center justify-center flex-shrink-0 ${
                  data.overall_pass ? 'bg-emerald-500/20 text-emerald-500' : 'bg-rose-500/20 text-rose-500'
                }`}>
                  {data.overall_pass ? <CheckCircle2 size={20} /> : <XCircle size={20} />}
                </div>
                <div>
                  <p className="text-xs font-semibold">
                    {data.overall_pass ? 'Overall System Status: Pass' : 'Overall System Status: Attention Required'}
                  </p>
                  <p className="text-[11px] font-mono opacity-80">
                    Completed {data.completed} of {data.total_cases} benchmark evaluation test cases
                  </p>
                </div>
              </div>
              <div className="text-right font-mono hidden sm:block">
                <p className="text-xl font-bold tabular-nums">{Math.round(data.pass_rate * 100)}%</p>
                <p className="text-[10px] uppercase opacity-70">Pass Rate</p>
              </div>
            </div>

            {/* Quality Metric Summary Cards */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 w-full">
              <MetricCard label="Faithfulness" value={data.avg_faithfulness} target={0.75} />
              <MetricCard label="Answer Relevancy" value={data.avg_answer_relevancy} target={0.65} />
              <MetricCard label="Citation Accuracy" value={data.avg_citation_accuracy} target={0.65} />
              <MetricCard label="Avg Latency" value={data.avg_latency_seconds} suffix="s" />
            </div>

            {/* Case Results Table (Base Surface) */}
            {data.cases.length > 0 && (
              <div className="p-4.5 rounded-[var(--radius-xl)] bg-[var(--card)] border border-[var(--border)] space-y-3.5 shadow-2xs w-full">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-[var(--border)] pb-3">
                  <div className="flex items-center gap-2">
                    <TrendingUp size={15} className="text-[var(--foreground)]" />
                    <h2 className="text-xs font-semibold text-[var(--foreground)] uppercase tracking-wider">
                      Test Case Breakdown ({filteredCases.length})
                    </h2>
                  </div>

                  {/* Category Filter */}
                  {categories.length > 0 && (
                    <div className="flex items-center gap-1.5 text-xs">
                      <Filter size={12} className="text-[var(--muted-foreground)]" />
                      <button
                        onClick={() => setSelectedCategory('all')}
                        className={`px-2.5 py-1 rounded text-[10px] font-mono cursor-pointer ${
                          selectedCategory === 'all'
                            ? 'bg-[var(--primary)] text-[var(--primary-foreground)] font-semibold'
                            : 'bg-[var(--muted)] text-[var(--muted-foreground)] border border-[var(--border)]'
                        }`}
                      >
                        All ({data.cases.length})
                      </button>
                      {categories.map(cat => (
                        <button
                          key={cat}
                          onClick={() => setSelectedCategory(cat)}
                          className={`px-2.5 py-1 rounded text-[10px] font-mono cursor-pointer ${
                            selectedCategory === cat
                              ? 'bg-[var(--primary)] text-[var(--primary-foreground)] font-semibold'
                              : 'bg-[var(--muted)] text-[var(--muted-foreground)] border border-[var(--border)]'
                          }`}
                        >
                          {cat}
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                <div className="overflow-x-auto w-full">
                  <table className="w-full text-xs text-left">
                    <thead>
                      <tr className="border-b border-[var(--border)] text-[var(--muted-foreground)] font-mono text-[11px]">
                        <th className="py-2.5 px-3">#</th>
                        <th className="py-2.5 px-3">Category</th>
                        <th className="py-2.5 px-3">Question</th>
                        <th className="py-2.5 px-3 text-right">Faithfulness</th>
                        <th className="py-2.5 px-3 text-right">Relevancy</th>
                        <th className="py-2.5 px-3 text-right">Citation Acc</th>
                        <th className="py-2.5 px-3 text-right">Latency</th>
                        <th className="py-2.5 px-3 text-center">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[var(--border)]">
                      {filteredCases.map((c: Record<string, unknown>, i: number) => (
                        <tr key={i} className="hover:bg-[var(--muted)]/40 transition-colors">
                          <td className="py-2.5 px-3 font-mono text-[var(--muted-foreground)] tabular-nums">{String(c.case_id)}</td>
                          <td className="py-2.5 px-3 font-mono">
                            <span className="px-2 py-0.5 bg-[var(--muted)] border border-[var(--border)] rounded text-[10px] text-[var(--foreground)] font-semibold">
                              {String(c.category || 'general')}
                            </span>
                          </td>
                          <td className="py-2.5 px-3 text-[var(--foreground)] font-sans">
                            {String(c.question || '')}
                          </td>
                          <td className="py-2.5 px-3 text-right font-mono text-[var(--foreground)] font-medium tabular-nums">
                            {Number(c.faithfulness).toFixed(2)}
                          </td>
                          <td className="py-2.5 px-3 text-right font-mono text-[var(--foreground)] font-medium tabular-nums">
                            {Number(c.answer_relevancy).toFixed(2)}
                          </td>
                          <td className="py-2.5 px-3 text-right font-mono text-[var(--foreground)] font-medium tabular-nums">
                            {Number(c.citation_accuracy).toFixed(2)}
                          </td>
                          <td className="py-2.5 px-3 text-right font-mono text-[var(--muted-foreground)] tabular-nums">
                            {Number(c.latency_seconds).toFixed(1)}s
                          </td>
                          <td className="py-2.5 px-3 text-center">
                            {c.passed ? (
                              <span className="inline-flex items-center gap-1 text-[10px] font-mono text-emerald-600 dark:text-emerald-400 font-semibold">
                                <CheckCircle2 size={13} /> Pass
                              </span>
                            ) : (
                              <span className="inline-flex items-center gap-1 text-[10px] font-mono text-rose-600 dark:text-rose-400 font-semibold">
                                <XCircle size={13} /> Fail
                              </span>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

          </div>
        ) : latestLoading ? (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 w-full">
            {[1, 2, 3, 4].map(i => <div key={i} className="h-28 shimmer rounded-xl" />)}
          </div>
        ) : (
          <div className="text-center py-16 bg-[var(--card)] border border-[var(--border)] rounded-xl text-[var(--muted-foreground)] w-full">
            <BarChart3 size={32} className="mx-auto mb-2 opacity-30" />
            <p className="text-xs font-medium">No evaluation reports generated yet.</p>
            <p className="text-[11px] text-[var(--muted-foreground)] mt-1">Click "Run Evaluation" above to evaluate test cases.</p>
          </div>
        )}

      </div>
    </div>
  )
}

export default EvaluationView
