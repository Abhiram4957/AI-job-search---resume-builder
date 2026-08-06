import React, { useState } from 'react';
import { toast } from 'sonner';
import { ResponsiveContainer, RadialBarChart, RadialBar, PolarAngleAxis } from 'recharts';
import { FileCheck, CheckCircle, XCircle, Lightbulb, ThumbsUp, ThumbsDown } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { Skeleton } from '@/components/ui/Skeleton';
import { EmptyState } from '@/components/ui/EmptyState';
import { useJobs, useCandidates, useATSAnalysis, useRunATS } from '@/hooks/useApi';

function ScoreGauge({ value, label, color }: { value: number; label: string; color: string }) {
  return (
    <div className="flex flex-col items-center gap-1">
      <div className="relative w-24 h-24">
        <ResponsiveContainer width="100%" height="100%">
          <RadialBarChart
            cx="50%" cy="50%"
            innerRadius="70%" outerRadius="100%"
            startAngle={90} endAngle={90 - 360 * (value / 100)}
            data={[{ value, fill: color }]}
          >
            <PolarAngleAxis type="number" domain={[0, 100]} angleAxisId={0} tick={false} />
            <RadialBar background dataKey="value" cornerRadius={10} />
          </RadialBarChart>
        </ResponsiveContainer>
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="text-lg font-extrabold text-slate-900 dark:text-white">{value}%</span>
        </div>
      </div>
      <span className="text-[11px] text-slate-500 text-center leading-tight">{label}</span>
    </div>
  );
}

export const ResumeOptimizationPage: React.FC = () => {
  const [selectedJobId, setSelectedJobId] = useState('');
  const [selectedCandidateId, setSelectedCandidateId] = useState('');
  const [analysisId, setAnalysisId] = useState('');

  const { data: jobs } = useJobs();
  const { data: candidates } = useCandidates();
  const { data: analysis, isLoading } = useATSAnalysis(analysisId);
  const { mutate: runATS, isPending } = useRunATS();

  const activeJobId = selectedJobId || jobs?.[0]?.id || '';
  const activeCandidateId = selectedCandidateId || candidates?.[0]?.id || '';

  const handleRun = () => {
    if (!activeJobId || !activeCandidateId) {
      toast.error('Select a job and a candidate first.');
      return;
    }
    runATS(
      { jobId: activeJobId, candidateId: activeCandidateId },
      {
        onSuccess: (data) => { setAnalysisId(data.id); toast.success('ATS analysis complete!'); },
        onError: (err: unknown) => toast.error((err as { message?: string })?.message ?? 'ATS failed.'),
      }
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 dark:text-white">ATS Score Analysis</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">Compare candidate against job requirements</p>
        </div>
        <Button variant="ai" leftIcon={<FileCheck className="w-4 h-4" />} isLoading={isPending} onClick={handleRun}>
          Run ATS Analysis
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
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {Array.from({ length: 4 }).map((_, i) => <Card key={i} className="p-4"><Skeleton className="h-32 w-full" /></Card>)}
        </div>
      ) : !analysis ? (
        <EmptyState
          title="No ATS Analysis Yet"
          description="Select a job and candidate then click Run ATS Analysis."
          icon={<FileCheck className="w-10 h-10 text-indigo-400" />}
        />
      ) : (
        <div className="space-y-4">
          {/* Score Gauges */}
          <Card className="p-6">
            <CardHeader className="p-0 mb-6">
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle>Overall ATS Score</CardTitle>
                  <CardDescription>Compatibility assessment</CardDescription>
                </div>
                <div className="text-4xl font-extrabold text-indigo-600 dark:text-indigo-400">{analysis.overall_score}%</div>
              </div>
              <div className="w-full h-2.5 bg-slate-200 dark:bg-slate-700 rounded-full mt-4">
                <div className="h-full rounded-full bg-gradient-to-r from-indigo-500 to-purple-500" style={{ width: `${analysis.overall_score}%` }} />
              </div>
            </CardHeader>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 pt-4 border-t border-slate-100 dark:border-slate-800">
              <ScoreGauge value={analysis.skill_match} label="Skill Match" color="#6366f1" />
              <ScoreGauge value={analysis.keyword_match} label="Keyword Match" color="#8b5cf6" />
              <ScoreGauge value={analysis.experience_match} label="Experience" color="#06b6d4" />
              <ScoreGauge value={analysis.education_match} label="Education" color="#10b981" />
            </div>
          </Card>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Matching Skills */}
            <Card className="p-4 space-y-3">
              <div className="flex items-center gap-2 text-sm font-semibold text-emerald-600 dark:text-emerald-400 border-b border-slate-100 dark:border-slate-800 pb-2">
                <CheckCircle className="w-4 h-4" /> Matching Skills ({analysis.matching_skills.length})
              </div>
              {analysis.matching_skills.length === 0
                ? <p className="text-xs text-slate-400">None matched.</p>
                : <div className="flex flex-wrap gap-1.5">{analysis.matching_skills.map((s, i) => <Badge key={i} variant="success" size="sm">{s}</Badge>)}</div>
              }
            </Card>

            {/* Missing Skills */}
            <Card className="p-4 space-y-3">
              <div className="flex items-center gap-2 text-sm font-semibold text-rose-600 dark:text-rose-400 border-b border-slate-100 dark:border-slate-800 pb-2">
                <XCircle className="w-4 h-4" /> Missing Skills ({analysis.missing_skills.length})
              </div>
              {analysis.missing_skills.length === 0
                ? <p className="text-xs text-slate-400">None missing!</p>
                : <div className="flex flex-wrap gap-1.5">{analysis.missing_skills.map((s, i) => <Badge key={i} variant="danger" size="sm">{s}</Badge>)}</div>
              }
              {analysis.missing_technologies.length > 0 && (
                <div className="flex flex-wrap gap-1.5 pt-1">{analysis.missing_technologies.map((t, i) => <Badge key={i} variant="warning" size="sm">{t}</Badge>)}</div>
              )}
            </Card>

            {/* Strengths */}
            {analysis.strengths.length > 0 && (
              <Card className="p-4 space-y-2">
                <div className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-slate-100 border-b border-slate-100 dark:border-slate-800 pb-2">
                  <ThumbsUp className="w-4 h-4 text-emerald-500" /> Strengths
                </div>
                <ul className="space-y-1">{analysis.strengths.map((s, i) => <li key={i} className="text-xs text-slate-700 dark:text-slate-300 flex gap-2"><span className="text-emerald-400">›</span>{s}</li>)}</ul>
              </Card>
            )}

            {/* Weaknesses */}
            {analysis.weaknesses.length > 0 && (
              <Card className="p-4 space-y-2">
                <div className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-slate-100 border-b border-slate-100 dark:border-slate-800 pb-2">
                  <ThumbsDown className="w-4 h-4 text-rose-500" /> Weaknesses
                </div>
                <ul className="space-y-1">{analysis.weaknesses.map((w, i) => <li key={i} className="text-xs text-slate-700 dark:text-slate-300 flex gap-2"><span className="text-rose-400">›</span>{w}</li>)}</ul>
              </Card>
            )}
          </div>

          {/* Suggestions */}
          {analysis.suggestions.length > 0 && (
            <Card className="p-4 space-y-2">
              <div className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-slate-100 border-b border-slate-100 dark:border-slate-800 pb-2">
                <Lightbulb className="w-4 h-4 text-amber-500" /> Suggestions
              </div>
              <ul className="grid grid-cols-1 md:grid-cols-2 gap-1.5">
                {analysis.suggestions.map((s, i) => (
                  <li key={i} className="flex gap-2 text-xs text-slate-700 dark:text-slate-300 p-2 rounded-lg bg-amber-500/5 border border-amber-500/10">
                    <span className="text-amber-400 shrink-0">›</span>{s}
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
