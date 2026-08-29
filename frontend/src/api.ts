const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000'

export type JdAnalysis = {
  company: string
  role: string
  experience: string | null
  location: string | null
  employment_type: string | null
  skills: string[]
  responsibilities: string[]
  qualifications: string[]
  preferred_qualifications: string[]
}

export type ResumeMeta = {
  id: number
  filename: string | null
  source_type: string | null
  created_at: string | null
}

export type ResumeGapAnalysis = {
  overall_match_score: number
  matched_skills: string[]
  missing_skills: string[]
  focus_areas: string[]
  improvement_suggestions: string[]
}

export type ResumeGapResponse = {
  message: string
  id: number | null
  job_id: number
  resume_id: number
  analysis: ResumeGapAnalysis
}

export type InterviewQuestion = {
  question: string
  question_type: string | null
  topic: string | null
}

export type InterviewExperience = {
  summary: string
  source_url: string
  candidate_context: string | null
}

export type CompensationInfo = {
  role: string | null
  location: string | null
  experience: string | null
  salary: string | null
  total_compensation: string | null
  source_url: string | null
}

export type ResearchSource = {
  title: string
  url: string
  content: string
  research_category: string
}

export type ResearchResult = {
  summary: string
  key_findings: string[]
  interview_rounds: string[]
  important_topics: string[]
  interview_questions: InterviewQuestion[]
  interview_experiences: InterviewExperience[]
  work_life_balance: string[]
  compensation: CompensationInfo[]
  sources: ResearchSource[]
}

export type JobUploadResponse = {
  message: string
  id: number
  filename: string | null
  content_type: string | null
  user_id: number
  analysis: JdAnalysis
}

export type ResearchResponse = {
  report_id: number | null
  job_id: number
  company_id: number
  role_id: number | null
  research: ResearchResult
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers)
  const token = localStorage.getItem('jdforge_token')
  if (token) headers.set('Authorization', `Bearer ${token}`)
  if (options.body && !(options.body instanceof FormData)) headers.set('Content-Type', 'application/json')

  const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers })
  if (!response.ok) {
    const detail = await response.json().catch(() => null)
    throw new Error(detail?.detail ?? `Request failed (${response.status})`)
  }
  return response.json() as Promise<T>
}

export const api = {
  register: (body: { name: string; email: string; password: string }) =>
    request<{ id: number; name: string; email: string }>('/auth/register', { method: 'POST', body: JSON.stringify(body) }),
  login: (body: { email: string; password: string }) =>
    request<{ access_token: string; token_type: string }>('/auth/login', { method: 'POST', body: JSON.stringify(body) }),
  me: () => request<{ id: number; name: string; email: string }>('/auth/me'),
  upload: (file: File) => {
    const form = new FormData()
    form.append('file', file)
    return request<JobUploadResponse>('/api/jobs/upload', { method: 'POST', body: form })
  },
  uploadResume: (file: File) => {
    const form = new FormData()
    form.append('file', file)
    return request<{ message: string; id: number; filename: string | null; content_type: string | null; user_id: number }>('/api/resumes/upload', { method: 'POST', body: form })
  },
  getMyResumes: () => request<{ items: ResumeMeta[] }>('/api/resumes/me'),
  analyzeResumeGap: (resumeId: number, jobId: number) =>
    request<ResumeGapResponse>(`/api/resumes/${resumeId}/jobs/${jobId}/analyze-gap`, { method: 'POST' }),
  getResumeGap: (resumeId: number, jobId: number) =>
    request<ResumeGapResponse>(`/api/resumes/${resumeId}/jobs/${jobId}/gap`),
  generateResearch: (jobId: number) =>
    request<ResearchResponse>(`/api/jobs/${jobId}/research/generate`, { method: 'POST' }),
  getResearch: (jobId: number) => request<ResearchResponse>(`/api/jobs/${jobId}/research`),
}
