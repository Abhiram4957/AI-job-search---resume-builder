import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  dashboardService, candidatesService, jobsService, jobAnalysisService,
  atsService, optimizationService, criticService, generatorService,
  applicationsService, plannerService,
} from '@/services/api';
import type {
  ApplicationCreate, ApplicationUpdate, JobSearchRequest,
  PlannerRunRequest,
} from '@/types';

// ─── Query Keys ───────────────────────────────────────────────────────────────
export const QK = {
  dashboard: ['dashboard'] as const,
  candidates: ['candidates'] as const,
  candidate: (id: string) => ['candidate', id] as const,
  jobs: ['jobs'] as const,
  job: (id: string) => ['job', id] as const,
  jobAnalysis: (jobId: string) => ['jobAnalysis', jobId] as const,
  atsAnalysis: (id: string) => ['atsAnalysis', id] as const,
  optimization: (id: string) => ['optimization', id] as const,
  criticReview: (id: string) => ['criticReview', id] as const,
  generatedResume: (id: string) => ['generatedResume', id] as const,
  applications: ['applications'] as const,
  applicationAnalytics: ['applications', 'analytics'] as const,
  plannerExecutions: ['planner', 'executions'] as const,
  plannerExecution: (wfId: string) => ['planner', 'executions', wfId] as const,
};

// ─── Dashboard ────────────────────────────────────────────────────────────────
export const useDashboardSummary = () =>
  useQuery({ queryKey: QK.dashboard, queryFn: dashboardService.getSummary, staleTime: 30_000 });

// ─── Candidates ───────────────────────────────────────────────────────────────
export const useCandidates = () =>
  useQuery({ queryKey: QK.candidates, queryFn: candidatesService.listAll, staleTime: 60_000 });

export const useCandidate = (id: string) =>
  useQuery({ queryKey: QK.candidate(id), queryFn: () => candidatesService.getById(id), enabled: !!id });

export const useUploadResume = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ file, onProgress }: { file: File; onProgress?: (pct: number) => void }) =>
      candidatesService.uploadResume(file, onProgress),
    onSuccess: () => { qc.invalidateQueries({ queryKey: QK.candidates }); },
  });
};

// ─── Jobs ─────────────────────────────────────────────────────────────────────
export const useJobs = () =>
  useQuery({ queryKey: QK.jobs, queryFn: jobsService.listAll, staleTime: 60_000 });

export const useJob = (id: string) =>
  useQuery({ queryKey: QK.job(id), queryFn: () => jobsService.getById(id), enabled: !!id });

export const useSearchJobs = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: JobSearchRequest) => jobsService.search(payload),
    onSuccess: () => { qc.invalidateQueries({ queryKey: QK.jobs }); },
  });
};

// ─── Job Analysis ─────────────────────────────────────────────────────────────
export const useJobAnalysis = (jobId: string) =>
  useQuery({
    queryKey: QK.jobAnalysis(jobId),
    queryFn: () => jobAnalysisService.getByJobId(jobId),
    enabled: !!jobId,
    retry: 1,
  });

export const useAnalyzeJob = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (jobId: string) => jobAnalysisService.analyze(jobId),
    onSuccess: (data) => { qc.setQueryData(QK.jobAnalysis(data.job_id), data); },
  });
};

// ─── ATS Analysis ─────────────────────────────────────────────────────────────
export const useATSAnalysis = (analysisId: string) =>
  useQuery({
    queryKey: QK.atsAnalysis(analysisId),
    queryFn: () => atsService.getById(analysisId),
    enabled: !!analysisId,
  });

export const useRunATS = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ jobId, candidateId, force }: { jobId: string; candidateId: string; force?: boolean }) =>
      atsService.run(jobId, candidateId, force),
    onSuccess: (data) => { qc.setQueryData(QK.atsAnalysis(data.id), data); qc.invalidateQueries({ queryKey: QK.dashboard }); },
  });
};

// ─── Resume Optimization ──────────────────────────────────────────────────────
export const useOptimization = (optimizationId: string) =>
  useQuery({
    queryKey: QK.optimization(optimizationId),
    queryFn: () => optimizationService.getById(optimizationId),
    enabled: !!optimizationId,
  });

export const useRunOptimization = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ jobId, candidateId, force }: { jobId: string; candidateId: string; force?: boolean }) =>
      optimizationService.run(jobId, candidateId, force),
    onSuccess: (data) => { qc.setQueryData(QK.optimization(data.id), data); qc.invalidateQueries({ queryKey: QK.dashboard }); },
  });
};

// ─── Resume Critic ────────────────────────────────────────────────────────────
export const useCriticReview = (reviewId: string) =>
  useQuery({
    queryKey: QK.criticReview(reviewId),
    queryFn: () => criticService.getById(reviewId),
    enabled: !!reviewId,
  });

export const useRunCriticReview = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ optimizationId, force }: { optimizationId: string; force?: boolean }) =>
      criticService.run(optimizationId, force),
    onSuccess: (data) => { qc.setQueryData(QK.criticReview(data.id), data); },
  });
};

// ─── Generated Resumes ────────────────────────────────────────────────────────
export const useGeneratedResume = (generatedId: string) =>
  useQuery({
    queryKey: QK.generatedResume(generatedId),
    queryFn: () => generatorService.getById(generatedId),
    enabled: !!generatedId,
  });

export const useGenerateResume = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ optimizationId, template, force }: { optimizationId: string; template?: string; force?: boolean }) =>
      generatorService.generate(optimizationId, template, force),
    onSuccess: (data) => { qc.setQueryData(QK.generatedResume(data.id), data); qc.invalidateQueries({ queryKey: QK.dashboard }); },
  });
};

// ─── Applications ─────────────────────────────────────────────────────────────
export const useApplications = () =>
  useQuery({ queryKey: QK.applications, queryFn: applicationsService.listAll, staleTime: 30_000 });

export const useApplicationAnalytics = () =>
  useQuery({ queryKey: QK.applicationAnalytics, queryFn: applicationsService.getAnalytics, staleTime: 30_000 });

export const useCreateApplication = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: ApplicationCreate) => applicationsService.create(payload),
    onSuccess: () => { qc.invalidateQueries({ queryKey: QK.applications }); qc.invalidateQueries({ queryKey: QK.applicationAnalytics }); },
  });
};

export const useUpdateApplication = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, payload }: { id: string; payload: ApplicationUpdate }) => applicationsService.update(id, payload),
    onSuccess: () => { qc.invalidateQueries({ queryKey: QK.applications }); qc.invalidateQueries({ queryKey: QK.applicationAnalytics }); },
  });
};

export const useDeleteApplication = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => applicationsService.delete(id),
    onSuccess: () => { qc.invalidateQueries({ queryKey: QK.applications }); qc.invalidateQueries({ queryKey: QK.applicationAnalytics }); },
  });
};

// ─── Planner ──────────────────────────────────────────────────────────────────
export const usePlannerExecutions = () =>
  useQuery({ queryKey: QK.plannerExecutions, queryFn: plannerService.listExecutions, staleTime: 30_000 });

export const usePlannerExecution = (workflowId: string) =>
  useQuery({
    queryKey: QK.plannerExecution(workflowId),
    queryFn: () => plannerService.getExecution(workflowId),
    enabled: !!workflowId,
  });

export const useRunPlanner = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: PlannerRunRequest) => plannerService.run(payload),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: QK.plannerExecutions });
      qc.invalidateQueries({ queryKey: QK.dashboard });
      qc.invalidateQueries({ queryKey: QK.applications });
    },
  });
};
