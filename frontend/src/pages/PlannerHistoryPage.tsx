import React, { useState } from 'react';
import { Play, CheckCircle, AlertTriangle, Clock, RotateCcw, ChevronRight, Layers, Bot } from 'lucide-react';
import { toast } from 'sonner';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { Skeleton } from '@/components/ui/Skeleton';
import { EmptyState } from '@/components/ui/EmptyState';
import { Modal } from '@/components/ui/Modal';
import { usePlannerExecutions, useRunPlanner, useJobs, useCandidates } from '@/hooks/useApi';
import type { PlannerExecutionRead, PlannerStepExecutionRead } from '@/types';

function StepBadge({ status }: { status: string }) {
  if (status === 'SUCCESS' || status === 'COMPLETED') {
    return <Badge variant="success" size="sm">Success</Badge>;
  }
  if (status === 'RUNNING') {
    return <Badge variant="info" size="sm">Running</Badge>;
  }
  return <Badge variant="danger" size="sm">Failed</Badge>;
}

export const PlannerHistoryPage: React.FC = () => {
  const { data: executions, isLoading, refetch } = usePlannerExecutions();
  const { data: jobs } = useJobs();
  const { data: candidates } = useCandidates();
  const { mutate: runPlanner, isPending: running } = useRunPlanner();

  const [runModalOpen, setRunModalOpen] = useState(false);
  const [selectedCandidateId, setSelectedCandidateId] = useState('');
  const [selectedJobId, setSelectedJobId] = useState('');
  const [createApp, setCreateApp] = useState(true);

  const [expandedWf, setExpandedWf] = useState<string | null>(null);

  const handleRunPlanner = () => {
    const candidateId = selectedCandidateId || candidates?.[0]?.id;
    const jobId = selectedJobId || jobs?.[0]?.id;
    if (!candidateId || !jobId) {
      toast.error('Candidate and Job selection are required.');
      return;
    }
    runPlanner(
      { candidate_id: candidateId, job_id: jobId, create_application: createApp },
      {
        onSuccess: (res) => {
          toast.success(`Workflow completed with status ${res.status}!`);
          setRunModalOpen(false);
          refetch();
        },
        onError: (err: unknown) => toast.error((err as { message?: string })?.message ?? 'Workflow execution failed.'),
      }
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 dark:text-white">Planner Agent Executions</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Orchestration history of multi-agent resume optimization pipelines
          </p>
        </div>
        <Button variant="ai" leftIcon={<Play className="w-4 h-4" />} onClick={() => setRunModalOpen(true)}>
          Run Planner Workflow
        </Button>
      </div>

      {/* Executions List */}
      {isLoading ? (
        <div className="space-y-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <Card key={i} className="p-5 space-y-2">
              <Skeleton className="h-4 w-48" />
              <Skeleton className="h-3 w-32" />
            </Card>
          ))}
        </div>
      ) : !executions || executions.length === 0 ? (
        <EmptyState
          title="No Executions Found"
          description="Run the LangGraph Planner Agent to auto-orchestrate end-to-end resume generation."
          actionLabel="Run Planner"
          onAction={() => setRunModalOpen(true)}
          icon={<Bot className="w-10 h-10 text-indigo-400" />}
        />
      ) : (
        <div className="space-y-4">
          {executions.map(exec => {
            const isExpanded = expandedWf === exec.workflow_id;
            const job = jobs?.find(j => j.id === exec.job_id);
            const candidate = candidates?.find(c => c.id === exec.candidate_id);

            return (
              <Card key={exec.workflow_id} className="p-5 space-y-4">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="font-mono text-xs text-indigo-500 font-semibold">{exec.workflow_id.slice(0, 8)}…</span>
                      <StepBadge status={exec.status} />
                    </div>
                    <div className="flex items-center gap-3 text-xs text-slate-500 flex-wrap">
                      <span>Candidate: <strong>{candidate?.full_name || exec.candidate_id.slice(0, 8)}</strong></span>
                      <span>Job: <strong>{job?.title || exec.job_id.slice(0, 8)}</strong></span>
                      <span>Started: {new Date(exec.started_at).toLocaleTimeString('en-IN')}</span>
                      {exec.duration_ms && <span>Duration: {(exec.duration_ms / 1000).toFixed(1)}s</span>}
                    </div>
                  </div>
                  <Button
                    variant="outline"
                    size="sm"
                    leftIcon={<ChevronRight className={`w-3.5 h-3.5 transition-transform ${isExpanded ? 'rotate-90' : ''}`} />}
                    onClick={() => setExpandedWf(isExpanded ? null : exec.workflow_id)}
                  >
                    {isExpanded ? 'Hide Steps' : `View Steps (${exec.steps.length})`}
                  </Button>
                </div>

                {/* Steps Accordion */}
                {isExpanded && (
                  <div className="pt-4 border-t border-slate-100 dark:border-slate-800 space-y-3">
                    <h4 className="text-xs font-semibold text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
                      <Layers className="w-3.5 h-3.5 text-indigo-500" /> Execution Nodes Timeline
                    </h4>
                    <div className="space-y-2">
                      {exec.steps.map((step, idx) => (
                        <div key={idx} className="flex items-center justify-between p-3 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-100 dark:border-slate-800 text-xs">
                          <div className="flex items-center gap-2">
                            <span className="w-5 h-5 rounded-full bg-indigo-500/10 text-indigo-500 flex items-center justify-center font-bold text-[10px]">
                              {idx + 1}
                            </span>
                            <span className="font-semibold text-slate-900 dark:text-slate-100">{step.node}</span>
                          </div>
                          <div className="flex items-center gap-3">
                            <span className="text-slate-400">{step.duration_ms} ms</span>
                            <StepBadge status={step.status} />
                          </div>
                        </div>
                      ))}
                    </div>
                    {exec.error_message && (
                      <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-600 dark:text-rose-400 text-xs flex gap-2">
                        <AlertTriangle className="w-4 h-4 shrink-0" />
                        {exec.error_message}
                      </div>
                    )}
                  </div>
                )}
              </Card>
            );
          })}
        </div>
      )}

      {/* Run Modal */}
      <Modal
        isOpen={runModalOpen}
        onClose={() => setRunModalOpen(false)}
        title="Execute Planner Workflow"
        description="Runs the LangGraph orchestration pipeline from job analysis to resume generation."
        footer={
          <>
            <Button variant="outline" onClick={() => setRunModalOpen(false)}>Cancel</Button>
            <Button variant="ai" onClick={handleRunPlanner} isLoading={running}>Execute</Button>
          </>
        }
      >
        <div className="space-y-3">
          <div>
            <label className="text-xs font-medium text-slate-600 dark:text-slate-400">Target Job</label>
            <select
              className="w-full text-sm border border-slate-200 dark:border-slate-700 rounded-xl px-3 py-2 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 mt-1"
              value={selectedJobId}
              onChange={e => setSelectedJobId(e.target.value)}
            >
              {(jobs ?? []).map(j => <option key={j.id} value={j.id}>{j.title} — {j.company}</option>)}
            </select>
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600 dark:text-slate-400">Candidate Profile</label>
            <select
              className="w-full text-sm border border-slate-200 dark:border-slate-700 rounded-xl px-3 py-2 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 mt-1"
              value={selectedCandidateId}
              onChange={e => setSelectedCandidateId(e.target.value)}
            >
              {(candidates ?? []).map(c => <option key={c.id} value={c.id}>{c.full_name || c.id}</option>)}
            </select>
          </div>
          <label className="flex items-center gap-2 text-xs text-slate-700 dark:text-slate-300 pt-2 cursor-pointer">
            <input type="checkbox" checked={createApp} onChange={e => setCreateApp(e.target.checked)} className="rounded" />
            Auto-create job application on success
          </label>
        </div>
      </Modal>
    </div>
  );
};
