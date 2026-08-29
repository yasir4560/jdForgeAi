import { useState } from 'react'
import { ArrowRight, FileUp, FlaskConical, LoaderCircle, Search, Sparkles, UploadCloud, X } from 'lucide-react'
import type { Job, Resume, ResumeGapResult } from '../types'

export function DashboardPage({
  jobs,
  job,
  showUpload,
  onUpload,
  onNewUpload,
  onCloseUpload,
  onSelectJob,
  onAnalysis,
  onResearch,
  onUploadResume,
  onAnalyzeResumeGap,
  resume,
  resumeGap,
  busy,
}: {
  jobs: Job[]
  job: Job | null
  showUpload: boolean
  onUpload: (file: File) => void
  onNewUpload: () => void
  onCloseUpload: () => void
  onSelectJob: (job: Job) => void
  onAnalysis: (job: Job) => void
  onResearch: (job: Job) => void
  onUploadResume: (file: File) => void
  onAnalyzeResumeGap: (job: Job) => void
  resume: Resume | null
  resumeGap: ResumeGapResult | undefined
  busy: boolean
}) {
  return <section className="dashboard"><div className="hero-band"><div><span className="eyebrow">The signal finder</span><h2>Prepare with more<br /><em>clarity.</em></h2><p>Upload a JD and build a focused, evidence-backed interview brief in minutes.</p></div><div className="hero-stamp"><Sparkles size={18} /><span>Current<br />research</span></div></div><div className="section-heading"><div><span className="eyebrow">Your workspace</span><h2>Uploaded JDs</h2></div><button className="icon-action" onClick={onNewUpload} title="Upload another JD" aria-label="Upload another JD"><FileUp size={19} /></button></div>{jobs.length === 0 && <Upload onUpload={onUpload} busy={busy} />}{jobs.length > 0 && <div className="job-list">{jobs.map(item => <div className={`job-card ${item.id === job?.id ? 'selected' : ''}`} key={item.id} onClick={() => onSelectJob(item)}><div className="job-icon"><FlaskConical size={22} /></div><div className="job-main"><span className="card-kicker">Job #{item.id} {item.id === job?.id && '· Selected'}</span><h3>{item.analysis.role}</h3><p>{item.analysis.company} {item.analysis.location ? `· ${item.analysis.location}` : ''}</p><div className="tag-row">{item.analysis.skills.slice(0, 5).map(skill => <span className="tag" key={skill}>{skill}</span>)}</div></div><div className="job-actions"><button className="secondary" onClick={event => { event.stopPropagation(); onAnalysis(item) }}>View analysis <ArrowRight size={16} /></button><button className="primary" onClick={event => { event.stopPropagation(); onResearch(item) }} disabled={busy}>{busy ? <LoaderCircle className="spin" size={16} /> : <Search size={16} />} Research role</button>{resume ? <button className="secondary" onClick={event => { event.stopPropagation(); onAnalyzeResumeGap(item) }} disabled={busy}>{busy ? <LoaderCircle className="spin" size={16} /> : <FileUp size={16} />} Analyze JD gap</button> : <label className="secondary upload-inline">Upload resume to analyze gap<input type="file" accept="application/pdf" hidden onChange={event => event.target.files?.[0] && onUploadResume(event.target.files[0])} /></label>}</div>{resumeGap && item.id === job?.id && <div className="job-gap-inline"><strong>{resumeGap.analysis.overall_match_score}%</strong><span>match</span></div>}</div>)}</div>}{showUpload && <div className="modal-backdrop" onMouseDown={event => event.target === event.currentTarget && onCloseUpload()}><div className="upload-modal"><div className="modal-header"><div><span className="eyebrow">Add to workspace</span><h3>Upload another JD</h3></div><button className="icon-action" onClick={onCloseUpload} title="Close" aria-label="Close"><X size={19} /></button></div><Upload onUpload={onUpload} busy={busy} /></div></div>}</section>
}

function Upload({ onUpload, busy }: { onUpload: (file: File) => void; busy: boolean }) { const [drag, setDrag] = useState(false); return <div className={`upload-zone ${drag ? 'dragging' : ''}`} onDragOver={event => { event.preventDefault(); setDrag(true) }} onDragLeave={() => setDrag(false)} onDrop={event => { event.preventDefault(); setDrag(false); const file = event.dataTransfer.files[0]; if (file) onUpload(file) }}><div className="upload-icon"><UploadCloud size={26} /></div><h3>Drop your JD here</h3><p>PDF only, up to 10MB</p><label className="primary upload-button">{busy ? <LoaderCircle className="spin" size={17} /> : <FileUp size={17} />} Choose PDF<input type="file" accept="application/pdf" hidden onChange={event => event.target.files?.[0] && onUpload(event.target.files[0])} /></label></div> }
