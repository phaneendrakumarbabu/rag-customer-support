import React, { useState } from 'react'
import { X, Eye, EyeOff, Lock, Mail, User, Shield, CheckCircle, ArrowRight, Code } from 'lucide-react'

export interface UserProfile {
  name: string
  email: string
  role: string
  tier: string
}

interface AuthModalProps {
  isOpen: boolean
  onClose: () => void
  user: UserProfile | null
  onLogin: (user: UserProfile) => void
  onLogout: () => void
}

export const AuthModal: React.FC<AuthModalProps> = ({
  isOpen,
  onClose,
  user,
  onLogin,
  onLogout,
}) => {
  const [tab, setTab] = useState<'signin' | 'signup'>('signin')
  const [showPassword, setShowPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const [successMsg, setSuccessMsg] = useState('')

  // Form State
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [fullName, setFullName] = useState('')
  const [role, setRole] = useState('Support Ops Admin')

  if (!isOpen) return null

  const handleSignIn = (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setSuccessMsg('')

    setTimeout(() => {
      setLoading(false)
      const signedInUser: UserProfile = {
        name: email.split('@')[0] || 'Support Agent',
        email: email || 'agent@cloudscale.io',
        role: 'Support Administrator',
        tier: 'Enterprise Tier',
      }
      onLogin(signedInUser)
      setSuccessMsg('Successfully signed in!')
      setTimeout(() => {
        setSuccessMsg('')
        onClose()
      }, 1000)
    }, 800)
  }

  const handleSignUp = (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setSuccessMsg('')

    setTimeout(() => {
      setLoading(false)
      const newUser: UserProfile = {
        name: fullName || 'New Agent',
        email: email || 'newagent@cloudscale.io',
        role: role,
        tier: 'Enterprise Tier',
      }
      onLogin(newUser)
      setSuccessMsg('Account created successfully!')
      setTimeout(() => {
        setSuccessMsg('')
        onClose()
      }, 1000)
    }, 800)
  }

  // Calculate simple password strength
  const getPasswordStrength = () => {
    if (!password) return { label: '', color: 'bg-[var(--border)]', width: 'w-0' }
    if (password.length < 6) return { label: 'Weak', color: 'bg-rose-500', width: 'w-1/3' }
    if (password.length < 10) return { label: 'Medium', color: 'bg-amber-500', width: 'w-2/3' }
    return { label: 'Strong', color: 'bg-emerald-500', width: 'w-full' }
  }

  const strength = getPasswordStrength()

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-xs animate-fade-in">
      <div className="w-full max-w-md glass-panel rounded-[var(--radius-xl)] shadow-2xl border border-[var(--border)] overflow-hidden relative">
        
        {/* Header Branding */}
        <div className="flex items-center justify-between p-5 border-b border-[var(--border)] bg-[var(--muted)]/30">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-[var(--primary)] text-[var(--primary-foreground)] flex items-center justify-center text-xs font-bold shadow-2xs">
              RAG
            </div>
            <div>
              <h3 className="font-semibold text-sm text-[var(--foreground)] leading-tight">
                CloudScale RAG Auth
              </h3>
              <p className="text-[10px] font-mono text-[var(--muted-foreground)]">
                Enterprise SSO & Account Control
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 text-[var(--muted-foreground)] hover:text-[var(--foreground)] rounded-md hover:bg-[var(--muted)] transition-colors cursor-pointer"
          >
            <X size={18} />
          </button>
        </div>

        {/* If user is already logged in, display Account Settings View */}
        {user ? (
          <div className="p-6 space-y-5">
            <div className="flex items-center gap-4 p-4 rounded-xl bg-[var(--muted)]/50 border border-[var(--border)]">
              <div className="w-12 h-12 rounded-full bg-[var(--primary)]/10 text-[var(--primary)] border border-[var(--primary)]/20 flex items-center justify-center font-bold text-lg">
                {user.name.charAt(0).toUpperCase()}
              </div>
              <div className="min-w-0 flex-1">
                <h4 className="font-semibold text-sm text-[var(--foreground)] truncate">
                  {user.name}
                </h4>
                <p className="text-xs text-[var(--muted-foreground)] font-mono truncate">
                  {user.email}
                </p>
                <div className="flex items-center gap-2 mt-1.5">
                  <span className="text-[10px] font-mono font-medium px-2 py-0.5 rounded bg-[var(--card)] border border-[var(--border)] text-[var(--foreground)]">
                    {user.role}
                  </span>
                  <span className="text-[10px] font-mono text-emerald-500 font-semibold">
                    {user.tier}
                  </span>
                </div>
              </div>
            </div>

            <div className="space-y-2 text-xs text-[var(--muted-foreground)]">
              <div className="flex items-center justify-between py-1.5 border-b border-[var(--border)]/40 font-mono">
                <span>Authentication Mode</span>
                <span className="text-[var(--foreground)] font-semibold">OAuth / SSO</span>
              </div>
              <div className="flex items-center justify-between py-1.5 border-b border-[var(--border)]/40 font-mono">
                <span>Security Clearance</span>
                <span className="text-emerald-500 font-semibold">Level 3 (Full RAG Access)</span>
              </div>
            </div>

            <div className="pt-2 flex gap-3">
              <button
                onClick={onClose}
                className="flex-1 py-2 text-xs font-medium bg-[var(--muted)] border border-[var(--border)] rounded-lg text-[var(--foreground)] hover:bg-[var(--accent)] transition-colors cursor-pointer"
              >
                Close
              </button>
              <button
                onClick={() => {
                  onLogout()
                  onClose()
                }}
                className="flex-1 py-2 text-xs font-medium bg-rose-500/10 border border-rose-500/20 rounded-lg text-rose-500 hover:bg-rose-500/20 transition-colors cursor-pointer"
              >
                Sign Out
              </button>
            </div>
          </div>
        ) : (
          /* Sign In / Sign Up Forms */
          <div className="p-6 space-y-5">
            
            {/* Tabs */}
            <div className="flex p-1 rounded-lg bg-[var(--muted)] border border-[var(--border)] text-xs font-medium">
              <button
                onClick={() => { setTab('signin'); setSuccessMsg('') }}
                className={`flex-1 py-1.5 rounded-md transition-all cursor-pointer ${
                  tab === 'signin'
                    ? 'bg-[var(--card)] text-[var(--foreground)] shadow-2xs font-semibold'
                    : 'text-[var(--muted-foreground)] hover:text-[var(--foreground)]'
                }`}
              >
                Sign In
              </button>
              <button
                onClick={() => { setTab('signup'); setSuccessMsg('') }}
                className={`flex-1 py-1.5 rounded-md transition-all cursor-pointer ${
                  tab === 'signup'
                    ? 'bg-[var(--card)] text-[var(--foreground)] shadow-2xs font-semibold'
                    : 'text-[var(--muted-foreground)] hover:text-[var(--foreground)]'
                }`}
              >
                Create Account
              </button>
            </div>

            {/* Notification Banner */}
            {successMsg && (
              <div className="p-3 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-500 text-xs flex items-center gap-2 animate-fade-in font-medium">
                <CheckCircle size={14} />
                <span>{successMsg}</span>
              </div>
            )}

            {/* Sign In Form */}
            {tab === 'signin' && (
              <form onSubmit={handleSignIn} className="space-y-4">
                <div className="space-y-1.5">
                  <label className="text-[11px] font-mono font-medium text-[var(--muted-foreground)] uppercase">
                    Work Email Address
                  </label>
                  <div className="relative">
                    <Mail size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--muted-foreground)]" />
                    <input
                      type="email"
                      required
                      placeholder="name@cloudscale.io"
                      value={email}
                      onChange={e => setEmail(e.target.value)}
                      className="w-full pl-9 pr-3 py-2 text-xs bg-[var(--background)] border border-[var(--border)] rounded-lg text-[var(--foreground)] focus:outline-none focus:border-[var(--ring)] transition-colors"
                    />
                  </div>
                </div>

                <div className="space-y-1.5">
                  <div className="flex items-center justify-between">
                    <label className="text-[11px] font-mono font-medium text-[var(--muted-foreground)] uppercase">
                      Password
                    </label>
                    <a href="#forgot" onClick={e => e.preventDefault()} className="text-[10px] font-mono text-[var(--primary)] hover:underline">
                      Forgot Password?
                    </a>
                  </div>
                  <div className="relative">
                    <Lock size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--muted-foreground)]" />
                    <input
                      type={showPassword ? 'text' : 'password'}
                      required
                      placeholder="••••••••••••"
                      value={password}
                      onChange={e => setPassword(e.target.value)}
                      className="w-full pl-9 pr-9 py-2 text-xs bg-[var(--background)] border border-[var(--border)] rounded-lg text-[var(--foreground)] focus:outline-none focus:border-[var(--ring)] transition-colors"
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="absolute right-3 top-1/2 -translate-y-1/2 text-[var(--muted-foreground)] hover:text-[var(--foreground)] cursor-pointer"
                    >
                      {showPassword ? <EyeOff size={14} /> : <Eye size={14} />}
                    </button>
                  </div>
                </div>

                <div className="flex items-center gap-2 text-xs text-[var(--muted-foreground)]">
                  <input type="checkbox" id="remember" defaultChecked className="rounded border-[var(--border)] text-[var(--primary)] cursor-pointer" />
                  <label htmlFor="remember" className="cursor-pointer">Remember this workstation for 30 days</label>
                </div>

                <button
                  type="submit"
                  disabled={loading}
                  className="w-full py-2.5 bg-[var(--primary)] text-[var(--primary-foreground)] rounded-lg text-xs font-semibold flex items-center justify-center gap-2 hover:opacity-90 transition-opacity cursor-pointer shadow-xs disabled:opacity-50"
                >
                  {loading ? (
                    <span>Authenticating…</span>
                  ) : (
                    <>
                      <span>Sign In to CloudScale</span>
                      <ArrowRight size={14} />
                    </>
                  )}
                </button>
              </form>
            )}

            {/* Sign Up Form */}
            {tab === 'signup' && (
              <form onSubmit={handleSignUp} className="space-y-3.5">
                <div className="space-y-1">
                  <label className="text-[11px] font-mono font-medium text-[var(--muted-foreground)] uppercase">
                    Full Name
                  </label>
                  <div className="relative">
                    <User size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--muted-foreground)]" />
                    <input
                      type="text"
                      required
                      placeholder="Alex Mercer"
                      value={fullName}
                      onChange={e => setFullName(e.target.value)}
                      className="w-full pl-9 pr-3 py-2 text-xs bg-[var(--background)] border border-[var(--border)] rounded-lg text-[var(--foreground)] focus:outline-none focus:border-[var(--ring)] transition-colors"
                    />
                  </div>
                </div>

                <div className="space-y-1">
                  <label className="text-[11px] font-mono font-medium text-[var(--muted-foreground)] uppercase">
                    Work Email
                  </label>
                  <div className="relative">
                    <Mail size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--muted-foreground)]" />
                    <input
                      type="email"
                      required
                      placeholder="alex@cloudscale.io"
                      value={email}
                      onChange={e => setEmail(e.target.value)}
                      className="w-full pl-9 pr-3 py-2 text-xs bg-[var(--background)] border border-[var(--border)] rounded-lg text-[var(--foreground)] focus:outline-none focus:border-[var(--ring)] transition-colors"
                    />
                  </div>
                </div>

                <div className="space-y-1">
                  <label className="text-[11px] font-mono font-medium text-[var(--muted-foreground)] uppercase">
                    Access Role
                  </label>
                  <select
                    value={role}
                    onChange={e => setRole(e.target.value)}
                    className="w-full px-3 py-2 text-xs bg-[var(--background)] border border-[var(--border)] rounded-lg text-[var(--foreground)] focus:outline-none focus:border-[var(--ring)] transition-colors"
                  >
                    <option value="Support Ops Admin">Support Ops Admin</option>
                    <option value="Support Tier 2 Specialist">Support Tier 2 Specialist</option>
                    <option value="RAG Pipeline Engineer">RAG Pipeline Engineer</option>
                  </select>
                </div>

                <div className="space-y-1">
                  <label className="text-[11px] font-mono font-medium text-[var(--muted-foreground)] uppercase">
                    Create Password
                  </label>
                  <div className="relative">
                    <Lock size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--muted-foreground)]" />
                    <input
                      type={showPassword ? 'text' : 'password'}
                      required
                      placeholder="At least 8 characters"
                      value={password}
                      onChange={e => setPassword(e.target.value)}
                      className="w-full pl-9 pr-9 py-2 text-xs bg-[var(--background)] border border-[var(--border)] rounded-lg text-[var(--foreground)] focus:outline-none focus:border-[var(--ring)] transition-colors"
                    />
                  </div>
                  {password && (
                    <div className="flex items-center gap-2 mt-1">
                      <div className="flex-1 h-1 bg-[var(--muted)] rounded-full overflow-hidden">
                        <div className={`h-full ${strength.color} ${strength.width} transition-all`} />
                      </div>
                      <span className="text-[9px] font-mono text-[var(--muted-foreground)]">{strength.label}</span>
                    </div>
                  )}
                </div>

                <button
                  type="submit"
                  disabled={loading}
                  className="w-full py-2.5 bg-[var(--primary)] text-[var(--primary-foreground)] rounded-lg text-xs font-semibold flex items-center justify-center gap-2 hover:opacity-90 transition-opacity cursor-pointer shadow-xs disabled:opacity-50 mt-2"
                >
                  {loading ? (
                    <span>Creating Account…</span>
                  ) : (
                    <>
                      <span>Create Enterprise Account</span>
                      <ArrowRight size={14} />
                    </>
                  )}
                </button>
              </form>
            )}

            {/* Quick SSO Options */}
            <div className="pt-3 border-t border-[var(--border)]">
              <p className="text-[10px] font-mono text-center text-[var(--muted-foreground)] mb-2.5 uppercase">
                Or Single Sign-On via Enterprise SAML
              </p>
              <div className="grid grid-cols-2 gap-2">
                <button
                  type="button"
                  onClick={() => {
                    onLogin({ name: 'Google SSO User', email: 'sso@cloudscale.io', role: 'Enterprise Admin', tier: 'Enterprise Tier' })
                    onClose()
                  }}
                  className="flex items-center justify-center gap-2 py-1.5 px-3 bg-[var(--muted)] border border-[var(--border)] hover:bg-[var(--accent)] rounded-lg text-xs text-[var(--foreground)] font-medium transition-colors cursor-pointer"
                >
                  <Shield size={13} className="text-emerald-500" />
                  <span>Google Workspace</span>
                </button>
                <button
                  type="button"
                  onClick={() => {
                    onLogin({ name: 'GitHub Developer', email: 'dev@cloudscale.io', role: 'DevOps Lead', tier: 'Enterprise Tier' })
                    onClose()
                  }}
                  className="flex items-center justify-center gap-2 py-1.5 px-3 bg-[var(--muted)] border border-[var(--border)] hover:bg-[var(--accent)] rounded-lg text-xs text-[var(--foreground)] font-medium transition-colors cursor-pointer"
                >
                  <Code size={13} />
                  <span>GitHub Enterprise</span>
                </button>
              </div>
            </div>

          </div>
        )}

      </div>
    </div>
  )
}
