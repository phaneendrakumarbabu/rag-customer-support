import axios from 'axios'

const api = axios.create({
  baseURL: '',
  timeout: 120_000,
})

export interface Citation {
  citation_number: number
  doc_title: string
  source_file: string
  file_name: string
  section_heading: string
  excerpt: string
  url?: string
  chunk_id: string
  page: number
  retrieval_score: number
}

export interface Groundedness {
  passed: boolean
  score: number
  unsupported_claims: string[]
  reason: string
}

export interface RetrievalBreakdown {
  dense: Array<{ chunk: Record<string, unknown>; score: number }>
  sparse: Array<{ chunk: Record<string, unknown>; score: number }>
  fused: Array<{ chunk: Record<string, unknown>; score: number }>
  final: Array<{ chunk: Record<string, unknown>; score: number }>
}

export interface PipelineTraceChunk {
  doc_title: string
  source_file: string
  section: string
  score: number
  preview: string
}

export interface PipelineTrace {
  query_analysis?: {
    original_query: string
    rewritten_query: string
    intent: string
    entities: string[]
    keywords: string[]
  }
  retrieval?: {
    mode: 'hybrid' | 'dense' | 'sparse' | string
    dense_count: number
    dense_top_score: number
    sparse_count: number
    sparse_top_score: number
    fused_count: number
    selected_count: number
    top_chunks: PipelineTraceChunk[]
  }
  groundedness?: {
    score: number
    passed: boolean
    reason: string
  }
  timings?: Record<string, number>
}

export interface ChatResponse {
  request_id: string
  query: string
  rewritten_query: string
  intent: string
  answer: string
  citations: Citation[]
  retrieval: RetrievalBreakdown
  groundedness: Groundedness
  timings: Record<string, number>
  provider_meta: Record<string, string>
  errors: string[]
  retry_count: number
  search_mode?: string
  cached?: boolean
  pipeline_trace?: PipelineTrace
}

export interface DocumentInfo {
  doc_id: string
  file_name: string
  source_file: string
  document_type: string
  chunk_count: number
  file_size_bytes: number
  status: string
}

export interface ProviderStatus {
  name: string
  status: string
  model: string
  selected: boolean
}

export interface Settings {
  generator_provider: string
  embedder_provider: string
  retriever_provider: string
  chunker_provider: string
  dense_top_k: number
  sparse_top_k: number
  final_top_k: number
  rrf_k: number
  min_relevance_score: number
  max_agent_retries: number
  groundedness_threshold: number
  providers: ProviderStatus[]
  pipeline: Record<string, unknown>
}

export interface HealthStatus {
  status: string
  qdrant: string
  ollama: string
  gemini: string
  embedding_cache_size: number
  bm25_chunks: number
  uptime_seconds: number
  pipeline: Record<string, unknown>
  active_generator?: string
  active_embedder?: string
}

export interface EvalSummary {
  total_cases: number
  completed: number
  avg_faithfulness: number
  avg_answer_relevancy: number
  avg_citation_accuracy: number
  avg_citation_presence: number
  avg_latency_seconds: number
  pass_rate: number
  overall_pass: boolean
  report_path?: string
  cases: Record<string, unknown>[]
}

// ── API calls ──────────────────────────────────────────────────────────────

export interface ChatHistoryPayload {
  role: string
  content: string
}

export const chatApi = {
  ask: (query: string, history?: ChatHistoryPayload[], search_mode: string = 'hybrid') =>
    api.post<ChatResponse>('/api/chat', { query, history, search_mode }).then(r => r.data),
  streamAsk: async (
    query: string,
    onToken: (token: string) => void,
    onDone: (response: ChatResponse) => void,
    onError: (err: string) => void,
    history?: ChatHistoryPayload[],
    search_mode: string = 'hybrid',
  ) => {
    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query, stream: true, history, search_mode }),
      })

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }

      const reader = response.body?.getReader()
      if (!reader) throw new Error('ReadableStream not supported')

      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          const trimmed = line.trim()
          if (trimmed.startsWith('data: ')) {
            try {
              const data = JSON.parse(trimmed.slice(6))
              if (data.error) {
                onError(data.error)
                return
              }
              if (data.token) {
                onToken(data.token)
              }
              if (data.done && data.response) {
                onDone(data.response)
                return
              }
            } catch (e) {
              console.warn('Failed to parse SSE data:', line, e)
            }
          }
        }
      }
    } catch (err) {
      onError(err instanceof Error ? err.message : String(err))
    }
  },
}

export const documentsApi = {
  list: () => api.get<DocumentInfo[]>('/api/documents').then(r => r.data),
  ingest: (files: File[]) => {
    const form = new FormData()
    files.forEach(f => form.append('files', f))
    return api.post<{ status: string; message: string; doc_count: number; chunk_count: number }>(
      '/api/documents/ingest', form, { headers: { 'Content-Type': 'multipart/form-data' } }
    ).then(r => r.data)
  },
  rebuild: () =>
    api.post<{ status: string; message: string }>('/api/documents/ingest/rebuild').then(r => r.data),
  delete: (id: string) =>
    api.delete<{ status: string; message: string }>(`/api/documents/${id}`).then(r => r.data),
}

export const settingsApi = {
  get: () => api.get<Settings>('/api/settings').then(r => r.data),
  patch: (data: Partial<Settings>) =>
    api.patch<Settings>('/api/settings', data).then(r => r.data),
}

export const healthApi = {
  get: () => api.get<HealthStatus>('/api/health').then(r => r.data),
  live: () => api.get<{ status: string; uptime_seconds: number }>('/health').then(r => r.data),
}

export const evaluationApi = {
  run: (datasetPath?: string) =>
    api.post<EvalSummary>('/api/evaluation/run', { dataset_path: datasetPath || 'data/eval_set/qa.json' }).then(r => r.data),
  latest: () => api.get<EvalSummary>('/api/evaluation/latest').then(r => r.data),
}

export const retrievalApi = {
  inspect: (query: string) =>
    api.post<ChatResponse>('/api/chat', { query }).then(r => r.data),
}
