import React, { useState, useEffect } from 'react'
import {
  MessageSquare, FileText, Search as SearchIcon, Cpu, BarChart2,
  Activity, Settings as SettingsIcon, ChevronLeft, ChevronRight,
  Menu, X, User, ShieldCheck
} from 'lucide-react'
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query'
import ChatView from './views/ChatView'
import DocumentsView from './views/DocumentsView'
import ProvidersView from './views/ProvidersView'
import EvaluationView from './views/EvaluationView'
import SystemHealthView from './views/SystemHealthView'
import SettingsView from './views/SettingsView'
import RetrievalInspectorView from './views/RetrievalInspectorView'
import { ThemeToggle } from './components/ThemeToggle'
import NeuralBackground from './components/ui/flow-field-background'
import { AuthModal, type UserProfile } from './components/AuthModal'
import { healthApi } from './api'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      retry: 1,
    },
  },
})

export type View =
  | 'chat'
  | 'documents'
  | 'retrieval'
  | 'providers'
  | 'evaluation'
  | 'health'
  | 'settings'

interface NavItem {
  id: View
  label: string
  icon: React.ReactNode
}

interface NavGroup {
  name: string
  items: NavItem[]
}

const NAV_GROUPS: NavGroup[] = [
  {
    name: 'Workspace',
    items: [
      { id: 'chat', label: 'AI Support Chat', icon: <MessageSquare size={15} /> },
      { id: 'documents', label: 'Knowledge Base Docs', icon: <FileText size={15} /> },
    ],
  },
  {
    name: 'Intelligence',
    items: [
      { id: 'retrieval', label: 'Retrieval Inspector', icon: <SearchIcon size={15} /> },
      { id: 'providers', label: 'AI Providers & Knobs', icon: <Cpu size={15} /> },
      { id: 'evaluation', label: 'RAG Quality Eval', icon: <BarChart2 size={15} /> },
    ],
  },
  {
    name: 'Operations',
    items: [
      { id: 'health', label: 'System Operations', icon: <Activity size={15} /> },
    ],
  },
  {
    name: 'Configuration',
    items: [
      { id: 'settings', label: 'Pipeline Settings', icon: <SettingsIcon size={15} /> },
    ],
  },
]

const TITLE_MAP: Record<View, { category: string; title: string }> = {
  chat: { category: 'Workspace', title: 'AI Customer Support Agent' },
  documents: { category: 'Workspace', title: 'Knowledge Base Management' },
  retrieval: { category: 'Intelligence', title: 'Hybrid Retrieval Pipeline Inspector' },
  providers: { category: 'Intelligence', title: 'Model Providers & Hyperparameters' },
  evaluation: { category: 'Intelligence', title: 'RAG Quality Benchmark Dashboard' },
  health: { category: 'Operations', title: 'System Operations & Health' },
  settings: { category: 'Configuration', title: 'Pipeline Settings & Secrets' },
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AppShell />
    </QueryClientProvider>
  )
}

function AppShell() {
  const [view, setView] = useState<View>('chat')
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  const [authOpen, setAuthOpen] = useState(false)
  const [currentUser, setCurrentUser] = useState<UserProfile | null>({
    name: 'Support Ops',
    email: 'ops@cloudscale.io',
    role: 'Support Ops Admin',
    tier: 'Enterprise Tier',
  })

  const { data: health } = useQuery({
    queryKey: ['health'],
    queryFn: healthApi.get,
    refetchInterval: 15_000,
  })

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        setView('retrieval')
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  const handleSelectView = (v: View) => {
    setView(v)
    setMobileOpen(false)
  }

  const ActiveView = {
    chat: ChatView,
    documents: DocumentsView,
    retrieval: RetrievalInspectorView,
    providers: ProvidersView,
    evaluation: EvaluationView,
    health: SystemHealthView,
    settings: SettingsView,
  }[view]

  const currentTitle = TITLE_MAP[view]

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[var(--background)] text-[var(--foreground)] font-sans antialiased relative">

        {/* Mobile backdrop */}
        {mobileOpen && (
          <div
            onClick={() => setMobileOpen(false)}
            aria-hidden="true"
            className="fixed inset-0 bg-black/60 backdrop-blur-xs z-40 lg:hidden animate-fade-in"
          />
        )}

        {/* Level 2 Chrome: Translucent Glass Sidebar */}
        <aside
          className={`fixed lg:static inset-y-0 left-0 z-50 flex flex-col glass-panel transition-all duration-200 ease-in-out ${
            collapsed ? 'w-16' : 'w-60'
          } ${mobileOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}`}
        >
          {/* Branding Area */}
          <div className="flex items-center justify-between p-3.5 border-b border-[var(--sidebar-border)] min-h-[57px]">
            <div className="flex items-center gap-2.5 min-w-0">
              <div className="w-7 h-7 rounded-lg bg-[var(--primary)] text-[var(--primary-foreground)] flex items-center justify-center text-xs font-bold shadow-2xs flex-shrink-0">
                RAG
              </div>
              {(!collapsed || mobileOpen) && (
                <div className="min-w-0">
                  <p className="font-semibold text-xs text-[var(--sidebar-foreground)] truncate leading-none">
                    CloudScale RAG
                  </p>
                  <p className="text-[9px] font-mono text-[var(--muted-foreground)] truncate leading-none mt-1">
                    v2.4 · Customer Support
                  </p>
                </div>
              )}
            </div>
            <button
              onClick={() => setMobileOpen(false)}
              aria-label="Close menu"
              className="lg:hidden p-1 text-[var(--muted-foreground)] hover:text-[var(--foreground)] rounded-md cursor-pointer"
            >
              <X size={18} />
            </button>
          </div>

          {/* Navigation Groups */}
          <nav className="flex-1 py-3 px-2 overflow-y-auto space-y-4">
            {NAV_GROUPS.map((group) => (
              <div key={group.name} className="space-y-1">
                {(!collapsed || mobileOpen) && (
                  <p className="px-2 text-[10px] font-mono font-semibold uppercase tracking-wider text-[var(--muted-foreground)]">
                    {group.name}
                  </p>
                )}
                {group.items.map((item) => {
                  const active = view === item.id
                  return (
                    <button
                      key={item.id}
                      onClick={() => handleSelectView(item.id)}
                      aria-label={item.label}
                      title={collapsed && !mobileOpen ? item.label : undefined}
                      className={`w-full flex items-center gap-2.5 px-2.5 py-1.5 rounded-[var(--radius-md)] text-xs font-medium transition-colors relative cursor-pointer ${
                        active
                          ? 'bg-[var(--sidebar-accent)] text-[var(--sidebar-accent-foreground)] font-semibold shadow-2xs'
                          : 'text-[var(--muted-foreground)] hover:text-[var(--sidebar-foreground)] hover:bg-[var(--sidebar-accent)]/50'
                      } ${collapsed && !mobileOpen ? 'justify-center px-0' : ''}`}
                    >
                      {active && (
                        <div className="absolute left-0 top-1/2 -translate-y-1/2 w-1 h-4 bg-[var(--primary)] rounded-r-full" />
                      )}
                      <span className="flex-shrink-0">{item.icon}</span>
                      {(!collapsed || mobileOpen) && (
                        <span className="truncate">{item.label}</span>
                      )}
                    </button>
                  )
                })}
              </div>
            ))}
          </nav>

          {/* Sidebar Footer */}
          <div className="p-2 border-t border-[var(--sidebar-border)] space-y-2">
            {(!collapsed || mobileOpen) && (
              <div className={`flex items-center gap-2 px-2.5 py-1.5 rounded-[var(--radius-sm)] bg-[var(--muted)]/50 border border-[var(--border)] text-[11px] text-[var(--muted-foreground)]`}>
                <span className={`w-2 h-2 rounded-full ${health?.status === 'healthy' ? 'bg-emerald-500 animate-pulse' : health ? 'bg-amber-500' : 'bg-[var(--muted-foreground)]'}`} />
                <span className="truncate font-medium font-mono text-[10px]">
                  {health?.status === 'healthy' ? 'Systems Operational' : health ? 'Service Degraded' : 'Checking status…'}
                </span>
              </div>
            )}

            <div className="flex items-center justify-between gap-1 px-1">
              {(!collapsed || mobileOpen) && (
                <button
                  onClick={() => setAuthOpen(true)}
                  title="Account Settings & SSO"
                  className="flex items-center gap-2 min-w-0 px-1 py-1 rounded-[var(--radius-sm)] hover:bg-[var(--sidebar-accent)]/50 transition-colors text-left cursor-pointer"
                >
                  <div className="w-6 h-6 rounded-full bg-[var(--primary)]/10 text-[var(--primary)] flex items-center justify-center text-[10px] font-bold border border-[var(--primary)]/20 flex-shrink-0">
                    {currentUser ? currentUser.name.charAt(0).toUpperCase() : <User size={12} />}
                  </div>
                  <div className="min-w-0">
                    <p className="text-[11px] font-medium text-[var(--foreground)] truncate leading-none">
                      {currentUser ? currentUser.name : 'Sign In'}
                    </p>
                    <p className="text-[9px] font-mono text-[var(--muted-foreground)] truncate leading-none mt-0.5">
                      {currentUser ? currentUser.tier : 'SSO / Auth'}
                    </p>
                  </div>
                </button>
              )}
              <button
                onClick={() => setCollapsed(!collapsed)}
                aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
                title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
                className="hidden lg:flex items-center justify-center p-1.5 rounded-[var(--radius-sm)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] hover:bg-[var(--sidebar-accent)] transition-colors cursor-pointer"
              >
                {collapsed ? <ChevronRight size={14} /> : <ChevronLeft size={14} />}
              </button>
            </div>
          </div>
        </aside>

        {/* Main Content Area */}
        <div className="flex-1 flex flex-col min-w-0 h-full overflow-hidden relative">

          {/* Level 2 Chrome: Glass Header Bar */}
          <header className="flex items-center justify-between px-4 sm:px-6 py-2.5 glass-panel sticky top-0 z-20 min-h-[57px] flex-shrink-0">
            <div className="flex items-center gap-3 min-w-0">
              <button
                onClick={() => setMobileOpen(true)}
                aria-label="Open navigation menu"
                className="lg:hidden p-1.5 text-[var(--muted-foreground)] hover:text-[var(--foreground)] rounded-[var(--radius-sm)] border border-[var(--border)] cursor-pointer"
              >
                <Menu size={16} />
              </button>
              <div className="flex items-center gap-2 text-xs text-[var(--muted-foreground)] min-w-0 font-mono">
                <span className="hidden sm:inline text-[var(--muted-foreground)] font-medium">
                  {currentTitle.category}
                </span>
                <span className="hidden sm:inline text-[var(--border)]">/</span>
                <span className="font-semibold text-[var(--foreground)] truncate font-sans">
                  {currentTitle.title}
                </span>
              </div>
            </div>

            {/* Top Bar Right Actions */}
            <div className="flex items-center gap-2">
              <button
                onClick={() => setView('retrieval')}
                title="Search knowledge base"
                className="hidden md:flex items-center gap-2 px-2.5 py-1 text-xs text-[var(--muted-foreground)] bg-[var(--muted)] border border-[var(--border)] rounded-[var(--radius-sm)] hover:text-[var(--foreground)] hover:border-[var(--ring)] transition-colors cursor-pointer"
              >
                <SearchIcon size={13} />
                <span>Search docs…</span>
                <kbd className="font-mono text-[10px] px-1 py-0.2 bg-[var(--card)] border border-[var(--border)] rounded text-[var(--muted-foreground)]">
                  ⌘K
                </kbd>
              </button>

              {/* Theme Toggle Component */}
              <ThemeToggle />

              {/* User Sign In / Profile Button */}
              <button
                onClick={() => setAuthOpen(true)}
                title="Manage Account & SSO"
                className="flex items-center gap-1.5 px-2.5 py-1 text-xs text-[var(--foreground)] bg-[var(--muted)] border border-[var(--border)] rounded-[var(--radius-sm)] hover:border-[var(--ring)] transition-colors cursor-pointer"
              >
                <User size={13} className="text-[var(--primary)]" />
                <span className="font-medium text-[11px] font-mono">{currentUser ? currentUser.name : 'Sign In'}</span>
              </button>

              {/* Security Badge */}
              <div className="hidden sm:flex items-center gap-1 text-[11px] font-mono px-2 py-1 rounded-[var(--radius-sm)] bg-[var(--muted)] text-[var(--muted-foreground)] border border-[var(--border)]">
                <ShieldCheck size={12} className="text-emerald-500" />
                <span>Grounded RAG</span>
              </div>
            </div>
          </header>

          {/* Level 0 Base Canvas with Low Opacity Neural Particle Field */}
          <main className="flex-1 flex flex-col min-w-0 w-full overflow-hidden bg-[var(--background)] relative">
            <NeuralBackground className="absolute inset-0 z-0 opacity-25 dark:opacity-20 pointer-events-none" />
            <div className="relative z-10 flex-1 overflow-hidden flex flex-col">
              <ActiveView onNavigate={setView} />
            </div>
          </main>
        </div>

        {/* Auth Sign In / Sign Up Modal */}
        <AuthModal
          isOpen={authOpen}
          onClose={() => setAuthOpen(false)}
          user={currentUser}
          onLogin={setCurrentUser}
          onLogout={() => setCurrentUser(null)}
        />
      </div>
    )
  }

export default App
