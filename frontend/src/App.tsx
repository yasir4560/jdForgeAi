import { useEffect, useState } from 'react'
import { BookOpen, CircleUserRound, FileText, LoaderCircle, LogOut, ShieldCheck } from 'lucide-react'
import { api, type ResearchResponse, type ResumeGapResponse } from './api'
import { AuthPage } from './pages/AuthPage'
import { DashboardPage } from './pages/DashboardPage'
import { JobAnalysisPage } from './pages/JobAnalysisPage'
import { ResearchPage } from './pages/ResearchPage'
import { ResumeAnalysisPage } from './pages/ResumeAnalysisPage'
import type { Job, Resume, Screen, User } from './types'
import './App.css'

function App() {
  const [user, setUser] = useState<User | null>(null)
  const [authMode, setAuthMode] = useState<'login' | 'register'>('login')
  const [screen, setScreen] = useState<Screen>('dashboard')
  const [showUpload, setShowUpload] = useState(false)
  const [jobs, setJobs] = useState<Job[]>(() => JSON.parse(localStorage.getItem('jdforge_jobs') ?? '[]'))
  const [job, setJob] = useState<Job | null>(() => JSON.parse(localStorage.getItem('jdforge_job') ?? 'null'))
  const [resume, setResume] = useState<Resume | null>(() => JSON.parse(localStorage.getItem('jdforge_resume') ?? 'null'))
  const [resumeGaps, setResumeGaps] = useState<Record<number, ResumeGapResponse>>(() => JSON.parse(localStorage.getItem('jdforge_resume_gaps') ?? '{}'))
  const [research, setResearch] = useState<ResearchResponse | null>(null)
  const [selectedGapJobId, setSelectedGapJobId] = useState<number | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    localStorage.setItem('jdforge_resume', JSON.stringify(resume))
  }, [resume])

  useEffect(() => {
    localStorage.setItem('jdforge_resume_gaps', JSON.stringify(resumeGaps))
  }, [resumeGaps])

  useEffect(() => {
    if (!localStorage.getItem('jdforge_token')) return
    api.me().then(setUser).catch(() => localStorage.removeItem('jdforge_token'))
    api.getMyResumes().then((result) => {
      if (result.items.length > 0) {
        const latest = result.items[0]
        setResume({ id: latest.id, filename: latest.filename ?? 'resume.pdf' })
      }
    }).catch(() => undefined)
  }, [])

  async function submitAuth(form: HTMLFormElement) {
    setBusy(true)
    setError('')
    const data = new FormData(form)
    try {
      if (authMode === 'register') {
        await api.register({ name: String(data.get('name')), email: String(data.get('email')), password: String(data.get('password')) })
      }
      const login = await api.login({ email: String(data.get('email')), password: String(data.get('password')) })
      localStorage.setItem('jdforge_token', login.access_token)
      setUser(await api.me())
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Authentication failed')
    } finally {
      setBusy(false)
    }
  }

  async function upload(file: File) {
    if (file.type !== 'application/pdf') {
      setError('Please choose a PDF file.')
      return
    }

    setBusy(true)
    setError('')

    try {
      const result = await api.upload(file)
      const nextJob = { id: result.id, analysis: result.analysis }
      const nextJobs = [nextJob, ...jobs.filter(item => item.id !== nextJob.id)]
      setJob(nextJob)
      setJobs(nextJobs)
      localStorage.setItem('jdforge_job', JSON.stringify(nextJob))
      localStorage.setItem('jdforge_jobs', JSON.stringify(nextJobs))
      setShowUpload(false)
      setScreen('analysis')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Upload failed')
    } finally {
      setBusy(false)
    }
  }

  async function uploadResume(file: File) {
    if (file.type !== 'application/pdf') {
      setError('Please choose a PDF file.')
      return
    }

    setBusy(true)
    setError('')

    try {
      const result = await api.uploadResume(file)
      const resumeMeta = { id: result.id, filename: result.filename ?? 'resume.pdf' }
      setResume(resumeMeta)
      if (job) {
        const gap = await api.analyzeResumeGap(resumeMeta.id, job.id)
        setResumeGaps(prev => ({ ...prev, [job.id]: gap }))
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Resume upload failed')
    } finally {
      setBusy(false)
    }
  }

  async function generateResearch(selectedJob: Job | null = job) {
    if (!selectedJob) return
    setJob(selectedJob)
    localStorage.setItem('jdforge_job', JSON.stringify(selectedJob))
    setBusy(true)
    setError('')

    try {
      setResearch(await api.generateResearch(selectedJob.id))
      setScreen('research')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Research generation failed')
    } finally {
      setBusy(false)
    }
  }

  async function analyzeResumeGap(selectedJob: Job | null = job) {
    if (!selectedJob) return
    if (!resume) {
      setError('Please upload a resume before running the gap analysis.')
      return
    }

    setJob(selectedJob)
    localStorage.setItem('jdforge_job', JSON.stringify(selectedJob))
    setBusy(true)
    setError('')

    try {
      const gap = await api.analyzeResumeGap(resume.id, selectedJob.id)
      setResumeGaps(prev => ({ ...prev, [selectedJob.id]: gap }))
      setScreen('analysis')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Resume gap analysis failed')
    } finally {
      setBusy(false)
    }
  }

  async function analyzeResumeGapInline(selectedJob: Job) {
    if (!resume) {
      setError('Please upload a resume before running the gap analysis.')
      return
    }

    setBusy(true)
    setError('')

    try {
      const gap = await api.analyzeResumeGap(resume.id, selectedJob.id)
      setResumeGaps(prev => ({ ...prev, [selectedJob.id]: gap }))
      setSelectedGapJobId(selectedJob.id)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Resume gap analysis failed')
    } finally {
      setBusy(false)
    }
  }

  function selectJob(selectedJob: Job) {
    setJob(selectedJob)
    setResearch(null)
    localStorage.setItem('jdforge_job', JSON.stringify(selectedJob))
    setScreen('analysis')
  }

  function signOut() {
    localStorage.removeItem('jdforge_token')
    localStorage.removeItem('jdforge_job')
    localStorage.removeItem('jdforge_jobs')
    localStorage.removeItem('jdforge_resume')
    localStorage.removeItem('jdforge_resume_gaps')
    setUser(null)
    setJob(null)
    setJobs([])
    setResume(null)
    setResumeGaps({})
    setResearch(null)
  }

  if (!user && localStorage.getItem('jdforge_token') === null) {
    return <AuthPage mode={authMode} setMode={setAuthMode} onSubmit={submitAuth} busy={busy} error={error} />
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark">J</span>
          <span>JDForge<span className="brand-accent">AI</span></span>
        </div>

        <div className="sidebar-label">Workspace</div>
        <button className={screen === 'dashboard' ? 'nav-item active' : 'nav-item'} onClick={() => setScreen('dashboard')}>
          <BookOpen size={17} /> Overview
        </button>

        <button className={screen === 'resume-analysis' ? 'nav-item active' : 'nav-item'} onClick={() => { setScreen('resume-analysis'); setSelectedGapJobId(null) }} style={{ marginBottom: '20px' }}>
          <FileText size={17} /> Resume analysis
        </button>

        {/* <div className="resume-panel-aside">
          <div className="sidebar-label">Resume coach</div>
          {resume ? (
            <div className="resume-mini"><FileText size={16} /><span>{resume.filename ?? 'Resume uploaded'}</span></div>
          ) : (
            <div className="resume-mini empty-state"><span>No resume yet</span></div>
          )}

          <label className="secondary mini-upload">
            {resume ? 'Replace resume' : 'Upload resume to analyze gap'}
            <input type="file" accept="application/pdf" hidden onChange={event => event.target.files?.[0] && uploadResume(event.target.files[0])} />
          </label>

          {job && (
            <button className="primary mini-upload" onClick={() => analyzeResumeGap(job)} disabled={!resume || busy}>
              {resume ? 'Analyze JD gap' : 'Upload resume to analyze gap'}
            </button>
          )}
        </div> */}

        <div className="sidebar-bottom">
          <div className="secure-note">
            <ShieldCheck size={16} />
            <span>Private workspace<br /><small>Your data stays yours</small></span>
          </div>
          <button className="nav-item" onClick={signOut}><LogOut size={17} /> Sign out</button>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <span className="eyebrow">Candidate workspace</span>
            <h1>{screen === 'dashboard' ? 'Your hiring workspace' : screen === 'analysis' ? 'JD analysis' : 'Interview intelligence'}</h1>
          </div>
          <div className="user-chip">
            <CircleUserRound size={18} />
            <span>{user?.name ?? 'Local user'}</span>
          </div>
        </header>

        {error && <div className="alert">{error}</div>}
        {busy && <div className="progress-line"><LoaderCircle className="spin" size={14} /> Working on it</div>}

        {screen === 'dashboard' && (
          <DashboardPage
            jobs={jobs}
            job={job}
            showUpload={showUpload}
            onUpload={upload}
            onNewUpload={() => setShowUpload(true)}
            onCloseUpload={() => setShowUpload(false)}
            onSelectJob={selectJob}
            onAnalysis={selectedJob => selectJob(selectedJob)}
            onResearch={generateResearch}
            onUploadResume={uploadResume}
            onAnalyzeResumeGap={analyzeResumeGap}
            resume={resume}
            resumeGap={job ? resumeGaps[job.id] : undefined}
            busy={busy}
          />
        )}

        {screen === 'analysis' && job && (
          <JobAnalysisPage
            job={job}
            onResearch={generateResearch}
            busy={busy}
          />
        )}

        {screen === 'research' && research && <ResearchPage report={research} onRefresh={generateResearch} busy={busy} />}

        {screen === 'resume-analysis' && (
          <ResumeAnalysisPage
            jobs={jobs}
            resume={resume}
            resumeGaps={resumeGaps}
            selectedGapJobId={selectedGapJobId}
            onUploadResume={uploadResume}
            onAnalyzeResumeGap={analyzeResumeGapInline}
            onViewAnalysis={setSelectedGapJobId}
            onBack={() => setSelectedGapJobId(null)}
            busy={busy}
          />
        )}
      </main>
    </div>
  )
}

export default App
