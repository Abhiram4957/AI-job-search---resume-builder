// ─── UI Types ─────────────────────────────────────────────────────────────────
export type StatusType = 'idle' | 'loading' | 'success' | 'error';
export type ThemeMode = 'light' | 'dark' | 'system';

export interface ApiResponse<T> {
  data: T;
  message?: string;
  status: number;
  success: boolean;
}

// ─── Candidate Profile ────────────────────────────────────────────────────────
export interface CandidateProfileRead {
  id: string;
  full_name: string;
  email: string | null;
  phone: string | null;
  location: string | null;
  primary_role?: string | null;
  resume_file_path: string | null;
  raw_resume_text: string | null;
  education: string[];
  skills: string[];
  experience: string[];
  projects: string[];
  certifications: string[];
  achievements: string[];
  links: string[];
  created_at: string;
  updated_at: string;
}

// ─── Jobs ─────────────────────────────────────────────────────────────────────
export interface JobRead {
  id: string;
  title: string;
  company: string;
  location: string | null;
  source: string | null;
  apply_url: string;
  description: string | null;
  created_at: string;
}

export interface JobSearchRequest {
  keywords: string;
  location: string;
  max_jobs?: number;
}

export interface JobSearchResponse {
  jobs_found: number;
  new_jobs: number;
  duplicates: number;
}

// ─── Job Analysis ─────────────────────────────────────────────────────────────
export interface JobAnalysisRead {
  id: string;
  job_id: string;
  job_title: string | null;
  company: string | null;
  industry: string | null;
  employment_type: string | null;
  experience_required: string | null;
  education_required: string | null;
  required_skills: string[];
  preferred_skills: string[];
  responsibilities: string[];
  technologies: string[];
  soft_skills: string[];
  keywords: string[];
  seniority_level: string | null;
  work_mode: string | null;
  salary: string | null;
  summary: string;
  created_at: string;
  updated_at: string;
}

// ─── ATS Analysis ─────────────────────────────────────────────────────────────
export interface ATSAnalysisRead {
  id: string;
  candidate_profile_id: string;
  job_analysis_id: string;
  overall_score: number;
  skill_match: number;
  keyword_match: number;
  education_match: number;
  experience_match: number;
  matching_skills: string[];
  missing_skills: string[];
  missing_technologies: string[];
  strengths: string[];
  weaknesses: string[];
  suggestions: string[];
  created_at: string;
}

// ─── Resume Optimization ──────────────────────────────────────────────────────
export interface ResumeOptimizationRead {
  id: string;
  candidate_profile_id: string;
  job_id: string;
  ats_analysis_id: string;
  optimized_summary: string;
  optimized_skills: string[];
  optimized_projects: string[];
  optimized_experience: string[];
  optimized_certifications: string[];
  keyword_plan: string[];
  optimization_notes: string[];
  created_at: string;
  updated_at: string;
}

// ─── Resume Critic Review ─────────────────────────────────────────────────────
export interface ResumeCriticReviewRead {
  id: string;
  resume_optimization_id: string;
  overall_status: string;
  ats_score: number;
  grammar_score: number;
  readability_score: number;
  keyword_score: number;
  hallucination_score: number;
  missing_keywords: string[];
  missing_skills: string[];
  critic_comments: string[];
  revision_requests: string[];
  created_at: string;
}

// ─── Generated Resume ─────────────────────────────────────────────────────────
export interface GeneratedResumeRead {
  id: string;
  resume_optimization_id: string;
  review_id: string;
  docx_path: string;
  pdf_path: string;
  template_name: string;
  created_at: string;
}

// ─── Applications ─────────────────────────────────────────────────────────────
export type ApplicationStatus =
  | 'Saved' | 'Applied' | 'Viewed' | 'Shortlisted'
  | 'Interview Scheduled' | 'Rejected' | 'Offer Received' | 'Accepted' | 'Withdrawn';

export interface ApplicationRead {
  id: string;
  candidate_id: string;
  job_id: string;
  generated_resume_id: string | null;
  ats_analysis_id: string | null;
  resume_optimization_id: string | null;
  resume_review_id: string | null;
  application_date: string | null;
  application_status: ApplicationStatus;
  resume_version: string | null;
  notes: string | null;
  recruiter_name: string | null;
  recruiter_email: string | null;
  interview_date: string | null;
  follow_up_date: string | null;
  rejection_reason: string | null;
  created_at: string;
  updated_at: string;
}

export interface ApplicationCreate {
  candidate_id: string;
  job_id: string;
  generated_resume_id?: string | null;
  ats_analysis_id?: string | null;
  resume_optimization_id?: string | null;
  resume_review_id?: string | null;
  application_date?: string | null;
  application_status?: ApplicationStatus;
  resume_version?: string | null;
  notes?: string | null;
  recruiter_name?: string | null;
  recruiter_email?: string | null;
  interview_date?: string | null;
  follow_up_date?: string | null;
  rejection_reason?: string | null;
}

export interface ApplicationUpdate {
  application_status?: ApplicationStatus;
  notes?: string | null;
  recruiter_name?: string | null;
  recruiter_email?: string | null;
  interview_date?: string | null;
  follow_up_date?: string | null;
  rejection_reason?: string | null;
  generated_resume_id?: string | null;
  ats_analysis_id?: string | null;
}

export interface ApplicationAnalytics {
  total: number;
  applied: number;
  shortlisted: number;
  interviews: number;
  offers: number;
  rejected: number;
  acceptance_rate: number;
  interview_rate: number;
}

// ─── Planner ──────────────────────────────────────────────────────────────────
export interface PlannerStepExecutionRead {
  node: string;
  status: string;
  started_at: string;
  completed_at: string | null;
  duration_ms: number;
  retry_count: number;
  error_message: string | null;
}

export interface PlannerExecutionRead {
  workflow_id: string;
  candidate_id: string;
  job_id: string;
  status: string;
  started_at: string;
  completed_at: string | null;
  duration_ms: number | null;
  generated_resume_id: string | null;
  application_id: string | null;
  error_message: string | null;
  steps: PlannerStepExecutionRead[];
}

export interface PlannerRunRequest {
  candidate_id: string;
  job_id: string;
  create_application?: boolean;
  application_status?: ApplicationStatus;
  application_notes?: string | null;
}

export interface PlannerRunResponse {
  status: 'SUCCESS' | 'REVISION_REQUIRED' | 'FAILED';
  workflow_id: string;
  generated_resume_id: string | null;
  review_id: string | null;
  application_id: string | null;
  steps: Array<{ node: string; status: string; duration_ms: number; error_message: string | null }>;
  errors: string[];
}

// ─── Dashboard ────────────────────────────────────────────────────────────────
export interface DashboardCards {
  total_candidates: number;
  total_jobs: number;
  generated_resumes: number;
  applications: number;
  planner_executions: number;
}

export interface StatusCount { status: string; count: number; }
export interface DateCount { date: string; count: number; }
export interface AtsScoreRange { range: string; count: number; }

export interface DashboardCharts {
  applications_by_status: StatusCount[];
  applications_over_time: DateCount[];
  planner_status: StatusCount[];
  ats_score_distribution: AtsScoreRange[];
}

export interface RecentCandidate {
  id: string;
  full_name: string;
  email: string;
  primary_role: string | null;
  created_at: string | null;
}

export interface RecentJob {
  id: string;
  title: string;
  company: string;
  location: string;
  source: string;
  created_at: string | null;
}

export interface RecentPlannerExecution {
  workflow_id: string;
  candidate_id: string;
  job_id: string;
  status: string;
  started_at: string | null;
}

export interface RecentGeneratedResume {
  id: string;
  template_name: string;
  docx_path: string;
  pdf_path: string;
  created_at: string | null;
}

export interface DashboardRecentActivity {
  candidates: RecentCandidate[];
  jobs: RecentJob[];
  planner_executions: RecentPlannerExecution[];
  generated_resumes: RecentGeneratedResume[];
}

export interface DashboardSummary {
  cards: DashboardCards;
  charts: DashboardCharts;
  recent_activity: DashboardRecentActivity;
}

// ─── Settings (local) ─────────────────────────────────────────────────────────
export interface AppSettings {
  backendUrl: string;
  llmProvider: string;
  llmModel: string;
  theme: ThemeMode;
}
