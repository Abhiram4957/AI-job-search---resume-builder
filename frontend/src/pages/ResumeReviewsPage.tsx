import React, { useState } from 'react';
import { toast } from 'sonner';
import { Sparkles, FileText, Code, Briefcase, Award, Tag, StickyNote } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { Skeleton } from '@/components/ui/Skeleton';
import { EmptyState } from '@/components/ui/EmptyState';
import { useJobs, useCandidates, useOptimization, useRunOptimization } from '@/hooks/useApi';

function Section({ title, icon, children }: { title: string; icon: React.ReactNode; children: React.ReactNode }) {
  return (
    <Card className="p-4 space-y-3">
      <div className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-slate-100 border-b border-slate-100 dark:border-slate-800 pb-2">
        <span className="text-indigo-500">{icon}</span>{title}
      </div>
      {children}
    </Card>
  );
}

export const ResumeReviewsPage: React.FC = () => {
  const [selectedJobId, setSelectedJobId] = useState('');
  const [selectedCandidateId, setSelectedCandidateId] = useState('');
  const [optimizationId, setOptimizationId] = useState('');

  const { data: jobs } = useJobs();
  const { data: candidates } = useCandidates();
  const { data: optimization, isLoading } = useOptimization(optimizationId);
  const { mutate: runOptimization, isPending } = useRunOptimization();

  const activeJobId = selectedJobId || jobs?.[0]?.id || '';
  const activeCandidateId = selectedCandidateId || candidates?.[0]?.id || '';

  const handleRun = () => {
    if (!activeJobId || !activeCandidateId) {
      toast.error('Select a job and a candidate first.');
      return;
    }
    runOptimization(
      { jobId: activeJobId, candidateId: activeCandidateId },
      {
        onSuccess: (data) => { setOptimizationId(data.id); toast.success('Optimization complete!'); },
        onError: (err: unknown) => toast.error((err as { message?: string })?.message ?? 'Optimization failed.'),
      }
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 dark:text-white">Resume Optimization</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">AI-tailored resume optimized for the target role</p>
        </div>
        <Button variant="ai" leftIcon={<Sparkles className="w-4 h-4" />} isLoading={isPending} onClick={handleRun}>
          {optimization ? 'Re-Optimize' : 'Run Optimization'}
        </Button>
      </div>

      {/* Selectors */}
      <Card className="p-4 grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="space-y-1">
          <label className="text-xs font-medium text-slate-600 dark:text-slate-400">Target Job</label>
          <select
            className="w-full text-sm border border-slate-200 dark:border-slate-700 rounded-xl px-3 py-2 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100"
            value={activeJobId}
            onChange={e => setSelectedJobId(e.target.value)}
          >
            {(jobs ?? []).map(j => <option key={j.id} value={j.id}>{j.title} — {j.company}</option>)}
          </select>
        </div>
        <div className="space-y-1">
          <label className="text-xs font-medium text-slate-600 dark:text-slate-400">Candidate</label>
          <select
            className="w-full text-sm border border-slate-200 dark:border-slate-700 rounded-xl px-3 py-2 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100"
            value={activeCandidateId}
            onChange={e => setSelectedCandidateId(e.target.value)}
          >
            {(candidates ?? []).map(c => <option key={c.id} value={c.id}>{c.full_name || c.id}</option>)}
          </select>
        </div>
      </Card>

      {isLoading ? (
        <div className="space-y-4">
          {Array.from({ length: 5 }).map((_, i) => (
            <Card key={i} className="p-4 space-y-2">
              <Skeleton className="h-4 w-32" />
              <Skeleton className="h-3 w-full" /><Skeleton className="h-3 w-3/4" />
            </Card>
          ))}
        </div>
      ) : !optimization ? (
        <EmptyState
          title="No Optimization Yet"
          description="Select a job and candidate, then click Run Optimization."
          actionLabel="Run Optimization"
          onAction={handleRun}
          icon={<Sparkles className="w-10 h-10 text-indigo-400" />}
        />
      ) : (
        <div className="space-y-4">
          <Section title="Optimized Summary" icon={<FileText className="w-4 h-4" />}>
            <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">{optimization.optimized_summary}</p>
          </Section>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Section title="Optimized Skills" icon={<Code className="w-4 h-4" />}>
              <div className="flex flex-wrap gap-2">
                {optimization.optimized_skills.map((s, i) => <Badge key={i} variant="purple" size="sm">{s}</Badge>)}
              </div>
            </Section>
            <Section title="Keyword Plan" icon={<Tag className="w-4 h-4" />}>
              <div className="flex flex-wrap gap-2">
                {optimization.keyword_plan.map((k, i) => <Badge key={i} variant="info" size="sm">{k}</Badge>)}
              </div>
            </Section>
          </div>

          <Section title="Optimized Experience" icon={<Briefcase className="w-4 h-4" />}>
            <ul className="space-y-2">
              {optimization.optimized_experience.map((e, i) => (
                <li key={i} className="flex gap-2 text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
                  <span className="text-indigo-400 shrink-0 mt-0.5">›</span>{e}
                </li>
              ))}
            </ul>
          </Section>

          <Section title="Optimized Projects" icon={<Sparkles className="w-4 h-4" />}>
            <ul className="space-y-2">
              {optimization.optimized_projects.map((p, i) => (
                <li key={i} className="flex gap-2 text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
                  <span className="text-purple-400 shrink-0 mt-0.5">›</span>{p}
                </li>
              ))}
            </ul>
          </Section>

          <Section title="Certifications" icon={<Award className="w-4 h-4" />}>
            <div className="flex flex-wrap gap-2">
              {optimization.optimized_certifications.map((c, i) => <Badge key={i} variant="success" size="sm">{c}</Badge>)}
            </div>
          </Section>

          {optimization.optimization_notes.length > 0 && (
            <Section title="Optimization Notes" icon={<StickyNote className="w-4 h-4" />}>
              <ul className="space-y-1.5">
                {optimization.optimization_notes.map((note, i) => (
                  <li key={i} className="flex gap-2 text-xs text-slate-700 dark:text-slate-300 p-2 rounded-lg bg-amber-500/5 border border-amber-500/10 leading-relaxed">
                    <span className="text-amber-400 shrink-0">›</span>{note}
                  </li>
                ))}
              </ul>
            </Section>
          )}
        </div>
      )}
    </div>
  );
};
