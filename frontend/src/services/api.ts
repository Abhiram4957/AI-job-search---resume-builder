/**
 * Centralised API service layer — all calls proxied to backend via Vite.
 */
import { apiClient } from './apiClient';
import type {
  CandidateProfileRead,
  JobRead, JobSearchRequest, JobSearchResponse,
  JobAnalysisRead,
  ATSAnalysisRead,
  ResumeOptimizationRead,
  ResumeCriticReviewRead,
  GeneratedResumeRead,
  ApplicationRead, ApplicationCreate, ApplicationUpdate, ApplicationAnalytics,
  PlannerExecutionRead, PlannerRunRequest, PlannerRunResponse,
  DashboardSummary,
} from '@/types';

// ─── Dashboard ────────────────────────────────────────────────────────────────
export const dashboardService = {
  getSummary: (): Promise<DashboardSummary> =>
    apiClient.get('/api/v1/dashboard/summary'),
};

// ─── Candidates ───────────────────────────────────────────────────────────────
export const candidatesService = {
  listAll: (): Promise<CandidateProfileRead[]> =>
    apiClient.get('/api/v1/candidates'),
  getById: (id: string): Promise<CandidateProfileRead> =>
    apiClient.get(`/api/v1/candidate-profile/${id}`),
  uploadResume: (file: File, onProgress?: (pct: number) => void): Promise<CandidateProfileRead> => {
    const form = new FormData();
    form.append('resume', file);
    return apiClient.post('/api/v1/resumes/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (evt) => {
        if (onProgress && evt.total) {
          onProgress(Math.round((evt.loaded / evt.total) * 100));
        }
      },
    });
  },
};

// ─── Jobs ─────────────────────────────────────────────────────────────────────
export const jobsService = {
  listAll: (): Promise<JobRead[]> =>
    apiClient.get('/api/v1/jobs'),
  getById: (id: string): Promise<JobRead> =>
    apiClient.get(`/api/v1/jobs/${id}`),
  search: (payload: JobSearchRequest): Promise<JobSearchResponse> =>
    apiClient.post('/api/v1/jobs/search', payload),
};

// ─── Job Analysis ─────────────────────────────────────────────────────────────
export const jobAnalysisService = {
  analyze: (jobId: string): Promise<JobAnalysisRead> =>
    apiClient.post(`/api/v1/jobs/${jobId}/analyze`, {}),
  getByJobId: (jobId: string): Promise<JobAnalysisRead> =>
    apiClient.get(`/api/v1/jobs/${jobId}/analysis`),
};

// ─── ATS Analysis ─────────────────────────────────────────────────────────────
export const atsService = {
  run: (jobId: string, candidateId: string, force = false): Promise<ATSAnalysisRead> =>
    apiClient.post(`/api/v1/jobs/${jobId}/ats-analysis`, null, {
      params: { candidate_id: candidateId, force },
    }),
  getById: (analysisId: string): Promise<ATSAnalysisRead> =>
    apiClient.get(`/api/v1/ats-analysis/${analysisId}`),
};

// ─── Resume Optimization ──────────────────────────────────────────────────────
export const optimizationService = {
  run: (jobId: string, candidateId: string, force = false): Promise<ResumeOptimizationRead> =>
    apiClient.post(`/api/v1/jobs/${jobId}/optimize-resume`, null, {
      params: { candidate_id: candidateId, force },
    }),
  getById: (optimizationId: string): Promise<ResumeOptimizationRead> =>
    apiClient.get(`/api/v1/resume-optimizations/${optimizationId}`),
};

// ─── Resume Critic Review ─────────────────────────────────────────────────────
export const criticService = {
  run: (optimizationId: string, force = false): Promise<ResumeCriticReviewRead> =>
    apiClient.post(`/api/v1/resume-optimizations/${optimizationId}/review`, null, {
      params: { force },
    }),
  getById: (reviewId: string): Promise<ResumeCriticReviewRead> =>
    apiClient.get(`/api/v1/resume-reviews/${reviewId}`),
};

// ─── Generated Resumes ────────────────────────────────────────────────────────
export const generatorService = {
  generate: (optimizationId: string, template = 'modern', force = false): Promise<GeneratedResumeRead> =>
    apiClient.post(
      `/api/v1/resume-optimizations/${optimizationId}/generate`,
      { template },
      { params: { force } }
    ),
  getById: (generatedId: string): Promise<GeneratedResumeRead> =>
    apiClient.get(`/api/v1/generated-resumes/${generatedId}`),
  downloadDocxUrl: (generatedId: string): string =>
    `/api/v1/generated-resumes/${generatedId}/download/docx`,
  downloadPdfUrl: (generatedId: string): string =>
    `/api/v1/generated-resumes/${generatedId}/download/pdf`,
};

// ─── Applications ─────────────────────────────────────────────────────────────
export const applicationsService = {
  listAll: (): Promise<ApplicationRead[]> =>
    apiClient.get('/api/v1/applications'),
  getById: (id: string): Promise<ApplicationRead> =>
    apiClient.get(`/api/v1/applications/${id}`),
  getAnalytics: (): Promise<ApplicationAnalytics> =>
    apiClient.get('/api/v1/applications/analytics'),
  create: (payload: ApplicationCreate): Promise<ApplicationRead> =>
    apiClient.post('/api/v1/applications', payload),
  update: (id: string, payload: ApplicationUpdate): Promise<ApplicationRead> =>
    apiClient.patch(`/api/v1/applications/${id}`, payload),
  delete: (id: string): Promise<void> =>
    apiClient.delete(`/api/v1/applications/${id}`),
};

// ─── Planner ──────────────────────────────────────────────────────────────────
export const plannerService = {
  run: (payload: PlannerRunRequest): Promise<PlannerRunResponse> =>
    apiClient.post('/api/v1/planner/run', payload),
  listExecutions: (): Promise<PlannerExecutionRead[]> =>
    apiClient.get('/api/v1/planner/executions'),
  getExecution: (workflowId: string): Promise<PlannerExecutionRead> =>
    apiClient.get(`/api/v1/planner/executions/${workflowId}`),
};
