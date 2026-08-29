import type { FormEvent } from 'react'
import { ArrowRight, LoaderCircle, Sparkles } from 'lucide-react'

type AuthMode = 'login' | 'register'

type Props = {
  mode: AuthMode
  setMode: (mode: AuthMode) => void
  onSubmit: (form: HTMLFormElement) => void
  busy: boolean
  error: string
}

export function AuthPage({ mode, setMode, onSubmit, busy, error }: Props) {
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    onSubmit(event.currentTarget)
  }

  return <div className="auth-page"><div className="auth-art"><div className="brand light"><span className="brand-mark">J</span><span>JDForge<span className="brand-accent">AI</span></span></div><div className="art-copy"><span className="eyebrow light-text">Research, with receipts.</span><h1>Turn a job description into a sharper interview plan.</h1><p>Extract the signal from the role, then ground your preparation in current, source-backed research.</p></div><div className="art-footer">Built for thoughtful preparation <Sparkles size={15} /></div></div><div className="auth-panel"><div className="auth-form"><span className="eyebrow">Welcome back</span><h2>{mode === 'login' ? 'Open your workspace' : 'Create your workspace'}</h2><p className="muted">{mode === 'login' ? 'Sign in to continue your research.' : 'Keep every role and report in one place.'}</p><form onSubmit={submit}>{mode === 'register' && <label>Name<input name="name" required minLength={2} placeholder="Your name" /></label>}<label>Email<input name="email" type="email" required placeholder="you@example.com" /></label><label>Password<input name="password" type="password" required minLength={5} placeholder="At least 5 characters" /></label>{error && <div className="form-error">{error}</div>}<button className="primary wide" disabled={busy}>{busy ? <LoaderCircle className="spin" size={18} /> : <ArrowRight size={18} />}{mode === 'login' ? 'Sign in' : 'Create account'}</button></form><button className="text-button" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>{mode === 'login' ? 'New here? Create an account' : 'Already have an account? Sign in'}</button></div></div></div>
}
