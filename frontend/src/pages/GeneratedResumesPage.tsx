import React, { useState } from 'react';
import { toast } from 'sonner';
import { Download, FileText, Sparkles, CheckCircle, XCircle, AlertTriangle, MessageSquare } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { Skeleton } from '@/components/ui/Skeleton';
import { EmptyState } from '@/components/ui/EmptyState';
import { useCriticReview, useRunCriticReview } from '@/hooks/useApi';
import { generatorService } from '@/services/api';

function ScoreBar({ label, value }: { label: string; value: number }) {
  const color = value >= 80 ? 'bg-emerald-500' : value >= 60 ? 'bg-amber-500' : 'bg-rose-500';
  return (
    <div className="space-y-1">
      <div className="flex justify-between text-xs text-slate-600 dark:text-slate-400">
        <span>{label}</span><span className="font-semibold">{value}%</span>
      </div>
      <div className="w-full h-2 bg-slate-200 dark:bg-slate-700 rounded-full">
        <div className={`h-full rounded-full ${color} transition-all`} style={{ width: `${value}%` }} />
      </div>
    </div>
  );
}

export const GeneratedResumesPage: React.FC = () => {
  const [optimizationId, setOptimizationId] = useState('');
  const [reviewId, setReviewId] = useState('');

  const { data: review, isLoading } = useCriticReview(reviewId);
  const { mutate: runReview, isPending } = useRunCriticReview();

  const handleRunReview = () => {
    if (!optimizationId.trim()) {
      toast.error('Enter an Optimization ID first.');
      return;
    }
    runReview(
      { optimizationId },
      {
        onSuccess: (data) => { setReviewId(data.id); toast.success('Critic review complete!'); },
        onError: (err: unknown) => toast.error((err as { message?: string })?.message ?? 'Review failed.'),
      }
    );
  };

  const isPass = review?.overall_status === 'PASS';

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 dark:text-white">Resume Critic Review</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">Independent AI quality assessment</p>
        </div>
      </div>

      {/* Input */}
      <Card className="p-4 space-y-3">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div className="space-y-1">
            <label className="text-xs font-medium text-slate-600 dark:text-slate-400">Optimization ID</label>
            <input
              type="text"
              placeholder="Paste optimization ID…"
              value={optimizationId}
              onChange={e => setOptimizationId(e.target.value)}
              className="w-full text-sm border border-slate-200 dark:border-slate-700 rounded-xl px-3 py-2 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 font-mono"
            />
          </div>
          <div className="space-y-1">
            <label className="text-xs font-medium text-slate-600 dark:text-slate-400">Existing Review ID (optional)</label>
            <input
              type="text"
              placeholder="Load existing review…"
              value={reviewId}
              onChange={e => setReviewId(e.target.value)}
              className="w-full text-sm border border-slate-200 dark:border-slate-700 rounded-xl px-3 py-2 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 font-mono"
            />
          </div>
        </div>
        <Button variant="ai" leftIcon={<Sparkles className="w-4 h-4" />} isLoading={isPending} onClick={handleRunReview}>
          Run Critic Review
        </Button>
      </Card>

      {isLoading ? (
        <div className="space-y-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <Card key={i} className="p-4 space-y-2">
              <Skeleton className="h-4 w-32" /><Skeleton className="h-3 w-full" />
            </Card>
          ))}
        </div>
      ) : !review ? (
        <EmptyState
          title="No Review Yet"
          description="Enter an optimization ID and run the critic review."
          icon={<MessageSquare className="w-10 h-10 text-indigo-400" />}
        />
      ) : (
        <div className="space-y-4">
          {/* Status banner */}
          <div className={`flex items-center gap-3 p-4 rounded-xl border text-sm font-semibold
            ${isPass
              ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-700 dark:text-emerald-400'
              : 'bg-amber-500/10 border-amber-500/20 text-amber-700 dark:text-amber-400'}`}
          >
            {isPass ? <CheckCircle className="w-5 h-5" /> : <AlertTriangle className="w-5 h-5" />}
            {review.overall_status} — ATS Score: {review.ats_score}%
          </div>

          {/* Score Bars */}
          <Card className="p-5 space-y-4">
            <CardTitle className="text-sm">Score Breakdown</CardTitle>
            <div className="space-y-3">
              <ScoreBar label="Grammar" value={review.grammar_score} />
              <ScoreBar label="Readability" value={review.readability_score} />
              <ScoreBar label="Keyword Match" value={review.keyword_score} />
              <ScoreBar label="Hallucination Check" value={review.hallucination_score} />
              <ScoreBar label="ATS Compatibility" value={review.ats_score} />
            </div>
          </Card>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Missing Keywords */}
            {review.missing_keywords.length > 0 && (
              <Card className="p-4 space-y-2">
                <div className="flex items-center gap-2 text-sm font-semibold text-rose-600 dark:text-rose-400 pb-2 border-b border-slate-100 dark:border-slate-800">
                  <XCircle className="w-4 h-4" /> Missing Keywords
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {review.missing_keywords.map((k, i) => <Badge key={i} variant="danger" size="sm">{k}</Badge>)}
                </div>
              </Card>
            )}
            {/* Missing Skills */}
            {review.missing_skills.length > 0 && (
              <Card className="p-4 space-y-2">
                <div className="flex items-center gap-2 text-sm font-semibold text-amber-600 dark:text-amber-400 pb-2 border-b border-slate-100 dark:border-slate-800">
                  <AlertTriangle className="w-4 h-4" /> Missing Skills
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {review.missing_skills.map((s, i) => <Badge key={i} variant="warning" size="sm">{s}</Badge>)}
                </div>
              </Card>
            )}
          </div>

          {/* Critic Comments */}
          {review.critic_comments.length > 0 && (
            <Card className="p-4 space-y-2">
              <div className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-slate-100 pb-2 border-b border-slate-100 dark:border-slate-800">
                <MessageSquare className="w-4 h-4 text-indigo-500" /> Critic Comments
              </div>
              <ul className="space-y-2">
                {review.critic_comments.map((c, i) => (
                  <li key={i} className="flex gap-2 text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
                    <span className="text-indigo-400 shrink-0 mt-0.5">›</span>{c}
                  </li>
                ))}
              </ul>
            </Card>
          )}

          {/* Revision Requests */}
          {review.revision_requests.length > 0 && (
            <Card className="p-4 space-y-2">
              <div className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-slate-100 pb-2 border-b border-slate-100 dark:border-slate-800">
                <AlertTriangle className="w-4 h-4 text-amber-500" /> Revision Requests
              </div>
              <ul className="space-y-2">
                {review.revision_requests.map((r, i) => (
                  <li key={i} className="flex gap-2 text-xs text-slate-700 dark:text-slate-300 leading-relaxed p-2 bg-amber-500/5 border border-amber-500/10 rounded-lg">
                    <span className="text-amber-400 shrink-0">›</span>{r}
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
