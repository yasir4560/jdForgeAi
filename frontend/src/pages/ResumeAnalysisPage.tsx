import { ArrowLeft, ArrowRight, CheckCircle2, FileUp, LoaderCircle, Sparkles, UploadCloud } from 'lucide-react'
import type { Job, Resume, ResumeGapResult } from '../types'

export function ResumeAnalysisPage({
  jobs,
  resume,
  resumeGaps,
  selectedGapJobId,
  onUploadResume,
  onAnalyzeResumeGap,
  onViewAnalysis,
  onBack,
  busy,
}: {
  jobs: Job[]
  resume: Resume | null
  resumeGaps: Record<number, ResumeGapResult>
  selectedGapJobId: number | null
  onUploadResume: (file: File) => void
  onAnalyzeResumeGap: (job: Job) => void
  onViewAnalysis: (jobId: number) => void
  onBack: () => void
  busy: boolean
}) {
  const selectedJob = selectedGapJobId ? jobs.find(j => j.id === selectedGapJobId) : null
  const selectedGap = selectedGapJobId ? resumeGaps[selectedGapJobId] : null

  // View analysis results for selected job
  if (selectedJob && selectedGap) {
    return (
      <section className="content-stack">
        <div className="analysis-layout">
          <div className="detail-column">
            <div className="report-hero">
              <div>
                <span className="eyebrow">Resume vs JD · Job #{selectedJob.id}</span>
                <h2>{selectedJob.analysis.role}</h2>
                <p>{selectedJob.analysis.company} {selectedJob.analysis.location && `· ${selectedJob.analysis.location}`}</p>
              </div>
              <button className="secondary" onClick={onBack} style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                <ArrowLeft size={16} /> Back to jobs
              </button>
            </div>

            <ResumeGapDetail result={selectedGap} />
          </div>
        </div>
      </section>
    )
  }

  // No resume uploaded: show upload & benefits
  if (!resume) {
    return (
      <section className="dashboard">
        <div className="hero-band">
          <div>
            <span className="eyebrow">Smart career companion</span>
            <h2>Analyze your <br /><em>fit.</em></h2>
            <p>Compare your resume with job descriptions to understand your strengths and areas to improve.</p>
          </div>
          <div className="hero-stamp">
            <Sparkles size={18} />
            <span>Resume<br />analysis</span>
          </div>
        </div>

        <div className="section-heading">
          <div>
            <span className="eyebrow">Get started</span>
            <h2>Upload your resume</h2>
          </div>
        </div>

        <div className="resume-upload-wrapper">
          <div className="resume-upload-card">
            <div className="upload-icon-lg"><UploadCloud size={40} /></div>
            <h3>Drop your resume here</h3>
            <p>PDF only, up to 10MB</p>
            <label className="primary upload-button-lg">
              <FileUp size={18} /> Choose PDF
              <input type="file" accept="application/pdf" hidden onChange={event => event.target.files?.[0] && onUploadResume(event.target.files[0])} />
            </label>
          </div>

          <div className="resume-benefits-grid">
            <div className="resume-benefit-card">
              <div className="resume-benefit-icon">📊</div>
              <h4>Match Score</h4>
              <p>See exactly how well your resume aligns with the job</p>
            </div>
            <div className="resume-benefit-card">
              <div className="resume-benefit-icon">🎯</div>
              <h4>Missing Skills</h4>
              <p>Identify critical skills you need to develop or highlight</p>
            </div>
            <div className="resume-benefit-card">
              <div className="resume-benefit-icon">💡</div>
              <h4>Weak Areas</h4>
              <p>Get focused guidance on gaps and improvement areas</p>
            </div>
            <div className="resume-benefit-card">
              <div className="resume-benefit-icon">✨</div>
              <h4>Actionable Insights</h4>
              <p>Learn what keywords and experiences to add to your resume</p>
            </div>
          </div>
        </div>
      </section>
    )
  }

  // Resume uploaded: show job cards for analysis
  return (
    <section className="dashboard">
      <div className="hero-band">
        <div>
          <span className="eyebrow">Ready to analyze</span>
          <h2>Compare your <br /><em>resume.</em></h2>
          <p>Select any job below to see how your resume matches the role requirements.</p>
        </div>
        <div className="hero-stamp">
          <CheckCircle2 size={18} />
          <span>Resume<br />ready</span>
        </div>
      </div>

      <div className="section-heading">
        <div>
          <span className="eyebrow">Your resume</span>
          <h2>{resume.filename || 'Resume.pdf'}</h2>
        </div>
        <label className="secondary">
          <FileUp size={16} /> Replace
          <input type="file" accept="application/pdf" hidden onChange={event => event.target.files?.[0] && onUploadResume(event.target.files[0])} />
        </label>
      </div>

      <div className="section-heading" style={{ marginTop: '45px' }}>
        <div>
          <span className="eyebrow">Uploaded jobs</span>
          <h2>Select & analyze</h2>
        </div>
      </div>

      {jobs.length === 0 ? (
        <div className="empty-state-card">
          <Sparkles size={28} />
          <h3>No jobs yet</h3>
          <p>Upload a job description from the Overview tab to get started with resume analysis.</p>
        </div>
      ) : (
        <div className="job-list">
          {jobs.map(item => {
            const gap = resumeGaps[item.id]
            return (
              <div className={`job-card ${gap ? 'has-analysis' : ''}`} key={item.id}>
                <div className="job-icon">
                  {gap ? <CheckCircle2 size={22} /> : <Sparkles size={22} />}
                </div>

                <div className="job-main">
                  <span className="card-kicker">Job #{item.id}</span>
                  <h3>{item.analysis.role}</h3>
                  <p>{item.analysis.company} {item.analysis.location ? `· ${item.analysis.location}` : ''}</p>
                  <div className="tag-row">
                    {item.analysis.skills.slice(0, 5).map(skill => <span className="tag" key={skill}>{skill}</span>)}
                  </div>
                </div>

                <div className="job-actions">
                  {gap ? (
                    <>
                      <div className="match-badge">
                        <strong>{gap.analysis.overall_match_score}%</strong>
                        <span>match</span>
                      </div>
                      <button className="primary" onClick={() => onViewAnalysis(item.id)}>
                        View analysis <ArrowRight size={16} />
                      </button>
                    </>
                  ) : (
                    <button className="primary" onClick={() => onAnalyzeResumeGap(item)} disabled={busy}>
                      {busy ? <LoaderCircle className="spin" size={16} /> : <Sparkles size={16} />} Analyze gap
                    </button>
                  )}
                </div>
              </div>
            )
          })}
        </div>
      )}
    </section>
  )
}

function ResumeGapDetail({ result }: { result: ResumeGapResult }) {
  const analysis = result.analysis
  return (
    <div className="resume-gap-result">
      <div className="match-score-large">
        <div className="score-number">{analysis.overall_match_score}%</div>
        <div className="score-label">Overall Match</div>
        <div className="score-bar">
          <div className="score-fill" style={{ width: `${analysis.overall_match_score}%` }}></div>
        </div>
      </div>

      <div className="gap-sections">
        <GapSection 
          title="Matched Skills" 
          icon="✅"
          items={analysis.matched_skills}
          isEmpty={analysis.matched_skills.length === 0}
          emptyText="No matched skills identified"
        />
        
        <GapSection 
          title="Missing Skills" 
          icon="❌"
          items={analysis.missing_skills}
          isEmpty={analysis.missing_skills.length === 0}
          emptyText="No missing skills identified"
          highlight
        />
        
        <GapSection 
          title="Focus Areas" 
          icon="🎯"
          items={analysis.focus_areas}
          isEmpty={analysis.focus_areas.length === 0}
          emptyText="No focus areas identified"
        />
        
        <GapSection 
          title="Improvement Suggestions" 
          icon="💡"
          items={analysis.improvement_suggestions}
          isEmpty={analysis.improvement_suggestions.length === 0}
          emptyText="No suggestions at this time"
        />
      </div>
    </div>
  )
}

function GapSection({ title, icon, items, isEmpty, emptyText, highlight }: { title: string; icon: string; items: string[]; isEmpty: boolean; emptyText: string; highlight?: boolean }) {
  return (
    <div className={`gap-section ${highlight ? 'highlight' : ''}`}>
      <h4><span className="gap-icon">{icon}</span> {title}</h4>
      {isEmpty ? (
        <p className="empty-section">{emptyText}</p>
      ) : (
        <ul className="gap-list">
          {items.map((item, idx) => <li key={idx}>{item}</li>)}
        </ul>
      )}
    </div>
  )
}
