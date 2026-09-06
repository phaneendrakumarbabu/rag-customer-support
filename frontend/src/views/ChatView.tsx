import React, { useState, useRef, useEffect } from 'react'
import {
  Send, RotateCcw, Copy, BookOpen, X, ChevronDown, Plus, MoreHorizontal,
  ThumbsUp, ThumbsDown, RefreshCw, CreditCard, Shield, Code, Layers, DollarSign,
  FileCheck, Sparkles, Check, Users, Mic, MicOff, Download, Activity,
  CornerDownRight
} from 'lucide-react'

import { chatApi } from '../api'
import type { ChatResponse, Citation, PipelineTrace } from '../api'
import type { View } from '../App'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  citations?: Citation[]
  groundedness?: ChatResponse['groundedness']
  timings?: Record<string, number>
  provider?: string
  retry_count?: number
  error?: string
  feedback?: 'like' | 'dislike' | null
  search_mode?: string
  cached?: boolean
  pipeline_trace?: PipelineTrace
}

interface Suggestion {
  category: string
  icon: React.ReactNode
  prompt: string
}

const SUGGESTIONS: Suggestion[] = [
  {
    category: 'Billing',
    icon: <CreditCard size={14} />,
    prompt: 'What is the refund policy for new subscriptions?',
  },
  {
    category: 'Security',
    icon: <Shield size={14} />,
    prompt: 'How do I reset 2FA if I lost my phone?',
  },
  {
    category: 'API Usage',
    icon: <Code size={14} />,
    prompt: 'What causes HTTP 401 errors?',
  },
  {
    category: 'Integrations',
    icon: <Layers size={14} />,
    prompt: 'How do I connect GitHub to CloudScale?',
  },
  {
    category: 'Pricing',
    icon: <DollarSign size={14} />,
    prompt: 'What is the Pro Plan price?',
  },
  {
    category: 'Team Management',
    icon: <Users size={14} />,
    prompt: 'How do I invite team members and manage access roles?',
  },
]

interface CitationChipProps {
  num: number
  onClick: () => void
}

const CitationChip: React.FC<CitationChipProps> = ({ num, onClick }) => (
  <button
    onClick={onClick}
    aria-label={`View citation ${num}`}
    className="inline-flex items-center justify-center px-1.5 py-0.2 text-[11px] font-mono font-medium rounded bg-[var(--muted)] text-[var(--foreground)] border border-[var(--border)] hover:border-[var(--ring)] transition-colors cursor-pointer mx-0.5 align-baseline tabular-nums"
  >
    [{num}]
  </button>
)

function renderCitationsOnly(text: string, onCite: (n: number) => void) {
  const parts = text.split(/(\[\d+\])/g)
  return parts.map((part, i) => {
    const match = part.match(/^\[(\d+)\]$/)
    if (match) {
      return <CitationChip key={i} num={parseInt(match[1])} onClick={() => onCite(parseInt(match[1]))} />
    }
    return <span key={i}>{part}</span>
  })
}

function renderFormattedInlineText(text: string, onCite: (n: number) => void) {
  const boldParts = text.split(/(\*\*[^*]+\*\*)/g)
  return boldParts.map((bPart, bIdx) => {
    if (bPart.startsWith('**') && bPart.endsWith('**')) {
      const inner = bPart.slice(2, -2)
      return <strong key={bIdx} className="font-semibold text-[var(--foreground)]">{renderCitationsOnly(inner, onCite)}</strong>
    }
    return <React.Fragment key={bIdx}>{renderCitationsOnly(bPart, onCite)}</React.Fragment>
  })
}

function renderAnswerWithCitations(text: string, onCite: (n: number) => void) {
  if (!text) return null

  const lines = text.split('\n')
  const elements: React.ReactNode[] = []
  let currentList: { type: 'ul' | 'ol'; items: React.ReactNode[] } | null = null

  const flushList = (key: string) => {
    if (currentList) {
      if (currentList.type === 'ul') {
        elements.push(
          <ul key={key} className="my-2 space-y-1.5 list-disc list-inside text-xs sm:text-sm pl-1">
            {currentList.items.map((item, idx) => (
              <li key={idx} className="leading-relaxed text-[var(--foreground)]">{item}</li>
            ))}
          </ul>
        )
      } else {
        elements.push(
          <ol key={key} className="my-2 space-y-1.5 list-decimal list-inside text-xs sm:text-sm pl-1">
            {currentList.items.map((item, idx) => (
              <li key={idx} className="leading-relaxed text-[var(--foreground)]">{item}</li>
            ))}
          </ol>
        )
      }
      currentList = null
    }
  }

  lines.forEach((rawLine, idx) => {
    const line = rawLine.trim()

    if (line.startsWith('#')) {
      flushList(`flush-h-${idx}`)
      const headingText = line.replace(/^#+\s*/, '')
      elements.push(
        <h4 key={`h-${idx}`} className="font-bold text-xs sm:text-sm text-[var(--foreground)] mt-3 mb-1.5 tracking-tight flex items-center gap-1.5 border-b border-[var(--border)]/40 pb-1">
          {renderFormattedInlineText(headingText, onCite)}
        </h4>
      )
      return
    }

    const ulMatch = line.match(/^[-*]\s+(.*)/)
    if (ulMatch) {
      if (!currentList || currentList.type !== 'ul') {
        flushList(`flush-ul-${idx}`)
        currentList = { type: 'ul', items: [] }
      }
      currentList.items.push(renderFormattedInlineText(ulMatch[1], onCite))
      return
    }

    const olMatch = line.match(/^(\d+)\.\s+(.*)/)
    if (olMatch) {
      if (!currentList || currentList.type !== 'ol') {
        flushList(`flush-ol-${idx}`)
        currentList = { type: 'ol', items: [] }
      }
      currentList.items.push(renderFormattedInlineText(olMatch[2], onCite))
      return
    }

    if (!line) {
      flushList(`flush-empty-${idx}`)
      return
    }

    flushList(`flush-p-${idx}`)
    elements.push(
      <p key={`p-${idx}`} className="my-1.5 leading-relaxed text-[var(--foreground)]">
        {renderFormattedInlineText(line, onCite)}
      </p>
    )
  })

  flushList('flush-final')
  return <div className="space-y-1">{elements}</div>
}

interface SourceDrawerProps {
  citation: Citation
  onClose: () => void
}

const SourceDrawer: React.FC<SourceDrawerProps> = ({ citation, onClose }) => (
  <div className="fixed inset-y-0 right-0 w-80 sm:w-96 glass-panel z-50 flex flex-col animate-fade-in shadow-2xl border-l border-[var(--border)]">
    <div className="flex items-center justify-between p-4 border-b border-[var(--border)]">
      <div className="flex items-center gap-2">
        <BookOpen size={15} className="text-[var(--foreground)]" />
        <span className="font-semibold text-xs text-[var(--foreground)] font-mono">
          Citation [{citation.citation_number}]
        </span>
      </div>
      <button
        onClick={onClose}
        aria-label="Close drawer"
        className="p-1 text-[var(--muted-foreground)] hover:text-[var(--foreground)] rounded cursor-pointer"
      >
        <X size={16} />
      </button>
    </div>
    <div className="p-4 space-y-4 overflow-y-auto flex-1 text-xs">
      <div>
        <p className="text-[10px] uppercase font-semibold text-[var(--muted-foreground)] mb-1">Document Title</p>
        <p className="font-medium text-[var(--foreground)]">{citation.doc_title}</p>
      </div>
      <div>
        <p className="text-[10px] uppercase font-semibold text-[var(--muted-foreground)] mb-1">Source File</p>
        <p className="font-mono text-[var(--foreground)] bg-[var(--muted)] px-2 py-1 rounded border border-[var(--border)] truncate">
          {citation.file_name || citation.source_file}
        </p>
      </div>
      <div>
        <p className="text-[10px] uppercase font-semibold text-[var(--muted-foreground)] mb-1">Section</p>
        <p className="text-[var(--foreground)]">{citation.section_heading}</p>
      </div>
      {citation.page > 0 && (
        <div>
          <p className="text-[10px] uppercase font-semibold text-[var(--muted-foreground)] mb-1">Page</p>
          <p className="font-mono text-[var(--foreground)] tabular-nums">{citation.page}</p>
        </div>
      )}
      <div>
        <p className="text-[10px] uppercase font-semibold text-[var(--muted-foreground)] mb-1">Relevance Score</p>
        <div className="flex items-center gap-2">
          <div className="flex-1 h-1.5 bg-[var(--muted)] rounded-full overflow-hidden border border-[var(--border)]">
            <div
              className="h-full bg-[var(--primary)] rounded-full"
              style={{ width: `${Math.min(100, (citation.retrieval_score || 0.8) * 100)}%` }}
            />
          </div>
          <span className="font-mono text-[11px] text-[var(--muted-foreground)] tabular-nums">
            {(citation.retrieval_score || 0.8).toFixed(4)}
          </span>
        </div>
      </div>
      <div>
        <p className="text-[10px] uppercase font-semibold text-[var(--muted-foreground)] mb-1">Matched Excerpt</p>
        <blockquote className="text-[var(--foreground)] bg-[var(--muted)]/40 border-l-2 border-[var(--primary)] p-2.5 rounded-r italic leading-relaxed">
          {citation.excerpt}
        </blockquote>
      </div>
    </div>
  </div>
)

interface PipelineTraceVisualizerProps {
  trace?: PipelineTrace
  searchMode?: string
  cached?: boolean
  timings?: Record<string, number>
}

const PipelineTraceVisualizer: React.FC<PipelineTraceVisualizerProps> = ({
  trace,
  searchMode = 'hybrid',
  cached = false,
  timings = {},
}) => {
  if (!trace) return null

  const qa = trace.query_analysis
  const ret = trace.retrieval
  const gr = trace.groundedness
  const time = trace.timings || timings
  const totalMs = Object.values(time).reduce((acc, v) => acc + (typeof v === 'number' ? v : 0), 0)

  return (
    <div className="mt-3 p-3.5 rounded-xl bg-[var(--card)]/90 border border-[var(--border)] text-xs space-y-3.5 shadow-sm animate-fade-in font-sans">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-[var(--border)] pb-2">
        <div className="flex items-center gap-1.5 font-semibold text-[var(--foreground)]">
          <Activity size={14} className="text-indigo-500" />
          <span>Academic RAG Pipeline Trace</span>
        </div>
        <div className="flex items-center gap-2">
          {cached && (
            <span className="px-2 py-0.5 rounded-full text-[10px] font-mono font-medium bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/20">
              ⚡ Semantic Cache HIT
            </span>
          )}
          <span className="px-2 py-0.5 rounded-full text-[10px] font-mono font-medium bg-[var(--muted)] text-[var(--muted-foreground)] border border-[var(--border)] uppercase">
            Mode: {ret?.mode || searchMode}
          </span>
        </div>
      </div>

      {/* Step 1: Query Analysis */}
      {qa && (
        <div className="space-y-1.5">
          <div className="flex items-center gap-1.5 text-[11px] font-semibold text-[var(--foreground)]">
            <span className="w-4 h-4 rounded-full bg-indigo-500/20 text-indigo-500 flex items-center justify-center text-[10px] font-mono">1</span>
            <span>Query Analysis & Memory Rewrite</span>
          </div>
          <div className="pl-5 space-y-1 text-[11px] text-[var(--muted-foreground)] font-mono">
            <div>
              <span className="text-[var(--foreground)] font-medium">Original:</span> "{qa.original_query}"
            </div>
            {qa.rewritten_query && qa.rewritten_query !== qa.original_query && (
              <div className="flex items-start gap-1 text-emerald-600 dark:text-emerald-400">
                <CornerDownRight size={12} className="mt-0.5 flex-shrink-0" />
                <span><strong className="font-semibold">Contextual Rewrite:</strong> "{qa.rewritten_query}"</span>
              </div>
            )}
            <div className="flex flex-wrap items-center gap-2 pt-0.5">
              <span>Intent: <strong className="text-[var(--foreground)]">{qa.intent}</strong></span>
              {qa.keywords && qa.keywords.length > 0 && (
                <span>Keywords: <strong className="text-[var(--foreground)]">{qa.keywords.slice(0, 4).join(', ')}</strong></span>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Step 2: Retrieval Engine */}
      {ret && (
        <div className="space-y-1.5">
          <div className="flex items-center gap-1.5 text-[11px] font-semibold text-[var(--foreground)]">
            <span className="w-4 h-4 rounded-full bg-indigo-500/20 text-indigo-500 flex items-center justify-center text-[10px] font-mono">2</span>
            <span>Retrieval Breakdown & Reciprocal Rank Fusion</span>
          </div>
          <div className="pl-5 grid grid-cols-2 sm:grid-cols-4 gap-2 text-[11px]">
            <div className="p-2 rounded-lg bg-[var(--muted)]/60 border border-[var(--border)]">
              <p className="text-[10px] text-[var(--muted-foreground)]">Dense (Qdrant)</p>
              <p className="font-mono font-semibold text-[var(--foreground)]">{ret.dense_count} items</p>
              <p className="text-[10px] font-mono text-[var(--muted-foreground)]">Top: {ret.dense_top_score || '0.00'}</p>
            </div>
            <div className="p-2 rounded-lg bg-[var(--muted)]/60 border border-[var(--border)]">
              <p className="text-[10px] text-[var(--muted-foreground)]">Sparse (BM25)</p>
              <p className="font-mono font-semibold text-[var(--foreground)]">{ret.sparse_count} items</p>
              <p className="text-[10px] font-mono text-[var(--muted-foreground)]">Top: {ret.sparse_top_score || '0.00'}</p>
            </div>
            <div className="p-2 rounded-lg bg-[var(--muted)]/60 border border-[var(--border)]">
              <p className="text-[10px] text-[var(--muted-foreground)]">RRF Fusion</p>
              <p className="font-mono font-semibold text-[var(--foreground)]">{ret.fused_count} candidates</p>
              <p className="text-[10px] font-mono text-[var(--muted-foreground)]">k=60</p>
            </div>
            <div className="p-2 rounded-lg bg-[var(--muted)]/60 border border-[var(--border)]">
              <p className="text-[10px] text-[var(--muted-foreground)]">Selected Context</p>
              <p className="font-mono font-semibold text-emerald-500">{ret.selected_count} chunks</p>
              <p className="text-[10px] font-mono text-[var(--muted-foreground)]">Re-ranked</p>
            </div>
          </div>

          {/* Top Chunks Preview */}
          {ret.top_chunks && ret.top_chunks.length > 0 && (
            <div className="pl-5 space-y-1.5 pt-1">
              <p className="text-[10px] font-medium text-[var(--muted-foreground)] uppercase">Top Retrieved Context Excerpts:</p>
              {ret.top_chunks.slice(0, 3).map((chunk, i) => (
                <div key={i} className="p-2 rounded-md bg-[var(--muted)]/40 border border-[var(--border)] text-[11px] space-y-0.5">
                  <div className="flex items-center justify-between text-[10px]">
                    <span className="font-semibold text-[var(--foreground)] truncate max-w-[200px]">{chunk.doc_title} · {chunk.section}</span>
                    <span className="font-mono text-indigo-500 font-semibold">{chunk.score.toFixed(4)}</span>
                  </div>
                  <p className="text-[var(--muted-foreground)] line-clamp-1 italic">{chunk.preview}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Step 3: Groundedness & Verification */}
      {gr && (
        <div className="space-y-1.5">
          <div className="flex items-center gap-1.5 text-[11px] font-semibold text-[var(--foreground)]">
            <span className="w-4 h-4 rounded-full bg-indigo-500/20 text-indigo-500 flex items-center justify-center text-[10px] font-mono">3</span>
            <span>Groundedness Verification</span>
          </div>
          <div className="pl-5 flex items-center gap-3 text-[11px]">
            <span className={`px-2 py-0.5 rounded-md font-mono font-semibold text-[10px] border ${
              gr.passed
                ? 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/20'
                : 'bg-rose-500/10 text-rose-600 dark:text-rose-400 border-rose-500/20'
            }`}>
              {gr.passed ? '✓ PASSED' : '✗ FLAGGED'} ({(gr.score * 100).toFixed(0)}%)
            </span>
            {gr.reason && (
              <span className="text-[var(--muted-foreground)] text-[10px] truncate max-w-sm">{gr.reason}</span>
            )}
          </div>
        </div>
      )}

      {/* Step 4: Timings */}
      {time && Object.keys(time).length > 0 && (
        <div className="pt-1 border-t border-[var(--border)] flex flex-wrap items-center gap-3 text-[10px] font-mono text-[var(--muted-foreground)]">
          <span>Latency: <strong className="text-[var(--foreground)]">{totalMs > 0 ? `${totalMs.toFixed(0)}ms` : '<50ms'}</strong></span>
          {time.analyze_query_ms && <span>Analyze: {time.analyze_query_ms}ms</span>}
          {time.retrieval_ms && <span>Retrieval: {time.retrieval_ms}ms</span>}
          {time.generation_ms && <span>Gen: {time.generation_ms}ms</span>}
          {time.groundedness_ms && <span>Groundedness: {time.groundedness_ms}ms</span>}
        </div>
      )}
    </div>
  )
}

interface MessageBubbleProps {
  msg: Message
  onRetry?: () => void
}

const MessageBubble: React.FC<MessageBubbleProps> = ({ msg, onRetry }) => {
  const [selectedCitation, setSelectedCitation] = useState<Citation | null>(null)
  const [copied, setCopied] = useState(false)
  const [showMeta, setShowMeta] = useState(false)
  const [showTrace, setShowTrace] = useState(false)
  const [feedback, setFeedback] = useState<'like' | 'dislike' | null>(msg.feedback || null)

  const handleCite = (n: number) => {
    const c = msg.citations?.find(c => c.citation_number === n)
    if (c) setSelectedCitation(c)
  }

  const copy = async () => {
    await navigator.clipboard.writeText(msg.content)
    setCopied(true)
    setTimeout(() => setCopied(false), 1500)
  }

  if (msg.role === 'user') {
    return (
      <div className="flex justify-end mb-4 animate-fade-in">
        <div className="max-w-2xl bg-[var(--primary)] text-[var(--primary-foreground)] px-4 py-2.5 rounded-2xl rounded-tr-xs text-xs sm:text-sm leading-relaxed shadow-2xs font-sans">
          {msg.content}
        </div>
      </div>
    )
  }

  return (
    <div className="mb-6 animate-fade-in">
      <div className="flex items-start gap-3">
        {/* Assistant Avatar */}
        <div className="w-6 h-6 rounded-md bg-[var(--muted)] border border-[var(--border)] text-[var(--foreground)] flex items-center justify-center text-[10px] font-bold flex-shrink-0 mt-0.5 shadow-2xs font-mono">
          AI
        </div>

        <div className="flex-1 min-w-0">
          {msg.error ? (
            <div className="glass-card border-[var(--destructive)] text-[var(--destructive)] rounded-xl p-3.5 text-xs">
              <p className="font-semibold mb-1">Execution Error</p>
              <p>{msg.error}</p>
            </div>
          ) : (
            <div className="glass-card rounded-2xl rounded-tl-xs px-4 py-3 shadow-2xs">
              <div className="prose max-w-none text-xs sm:text-sm leading-relaxed">
                {renderAnswerWithCitations(msg.content, handleCite)}
              </div>
            </div>
          )}

          {/* Citations Chips Row */}
          {msg.citations && msg.citations.length > 0 && (
            <div className="flex flex-wrap items-center gap-1.5 mt-2 px-1">
              <span className="text-[10px] font-mono text-[var(--muted-foreground)] mr-1">Sources:</span>
              {msg.citations.map(c => (
                <button
                  key={c.citation_number}
                  onClick={() => setSelectedCitation(c)}
                  className="flex items-center gap-1 text-[11px] px-2 py-0.5 bg-[var(--muted)] border border-[var(--border)] hover:border-[var(--ring)] rounded-md text-[var(--foreground)] transition-colors cursor-pointer"
                >
                  <span className="font-mono font-semibold text-[10px] tabular-nums">[{c.citation_number}]</span>
                  <span className="truncate max-w-[120px] font-mono">{c.source_file}</span>
                </button>
              ))}
            </div>
          )}

          {/* Action Row */}
          <div className="flex flex-wrap items-center gap-2 mt-2 px-1 text-xs">
            <button
              onClick={copy}
              aria-label="Copy answer"
              className="flex items-center gap-1 text-[11px] text-[var(--muted-foreground)] hover:text-[var(--foreground)] px-2 py-1 rounded hover:bg-[var(--muted)] transition-colors cursor-pointer"
            >
              {copied ? <Check size={12} className="text-emerald-500" /> : <Copy size={12} />}
              <span>{copied ? 'Copied' : 'Copy'}</span>
            </button>

            <button
              onClick={() => setFeedback(feedback === 'like' ? null : 'like')}
              aria-label="Helpful"
              className={`p-1 rounded hover:bg-[var(--muted)] transition-colors cursor-pointer ${
                feedback === 'like' ? 'text-emerald-500 font-bold' : 'text-[var(--muted-foreground)] hover:text-[var(--foreground)]'
              }`}
            >
              <ThumbsUp size={12} />
            </button>

            <button
              onClick={() => setFeedback(feedback === 'dislike' ? null : 'dislike')}
              aria-label="Not helpful"
              className={`p-1 rounded hover:bg-[var(--muted)] transition-colors cursor-pointer ${
                feedback === 'dislike' ? 'text-rose-500 font-bold' : 'text-[var(--muted-foreground)] hover:text-[var(--foreground)]'
              }`}
            >
              <ThumbsDown size={12} />
            </button>

            {onRetry && (
              <button
                onClick={() => onRetry()}
                aria-label="Regenerate"
                className="flex items-center gap-1 text-[11px] text-[var(--muted-foreground)] hover:text-[var(--foreground)] px-2 py-1 rounded hover:bg-[var(--muted)] transition-colors cursor-pointer"
              >
                <RefreshCw size={11} />
                <span>Retry</span>
              </button>
            )}

            {/* Groundedness badge */}
            {msg.groundedness && (
              <span className={`text-[10px] font-mono px-2.5 py-0.5 rounded-full border font-medium tabular-nums ${
                msg.groundedness.passed
                  ? 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/20'
                  : 'bg-rose-500/10 text-rose-600 dark:text-rose-400 border-rose-500/20'
              }`}>
                {msg.groundedness.passed ? '✓' : '✗'} {(msg.groundedness.score * 100).toFixed(0)}% grounded
              </span>
            )}

            {/* Pipeline Trace Toggle */}
            {msg.pipeline_trace && (
              <button
                onClick={() => setShowTrace(!showTrace)}
                className={`flex items-center gap-1 text-[11px] px-2 py-1 rounded transition-colors cursor-pointer border ${
                  showTrace
                    ? 'bg-indigo-500/15 text-indigo-600 dark:text-indigo-400 border-indigo-500/30'
                    : 'text-[var(--muted-foreground)] hover:text-[var(--foreground)] hover:bg-[var(--muted)] border-transparent'
                }`}
              >
                <Activity size={12} />
                <span>Pipeline Trace</span>
                <ChevronDown size={11} className={`transition-transform ${showTrace ? 'rotate-180' : ''}`} />
              </button>
            )}

            {/* Metadata toggle */}
            {(msg.timings || msg.provider) && (
              <button
                onClick={() => setShowMeta(!showMeta)}
                className="flex items-center gap-0.5 text-[11px] text-[var(--muted-foreground)] hover:text-[var(--foreground)] px-2 py-1 rounded hover:bg-[var(--muted)] transition-colors cursor-pointer ml-auto"
              >
                <span>Meta</span>
                <ChevronDown size={12} className={`transition-transform ${showMeta ? 'rotate-180' : ''}`} />
              </button>
            )}
          </div>

          {/* Academic Pipeline Trace Drawer */}
          {showTrace && msg.pipeline_trace && (
            <PipelineTraceVisualizer
              trace={msg.pipeline_trace}
              searchMode={msg.search_mode}
              cached={msg.cached}
              timings={msg.timings}
            />
          )}

          {/* Metadata Collapsible */}
          {showMeta && (msg.timings || msg.provider) && (
            <div className="mt-2 bg-[var(--muted)] border border-[var(--border)] rounded-xl p-3 text-[11px] font-mono space-y-1 animate-fade-in text-[var(--muted-foreground)] tabular-nums">
              {msg.provider && (
                <div>Provider: <span className="text-[var(--foreground)] font-semibold">{msg.provider}</span></div>
              )}
              {msg.timings && Object.entries(msg.timings).map(([k, v]) => (
                <div key={k}>{k}: <span className="text-[var(--foreground)]">{v}ms</span></div>
              ))}
            </div>
          )}
        </div>
      </div>


      {selectedCitation && (
        <SourceDrawer citation={selectedCitation} onClose={() => setSelectedCitation(null)} />
      )}
    </div>
  )
}

interface ChatViewProps {
  onNavigate?: (v: View) => void
}

const ChatView: React.FC<ChatViewProps> = ({ onNavigate }) => {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [showMoreActions, setShowMoreActions] = useState(false)
  const [searchMode, setSearchMode] = useState<'hybrid' | 'dense' | 'sparse'>('hybrid')
  const [isListening, setIsListening] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)
  const recognitionRef = useRef<any>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  // Browser Speech-to-Text (Web Speech API)
  useEffect(() => {
    const SpeechRec = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition
    if (SpeechRec) {
      const recognizer = new SpeechRec()
      recognizer.continuous = false
      recognizer.interimResults = true
      recognizer.lang = 'en-US'

      recognizer.onresult = (event: any) => {
        let transcript = ''
        for (let i = 0; i < event.results.length; i++) {
          transcript += event.results[i][0].transcript
        }
        setInput(prev => (prev ? `${prev.trim()} ${transcript}` : transcript))
      }

      recognizer.onend = () => setIsListening(false)
      recognizer.onerror = () => setIsListening(false)
      recognitionRef.current = recognizer
    }
  }, [])

  const toggleVoice = () => {
    if (!recognitionRef.current) {
      alert('Speech recognition is not supported in this browser (Chrome/Edge recommended).')
      return
    }
    if (isListening) {
      try {
        recognitionRef.current.stop()
      } catch (_) {}
      setIsListening(false)
    } else {
      try {
        recognitionRef.current.start()
        setIsListening(true)
      } catch (err) {
        console.warn('Voice recognition start error:', err)
      }
    }
  }

  // Export conversation as Markdown
  const exportChatAsMarkdown = () => {
    if (messages.length === 0) return
    let md = `# CloudScale RAG Chat Transcript\n*Exported on: ${new Date().toLocaleString()}*\n\n---\n\n`
    messages.forEach((m) => {
      if (m.role === 'user') {
        md += `### 👤 User Query\n> ${m.content}\n\n`
      } else {
        md += `### 🤖 Assistant Answer\n${m.content}\n\n`
        if (m.search_mode) md += `- **Search Mode**: \`${m.search_mode}\`\n`
        if (m.groundedness) {
          md += `- **Groundedness Score**: ${(m.groundedness.score * 100).toFixed(1)}% (${m.groundedness.passed ? 'PASSED' : 'FLAGGED'})\n`
        }
        if (m.citations && m.citations.length > 0) {
          md += `- **Citations**:\n`
          m.citations.forEach(c => {
            md += `  - [${c.citation_number}] *${c.doc_title}* (${c.source_file}) - ${c.section_heading}\n`
          })
        }
        md += `\n---\n\n`
      }
    })
    const blob = new Blob([md], { type: 'text/markdown;charset=utf-8;' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `rag-chat-transcript-${Date.now()}.md`
    link.click()
    URL.revokeObjectURL(url)
  }

  const sendMessage = async (text?: string) => {
    const query = (text || input).trim()
    if (!query || loading) return
    setInput('')
    if (isListening && recognitionRef.current) {
      try { recognitionRef.current.stop() } catch (_) {}
      setIsListening(false)
    }

    const userMsg: Message = { id: Date.now().toString(), role: 'user', content: query }
    const assistantId = (Date.now() + 1).toString()
    const assistantMsg: Message = { id: assistantId, role: 'assistant', content: '' }

    // Multi-turn conversational memory: pass last 6 messages
    const historyPayload = messages
      .filter(m => m.content && !m.error)
      .slice(-6)
      .map(m => ({ role: m.role, content: m.content }))

    setMessages(prev => [...prev, userMsg, assistantMsg])
    setLoading(true)

    await chatApi.streamAsk(
      query,
      (token) => {
        setMessages(prev =>
          prev.map(m => (m.id === assistantId ? { ...m, content: m.content + token } : m))
        )
      },
      (res) => {
        setMessages(prev =>
          prev.map(m =>
            m.id === assistantId
              ? {
                  ...m,
                  content: res.answer || m.content,
                  citations: res.citations,
                  groundedness: res.groundedness,
                  timings: res.timings,
                  provider: res.provider_meta?.provider,
                  retry_count: res.retry_count,
                  search_mode: res.search_mode || searchMode,
                  cached: res.cached,
                  pipeline_trace: res.pipeline_trace,
                }
              : m
          )
        )
        setLoading(false)
        setTimeout(() => inputRef.current?.focus(), 100)
      },
      (err) => {
        setMessages(prev =>
          prev.map(m =>
            m.id === assistantId
              ? { ...m, error: `Streaming error: ${err}` }
              : m
          )
        )
        setLoading(false)
        setTimeout(() => inputRef.current?.focus(), 100)
      },
      historyPayload,
      searchMode,
    )
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const clearChat = () => {
    setMessages([])
    setShowMoreActions(false)
  }

  return (
    <div className="flex flex-col h-full w-full bg-[var(--background)]">

      {/* Header Bar */}
      <div className="flex items-center justify-between px-4 sm:px-8 py-3 border-b border-[var(--border)] bg-[var(--card)]/80 backdrop-blur-md flex-shrink-0 w-full z-10">
        <div className="min-w-0">
          <div className="flex items-center gap-2">
            <h1 className="text-xs sm:text-sm font-semibold text-[var(--foreground)] truncate">
              Customer Support Agent
            </h1>
            <span className="hidden sm:inline-flex items-center gap-1 text-[10px] font-mono px-2 py-0.5 bg-[var(--muted)] text-[var(--muted-foreground)] rounded-full border border-[var(--border)]">
              <Sparkles size={10} className="text-indigo-500" />
              Hybrid RAG
            </span>
          </div>
          <p className="text-[11px] text-[var(--muted-foreground)] truncate hidden sm:block">
            Documentation-grounded answers with traceable sources.
          </p>
        </div>

        {/* Right Header Actions */}
        <div className="flex items-center gap-2 relative">
          <button
            onClick={clearChat}
            aria-label="New Chat"
            className="flex items-center gap-1.5 text-xs px-3 py-1.5 bg-[var(--muted)] border border-[var(--border)] rounded-[var(--radius-sm)] text-[var(--foreground)] hover:bg-[var(--accent)] transition-colors cursor-pointer"
          >
            <Plus size={13} />
            <span className="hidden sm:inline">New Chat</span>
          </button>

          {messages.length > 0 && (
            <>
              <button
                onClick={exportChatAsMarkdown}
                aria-label="Export Chat"
                className="flex items-center gap-1.5 text-xs px-3 py-1.5 bg-[var(--muted)] border border-[var(--border)] rounded-[var(--radius-sm)] text-[var(--foreground)] hover:bg-[var(--accent)] transition-colors cursor-pointer"
              >
                <Download size={12} />
                <span className="hidden sm:inline">Export</span>
              </button>

              <button
                onClick={clearChat}
                aria-label="Clear Chat"
                className="flex items-center gap-1.5 text-xs px-3 py-1.5 bg-[var(--muted)] border border-[var(--border)] rounded-[var(--radius-sm)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] transition-colors cursor-pointer"
              >
                <RotateCcw size={12} />
                <span className="hidden sm:inline">Clear</span>
              </button>
            </>
          )}


          {/* More actions menu */}
          <button
            onClick={() => setShowMoreActions(!showMoreActions)}
            aria-label="More actions"
            className="p-1.5 text-[var(--muted-foreground)] hover:text-[var(--foreground)] rounded-[var(--radius-sm)] border border-[var(--border)] hover:bg-[var(--muted)] transition-colors cursor-pointer"
          >
            <MoreHorizontal size={14} />
          </button>

          {showMoreActions && (
            <div className="absolute right-0 top-10 w-44 glass-panel rounded-[var(--radius-md)] shadow-lg z-30 py-1 text-xs animate-fade-in">
              {onNavigate && (
                <button
                  onClick={() => { setShowMoreActions(false); onNavigate('retrieval') }}
                  className="w-full text-left px-3 py-1.5 text-[var(--foreground)] hover:bg-[var(--muted)] transition-colors"
                >
                  Inspect Retrieval
                </button>
              )}
              {onNavigate && (
                <button
                  onClick={() => { setShowMoreActions(false); onNavigate('documents') }}
                  className="w-full text-left px-3 py-1.5 text-[var(--foreground)] hover:bg-[var(--muted)] transition-colors"
                >
                  View Documents
                </button>
              )}
              <button
                onClick={clearChat}
                className="w-full text-left px-3 py-1.5 text-[var(--destructive)] hover:bg-[var(--muted)] transition-colors"
              >
                Clear History
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Messages Transcript Scroll Area */}
      <div className="flex-1 overflow-y-auto px-4 sm:px-8 py-6 w-full">
        <div className="max-w-5xl w-full mx-auto min-h-full flex flex-col justify-between">

          {messages.length === 0 ? (
            /* Balanced 6-Card Welcome Area */
            <div className="my-auto py-8 space-y-6 text-center animate-fade-in w-full">
              <div className="w-12 h-12 rounded-2xl glass-card border border-[var(--border)] text-[var(--foreground)] flex items-center justify-center mx-auto text-xl shadow-2xs">
                <FileCheck size={24} />
              </div>
              <div className="space-y-1.5 max-w-md mx-auto">
                <h2 className="text-base sm:text-lg font-semibold text-[var(--foreground)] tracking-tight">
                  How can I help you today?
                </h2>
                <p className="text-xs text-[var(--muted-foreground)] leading-relaxed">
                  Ask about billing, security, API usage, account management, or integrations.
                  Every answer is grounded in your documentation.
                </p>
              </div>

              {/* 6 Balanced Category Suggestions Grid */}
              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3 text-left w-full pt-2">
                {SUGGESTIONS.map((item) => (
                  <button
                    key={item.category}
                    onClick={() => sendMessage(item.prompt)}
                    className="flex flex-col justify-between p-3.5 rounded-[var(--radius-xl)] glass-card border border-[var(--border)] hover:border-[var(--ring)] hover:shadow-md transition-all text-xs cursor-pointer group space-y-2"
                  >
                    <div className="flex items-center gap-2">
                      <div className="p-1.5 rounded-lg bg-[var(--muted)] text-[var(--muted-foreground)] group-hover:text-[var(--foreground)] transition-colors">
                        {item.icon}
                      </div>
                      <p className="font-semibold text-[var(--foreground)] text-[11px]">
                        {item.category}
                      </p>
                    </div>
                    <p className="text-[var(--muted-foreground)] leading-normal line-clamp-2">
                      {item.prompt}
                    </p>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            /* Transcript List */
            <div className="space-y-4 w-full">
              {messages.map((msg, idx) => (
                <MessageBubble
                  key={msg.id}
                  msg={msg}
                  onRetry={() => {
                    const prevUser = [...messages.slice(0, idx)].reverse().find(m => m.role === 'user')
                    if (prevUser) sendMessage(prevUser.content)
                  }}
                />
              ))}
              {loading && (
                <div className="flex items-start gap-3 mb-4 animate-fade-in">
                  <div className="w-6 h-6 rounded-md bg-[var(--muted)] border border-[var(--border)] text-[var(--foreground)] flex items-center justify-center text-[10px] font-bold flex-shrink-0 mt-0.5">
                    AI
                  </div>
                  <div className="glass-card rounded-2xl rounded-tl-xs px-4 py-3 shadow-2xs">
                    <div className="flex gap-1.5 items-center py-0.5">
                      <span className="typing-dot" />
                      <span className="typing-dot" />
                      <span className="typing-dot" />
                      <span className="text-xs text-[var(--muted-foreground)] ml-2 font-mono">Searching & reasoning…</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}

          <div ref={bottomRef} />
        </div>
      </div>

      {/* Level 2 Chrome: Glass Composer Area */}
      <div className="px-4 sm:px-8 py-3.5 glass-panel border-t border-[var(--border)] flex-shrink-0 w-full z-10">
        <div className="max-w-5xl w-full mx-auto space-y-2.5">
          {/* Search Mode Ablation Selector & Voice Status */}
          <div className="flex flex-wrap items-center justify-between gap-2 px-1">
            <div className="flex items-center gap-1 bg-[var(--background)]/80 border border-[var(--border)] p-0.5 rounded-xl text-[11px] shadow-2xs">
              <span className="text-[10px] font-mono text-[var(--muted-foreground)] px-2 font-medium">Ablation Mode:</span>
              <button
                type="button"
                onClick={() => setSearchMode('hybrid')}
                className={`px-2.5 py-1 rounded-lg font-medium transition-all cursor-pointer ${
                  searchMode === 'hybrid'
                    ? 'bg-[var(--primary)] text-[var(--primary-foreground)] shadow-xs'
                    : 'text-[var(--muted-foreground)] hover:text-[var(--foreground)]'
                }`}
              >
                🌟 Hybrid (RRF)
              </button>
              <button
                type="button"
                onClick={() => setSearchMode('dense')}
                className={`px-2.5 py-1 rounded-lg font-medium transition-all cursor-pointer ${
                  searchMode === 'dense'
                    ? 'bg-indigo-600 text-white shadow-xs'
                    : 'text-[var(--muted-foreground)] hover:text-[var(--foreground)]'
                }`}
              >
                🔷 Dense Vector
              </button>
              <button
                type="button"
                onClick={() => setSearchMode('sparse')}
                className={`px-2.5 py-1 rounded-lg font-medium transition-all cursor-pointer ${
                  searchMode === 'sparse'
                    ? 'bg-amber-600 text-white shadow-xs'
                    : 'text-[var(--muted-foreground)] hover:text-[var(--foreground)]'
                }`}
              >
                🔶 BM25 Sparse
              </button>
            </div>

            {/* Voice listening pulse indicator */}
            {isListening && (
              <div className="flex items-center gap-2 px-2.5 py-1 rounded-full bg-rose-500/10 border border-rose-500/20 text-rose-600 dark:text-rose-400 text-[11px] font-medium animate-pulse font-mono">
                <span className="w-2 h-2 rounded-full bg-rose-500 animate-ping" />
                <span>Microphone active — speak clearly…</span>
              </div>
            )}
          </div>

          <div className="flex items-end gap-2 bg-[var(--background)]/60 border border-[var(--border)] focus-within:border-[var(--ring)] rounded-2xl p-2.5 transition-colors shadow-2xs">
            <textarea
              ref={inputRef}
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask a question about your docs… (Enter to send)"
              aria-label="Chat input"
              rows={1}
              className="flex-1 bg-transparent text-xs sm:text-sm text-[var(--foreground)] placeholder-[var(--muted-foreground)] resize-none outline-none leading-relaxed max-h-32 px-1"
              style={{ minHeight: '26px' }}
            />
            {/* Voice Dictation Button */}
            <button
              type="button"
              onClick={toggleVoice}
              aria-label={isListening ? "Stop listening" : "Voice input"}
              title={isListening ? "Stop listening" : "Voice dictation (Speech to text)"}
              className={`p-2 rounded-xl transition-all flex-shrink-0 cursor-pointer ${
                isListening
                  ? 'bg-rose-500 text-white animate-pulse shadow-md'
                  : 'text-[var(--muted-foreground)] hover:text-[var(--foreground)] hover:bg-[var(--muted)]'
              }`}
            >
              {isListening ? <MicOff size={15} /> : <Mic size={15} />}
            </button>

            <button
              onClick={() => sendMessage()}
              disabled={!input.trim() || loading}
              aria-label="Send message"
              className="p-2 rounded-xl bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 disabled:opacity-30 disabled:cursor-not-allowed transition-all flex-shrink-0 cursor-pointer"
            >
              <Send size={15} />
            </button>
          </div>


          <div className="flex items-center justify-between text-[10px] text-[var(--muted-foreground)] px-1">
            <span>Enter to send · Shift + Enter for new line</span>
            <span className="font-mono text-[9px] hidden sm:inline">Answers are grounded in connected documentation.</span>
          </div>
        </div>
      </div>

    </div>
  )
}

export default ChatView
