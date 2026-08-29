import type { JdAnalysis } from './api'

export type User = { id: number; name: string; email: string }
export type Job = { id: number; analysis: JdAnalysis }
export type Resume = { id: number; filename: string | null }
export type ResumeGapAnalysis = {
  overall_match_score: number
  matched_skills: string[]
  missing_skills: string[]
  focus_areas: string[]
  improvement_suggestions: string[]
}
export type ResumeGapResult = {
  message: string
  id: number | null
  job_id: number
  resume_id: number
  analysis: ResumeGapAnalysis
}
export type Screen = 'dashboard' | 'analysis' | 'research' | 'resume-analysis'
