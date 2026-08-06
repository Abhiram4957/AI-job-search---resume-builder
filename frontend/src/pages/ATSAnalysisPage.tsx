import React, { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  Bot, Code, Cpu, ListChecks, BookOpen, Briefcase,
  GraduationCap, MonitorSmartphone, DollarSign, Tag,
} from 'lucide-react';
import { toast } from 'sonner';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { Skeleton } from '@/components/ui/Skeleton';
import { EmptyState } from '@/components/ui/EmptyState';
import { useJobAnalysis, useAnalyzeJob, useJobs } from '@/hooks/useApi';

function TagSection({ title, icon, items, variant = 'neutral' }: {
  title: string; icon: React.ReactNode; items: string[]; variant?: 'neutral' | 'purple' | 'success' | 'info';
}) {
  if (!items.length) return null;
  return (
    <Card className="p-4 space-y-3">
      <div className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-slate-100 border-b border-slate-100 dark:border-slate-800 pb-2">
        <span className="text-indigo-500">{icon}</span>{title}
      </div>
      <div className="flex flex-wrap gap-2">
        {items.map((item, i) => <Badge key={i} variant={variant} size="sm">{item}</Badge>)}
      </div>
    </Card>
  );
}

function InfoRow({ label, value }: { label: string; value: string | null | undefined }) {
  if (!value) return null;
  return (
    <div className="flex items-start gap-2 text-xs">
      <span className="text-slate-500 min-w-[130px] shrink-0">{label}</span>
      <span className="text-slate-900 dark:text-slate-100 font-medium">{value}</span>
    </div>
  );
}

export const ATSAnalysisPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const jobIdFromQuery = searchParams.get('job_id') ?? '';
  const [selectedJobId, setSelectedJobId] = useState(jobIdFromQuery);

  const { data: jobs } = useJobs();
  const activeJobId = selectedJobId || jobs?.[0]?.id || '';

  const { data: analysis, isLoading, isError, refetch } = useJobAnalysis(activeJobId);
  const { mutate: analyzeJob, isPending: analyzing } = useAnalyzeJob();

  const handleAnalyze = () => {
    if (!activeJobId) return;
    analyzeJob(activeJobId, {
      onSuccess: () => { toast.success('Job analyzed!'); refetch(); },
      onError: (err: unknown) => toast.error((err as { message?: string })?.message ?? 'Analysis failed.'),
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 dark:text-white">Job Description Analysis</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">AI-extracted requirements and keywords from the job listing</p>
        </div>
        <div className="flex items-center gap-2">
          {(jobs?.length ?? 0) > 0 && (
            <select
              className="text-sm border border-slate-200 dark:border-slate-700 rounded-xl px-3 py-2 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100"
              value={activeJobId}
              onChange={e => setSelectedJobId(e.target.value)}
            >
              {jobs!.map(j => (
                <option key={j.id} value={j.id}>{j.title} — {j.company}</option>
              ))}
            </select>
          )}
          <Button variant="ai" leftIcon={<Bot className="w-4 h-4" />} isLoading={analyzing} onClick={handleAnalyze}>
            {analysis ? 'Re-Analyze' : 'Analyze JD'}
          </Button>
        </div>
      </div>

      {isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <Card key={i} className="p-4 space-y-2">
              <Skeleton className="h-4 w-32" />
              <Skeleton className="h-3 w-full" />
              <Skeleton className="h-3 w-3/4" />
            </Card>
          ))}
        </div>
      ) : isError || !analysis ? (
        <EmptyState
          title="No JD Analysis Found"
          description="Select a job and click Analyze JD to extract structured requirements."
          actionLabel="Analyze JD"
          onAction={handleAnalyze}
          icon={<Bot className="w-10 h-10 text-indigo-400" />}
        />
      ) : (
        <div className="space-y-4">
          {/* Overview card */}
          <Card className="p-5 space-y-3">
            <CardHeader className="p-0">
              <CardTitle>{analysis.job_title ?? 'Job Analysis'}</CardTitle>
              <CardDescription>{analysis.company} · {analysis.industry}</CardDescription>
            </CardHeader>
            <CardContent className="p-0">
              <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">{analysis.summary}</p>
              <div className="mt-3 grid grid-cols-2 md:grid-cols-4 gap-3">
                {[
                  { label: 'Employment Type', value: analysis.employment_type, icon: <Briefcase className="w-3.5 h-3.5" /> },
                  { label: 'Experience', value: analysis.experience_required, icon: <BookOpen className="w-3.5 h-3.5" /> },
                  { label: 'Work Mode', value: analysis.work_mode, icon: <MonitorSmartphone className="w-3.5 h-3.5" /> },
                  { label: 'Seniority', value: analysis.seniority_level, icon: <GraduationCap className="w-3.5 h-3.5" /> },
                  { label: 'Education', value: analysis.education_required, icon: <GraduationCap className="w-3.5 h-3.5" /> },
                  { label: 'Salary', value: analysis.salary, icon: <DollarSign className="w-3.5 h-3.5" /> },
                ].map((row) => row.value && (
                  <div key={row.label} className="bg-slate-50 dark:bg-slate-900 rounded-xl p-3 space-y-1">
                    <div className="flex items-center gap-1 text-slate-500 text-[10px]">{row.icon}{row.label}</div>
                    <div className="text-xs font-semibold text-slate-900 dark:text-slate-100">{row.value}</div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <TagSection title="Required Skills" icon={<Code className="w-4 h-4" />} items={analysis.required_skills} variant="purple" />
            <TagSection title="Preferred Skills" icon={<Code className="w-4 h-4" />} items={analysis.preferred_skills} variant="info" />
            <TagSection title="Technologies" icon={<Cpu className="w-4 h-4" />} items={analysis.technologies} variant="success" />
            <TagSection title="Keywords" icon={<Tag className="w-4 h-4" />} items={analysis.keywords} />
            <TagSection title="Soft Skills" icon={<BookOpen className="w-4 h-4" />} items={analysis.soft_skills} />
          </div>

          {analysis.responsibilities.length > 0 && (
            <Card className="p-4 space-y-3">
              <div className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-slate-100 border-b border-slate-100 dark:border-slate-800 pb-2">
                <ListChecks className="w-4 h-4 text-indigo-500" /> Responsibilities
              </div>
              <ul className="space-y-2">
                {analysis.responsibilities.map((r, i) => (
                  <li key={i} className="flex items-start gap-2 text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
                    <span className="text-indigo-400 mt-0.5">›</span>{r}
                  </li>
                ))}
              </ul>
            </Card>
          )}
        </div>
      )}
    </div>
  );
};
