import { LoaderCircle, Search } from 'lucide-react'
import type { Job } from '../types'

export function JobAnalysisPage({
  job,
  onResearch,
  busy,
}: {
  job: Job
  onResearch: () => void
  busy: boolean
}) {
  const analysis = job.analysis

  return (
    <section className="content-stack">
      <div className="analysis-layout">
        <div className="detail-column">
          <div className="report-hero">
            <div>
              <span className="eyebrow">Role dossier · Job #{job.id}</span>
              <h2>{analysis.role}</h2>
              <p>{analysis.company} {analysis.location && `· ${analysis.location}`} {analysis.experience && `· ${analysis.experience}`}</p>
            </div>
            <button className="primary" onClick={onResearch} disabled={busy}>
              {busy ? <LoaderCircle className="spin" size={17} /> : <Search size={17} />} Generate research
            </button>
          </div>

          <div className="metric-grid">
            <Metric label="Company" value={analysis.company} />
            <Metric label="Experience" value={analysis.experience ?? 'Not specified'} />
            <Metric label="Location" value={analysis.location ?? 'Not specified'} />
            <Metric label="Employment" value={analysis.employment_type ?? 'Not specified'} />
          </div>

          <InfoSection title="Skills" items={analysis.skills} />
          <InfoSection title="Responsibilities" items={analysis.responsibilities} numbered />
          <InfoSection title="Qualifications" items={analysis.qualifications} />
          <InfoSection title="Preferred qualifications" items={analysis.preferred_qualifications} />
        </div>
      </div>
    </section>
  )
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="metric">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  )
}

function InfoSection({ title, items, numbered = false }: { title: string; items: string[]; numbered?: boolean }) {
  return (
    <div className="info-section">
      <div className="section-heading small">
        <h3>{title}</h3>
        <span>{items.length} items</span>
      </div>
      {items.length ? (
        <div className={numbered ? 'number-list' : 'tag-row'}>
          {items.map((item, index) =>
            numbered ? (
              <div className="number-item" key={item}>
                <b>{String(index + 1).padStart(2, '0')}</b>
                <span>{item}</span>
              </div>
            ) : (
              <span className="tag large" key={item}>
                {item}
              </span>
            )
          )}
        </div>
      ) : (
        <p className="empty">No information extracted.</p>
      )}
    </div>
  )
}
