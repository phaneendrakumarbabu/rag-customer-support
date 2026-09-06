import React, { useState, useCallback } from 'react'
import { Upload, Trash2, RefreshCw, FileText, Search as SearchIcon, AlertCircle, FileCode, CheckCircle2 } from 'lucide-react'
import { documentsApi } from '../api'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'

const DocumentsView: React.FC = () => {
  const qc = useQueryClient()
  const [search, setSearch] = useState('')
  const [filterType, setFilterType] = useState<string>('all')
  const [dragOver, setDragOver] = useState(false)

  const { data: docs = [], isLoading, error } = useQuery({
    queryKey: ['documents'],
    queryFn: documentsApi.list,
    refetchInterval: 5000,
  })

  const uploadMut = useMutation({
    mutationFn: (files: File[]) => documentsApi.ingest(files),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['documents'] }),
  })

  const deleteMut = useMutation({
    mutationFn: (id: string) => documentsApi.delete(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['documents'] }),
  })

  const rebuildMut = useMutation({
    mutationFn: documentsApi.rebuild,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['documents'] }),
  })

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const files = Array.from(e.dataTransfer.files)
    if (files.length) uploadMut.mutate(files)
  }, [uploadMut])

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || [])
    if (files.length) uploadMut.mutate(files)
    e.target.value = ''
  }

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
  }

  const filtered = docs.filter(d => {
    const matchesSearch = d.file_name.toLowerCase().includes(search.toLowerCase())
    const matchesType = filterType === 'all' || d.document_type.toLowerCase() === filterType.toLowerCase()
    return matchesSearch && matchesType
  })

  const totalChunks = docs.reduce((acc, d) => acc + d.chunk_count, 0)

  return (
    <div className="h-full overflow-y-auto p-4 sm:p-8 bg-[var(--background)] w-full">
      <div className="max-w-6xl w-full mx-auto space-y-6 animate-fade-in">

        {/* Top Header Card */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4.5 rounded-[var(--radius-xl)] glass-card shadow-2xs w-full">
          <div>
            <h1 className="text-sm sm:text-base font-semibold text-[var(--foreground)] tracking-tight">
              Knowledge Base Documents
            </h1>
            <p className="text-xs text-[var(--muted-foreground)] mt-0.5 font-mono tabular-nums">
              {docs.length} documents indexed ({totalChunks} total vector chunks)
            </p>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => rebuildMut.mutate()}
              disabled={rebuildMut.isPending}
              className="flex items-center gap-1.5 text-xs font-medium px-3.5 py-2 bg-[var(--muted)] border border-[var(--border)] rounded-[var(--radius-md)] text-[var(--foreground)] hover:bg-[var(--accent)] transition-colors disabled:opacity-50 cursor-pointer"
            >
              <RefreshCw size={13} className={rebuildMut.isPending ? 'animate-spin' : ''} />
              <span>{rebuildMut.isPending ? 'Rebuilding…' : 'Rebuild Index'}</span>
            </button>
          </div>
        </div>

        {/* Level 1 Glass Card Dropzone */}
        <div
          onDragOver={e => { e.preventDefault(); setDragOver(true) }}
          onDragLeave={() => setDragOver(false)}
          onDrop={handleDrop}
          className={`border border-dashed rounded-[var(--radius-xl)] p-5 text-center transition-all glass-card w-full ${
            dragOver
              ? 'border-[var(--ring)] bg-[var(--muted)]/60'
              : 'border-[var(--border)] hover:border-[var(--muted-foreground)]'
          }`}
        >
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4 w-full px-2">
            <div className="flex items-center gap-3 text-left min-w-0">
              <div className="w-10 h-10 rounded-lg bg-[var(--muted)] text-[var(--foreground)] flex items-center justify-center flex-shrink-0 border border-[var(--border)]">
                <Upload size={18} />
              </div>
              <div className="min-w-0">
                <p className="text-xs font-semibold text-[var(--foreground)] truncate">Upload Document to Knowledge Base</p>
                <p className="text-[11px] text-[var(--muted-foreground)] truncate font-mono">Supports Markdown (.md), Plain Text (.txt), HTML (.html), PDF (.pdf) up to 20MB</p>
              </div>
            </div>
            <label className="inline-flex items-center gap-1.5 px-4 py-2 bg-[var(--primary)] text-[var(--primary-foreground)] text-xs font-medium rounded-[var(--radius-md)] cursor-pointer hover:opacity-90 transition-opacity flex-shrink-0">
              <span>Choose File</span>
              <input type="file" multiple accept=".md,.txt,.html,.pdf" onChange={handleFileInput} className="sr-only" />
            </label>
          </div>
        </div>

        {/* Ingestion Progress Notifications */}
        {uploadMut.isPending && (
          <div className="flex items-center gap-2 text-xs text-[var(--foreground)] bg-[var(--muted)] border border-[var(--border)] rounded-[var(--radius-lg)] px-4 py-3 font-mono w-full">
            <RefreshCw size={13} className="animate-spin text-indigo-500" />
            <span>Parsing file structure, generating sentence chunks & vector embeddings…</span>
          </div>
        )}
        {uploadMut.isSuccess && (
          <div className="flex items-center gap-2 text-xs text-emerald-600 dark:text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 rounded-[var(--radius-lg)] px-4 py-3 font-mono w-full">
            <CheckCircle2 size={14} />
            <span>{(uploadMut.data as { message?: string })?.message || 'Ingestion completed successfully'}</span>
          </div>
        )}
        {uploadMut.isError && (
          <div className="flex items-center gap-2 text-xs text-[var(--destructive)] bg-[var(--card)] border border-[var(--destructive)] rounded-[var(--radius-lg)] px-4 py-3 w-full">
            <AlertCircle size={14} />
            <span>Ingestion failed: {String((uploadMut.error as Error)?.message)}</span>
          </div>
        )}

        {/* Search Bar & Filter Tabs */}
        <div className="flex flex-col sm:flex-row items-center justify-between gap-3 w-full">
          <div className="relative w-full sm:w-80">
            <SearchIcon size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--muted-foreground)]" />
            <input
              value={search}
              onChange={e => setSearch(e.target.value)}
              placeholder="Search documents by filename…"
              className="w-full bg-[var(--card)] border border-[var(--border)] rounded-[var(--radius-md)] pl-9 pr-3 py-2 text-xs text-[var(--foreground)] placeholder-[var(--muted-foreground)] outline-none focus:border-[var(--ring)] transition-colors"
            />
          </div>
          <div className="flex items-center gap-1.5 text-xs w-full sm:w-auto justify-start sm:justify-end">
            {['all', 'md', 'txt', 'html', 'pdf'].map(type => (
              <button
                key={type}
                onClick={() => setFilterType(type)}
                className={`px-3 py-1 rounded-[var(--radius-sm)] text-xs font-mono capitalize transition-colors cursor-pointer ${
                  filterType === type
                    ? 'bg-[var(--primary)] text-[var(--primary-foreground)] font-semibold'
                    : 'bg-[var(--card)] text-[var(--muted-foreground)] border border-[var(--border)] hover:text-[var(--foreground)]'
                }`}
              >
                {type}
              </button>
            ))}
          </div>
        </div>

        {/* Documents Table / Grid (Base Surface with Glass Hover) */}
        {isLoading ? (
          <div className="space-y-2.5 w-full">
            {[1, 2, 3, 4].map(i => <div key={i} className="h-16 shimmer rounded-xl" />)}
          </div>
        ) : error ? (
          <div className="text-xs text-[var(--destructive)] bg-[var(--card)] border border-[var(--destructive)] rounded-xl p-4 flex items-center gap-2 w-full">
            <AlertCircle size={14} />
            <span>Failed to load documents list from server.</span>
          </div>
        ) : filtered.length === 0 ? (
          <div className="text-center py-12 bg-[var(--card)] border border-[var(--border)] rounded-xl text-[var(--muted-foreground)] w-full">
            <FileText size={28} className="mx-auto mb-2 opacity-30" />
            <p className="text-xs font-medium">{docs.length === 0 ? 'No documents indexed yet.' : 'No matching documents found.'}</p>
          </div>
        ) : (
          <div className="bg-[var(--card)] border border-[var(--border)] rounded-[var(--radius-xl)] overflow-hidden shadow-2xs w-full">
            <div className="divide-y divide-[var(--border)]">
              {filtered.map(doc => (
                <div
                  key={doc.doc_id}
                  className="flex items-center justify-between p-4 hover:bg-[var(--muted)]/50 transition-colors group w-full"
                >
                  <div className="flex items-center gap-3.5 min-w-0 flex-1">
                    <div className="w-9 h-9 rounded-lg bg-[var(--muted)] text-[var(--foreground)] flex items-center justify-center flex-shrink-0 border border-[var(--border)] font-mono text-xs">
                      {doc.document_type === 'md' ? <FileCode size={15} /> : <FileText size={15} />}
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="text-xs font-semibold text-[var(--foreground)] truncate font-mono">
                        {doc.file_name}
                      </p>
                      <div className="flex items-center gap-2 mt-1 text-[11px] font-mono text-[var(--muted-foreground)] tabular-nums">
                        <span>{formatSize(doc.file_size_bytes)}</span>
                        <span>·</span>
                        <span>{doc.chunk_count} chunks</span>
                        <span>·</span>
                        <span className={`font-semibold ${doc.status === 'indexed' ? 'text-emerald-500' : 'text-amber-500'}`}>
                          {doc.status}
                        </span>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center gap-3">
                    <span className="text-[10px] font-mono px-2.5 py-0.5 rounded bg-[var(--muted)] border border-[var(--border)] uppercase text-[var(--muted-foreground)] font-semibold">
                      {doc.document_type}
                    </span>
                    <button
                      onClick={() => deleteMut.mutate(doc.doc_id)}
                      disabled={deleteMut.isPending && deleteMut.variables === doc.doc_id}
                      aria-label={`Delete ${doc.file_name}`}
                      title="Delete document"
                      className="p-1.5 text-[var(--muted-foreground)] hover:text-[var(--destructive)] hover:bg-[var(--muted)] rounded-md transition-colors opacity-0 group-hover:opacity-100 disabled:opacity-30 cursor-pointer"
                    >
                      <Trash2 size={14} />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

      </div>
    </div>
  )
}

export default DocumentsView
