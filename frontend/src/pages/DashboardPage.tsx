import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import {
  ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip,
  BarChart, Bar, PieChart, Pie, Cell, Legend,
} from 'recharts';
import {
  FileText, FileCheck, Send, Sparkles, ArrowRight,
  UploadCloud, TrendingUp, Users, Briefcase, Bot,
  CheckCircle, XCircle, Clock, AlertCircle, RefreshCw,
} from 'lucide-react';

import { StatCard } from '@/components/ui/StatCard';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { Table, TableHeader, TableBody, TableHead, TableRow, TableCell } from '@/components/ui/Table';
import { Skeleton } from '@/components/ui/Skeleton';
import { EmptyState } from '@/components/ui/EmptyState';
import { useDashboardSummary } from '@/hooks/useApi';
import type { StatusCount, DateCount, AtsScoreRange } from '@/types';

// ─── Chart colours ────────────────────────────────────────────────────────────
const STATUS_COLORS: Record<string, string> = {
  Applied: '#6366f1',
  Shortlisted: '#8b5cf6',
  'Interview Scheduled': '#06b6d4',
  'Offer Received': '#10b981',
  Accepted: '#22c55e',
  Rejected: '#ef4444',
  Saved: '#94a3b8',
  Viewed: '#f59e0b',
  Withdrawn: '#64748b',
};
const ATS_COLORS = ['#ef4444', '#f59e0b', '#6366f1', '#10b981'];
const PLANNER_COLORS: Record<string, string> = {
  COMPLETED: '#10b981',
  FAILED: '#ef4444',
  RUNNING: '#6366f1',
  UNKNOWN: '#94a3b8',
};

// ─── Tiny helpers ──────────────────────────────────────────────────────────────
function fmtDate(iso: string | null): string {
  if (!iso) return '—';
  try {
    return new Date(iso).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
  } catch {
    return '—';
  }
}

function PlannerStatusBadge({ status }: { status: string }) {
  if (status === 'COMPLETED')
    return <Badge variant="success" size="sm"><CheckCircle className="w-3 h-3 mr-1" />Completed</Badge>;
  if (status === 'FAILED')
    return <Badge variant="error" size="sm"><XCircle className="w-3 h-3 mr-1" />Failed</Badge>;
  if (status === 'RUNNING')
    return <Badge variant="info" size="sm"><Clock className="w-3 h-3 mr-1" />Running</Badge>;
  return <Badge variant="neutral" size="sm">{status}</Badge>;
}

// ─── Skeleton placeholder rows ────────────────────────────────────────────────
function SkeletonRows({ cols, rows = 4 }: { cols: number; rows?: number }) {
  return (
    <>
      {Array.from({ length: rows }).map((_, i) => (
        <TableRow key={i}>
          {Array.from({ length: cols }).map((__, j) => (
            <TableCell key={j}><Skeleton className="h-4 w-full" /></TableCell>
          ))}
        </TableRow>
      ))}
    </>
  );
}

// ─── Error alert ──────────────────────────────────────────────────────────────
function ApiError({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="flex items-center gap-3 p-4 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-600 dark:text-rose-400 text-xs">
      <AlertCircle className="w-4 h-4 shrink-0" />
      <span className="flex-1">{message}</span>
      {onRetry && (
        <button onClick={onRetry} className="flex items-center gap-1 underline hover:no-underline">
          <RefreshCw className="w-3 h-3" /> Retry
        </button>
      )}
    </div>
  );
}

// ─── Page ─────────────────────────────────────────────────────────────────────
export const DashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const { data, isLoading, isError, error, refetch } = useDashboardSummary();

  const cards = data?.cards;
  const charts = data?.charts;
  const recent = data?.recent_activity;

  const errorMsg = isError
    ? ((error as { message?: string })?.message ?? 'Unable to load dashboard data.')
    : null;

  return (
    <div className="space-y-6">

      {/* ── Hero Banner ─────────────────────────────────────────────────── */}
      <div className="relative overflow-hidden rounded-3xl p-6 sm:p-8 bg-gradient-to-r from-indigo-900 via-indigo-800 to-purple-900 text-white shadow-2xl border border-indigo-700/40">
        <div className="absolute top-0 right-0 -mt-12 -mr-12 w-64 h-64 bg-purple-500/20 rounded-full blur-3xl" />
        <div className="relative z-10 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="space-y-2 max-w-xl">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/10 backdrop-blur-md text-xs font-semibold text-purple-200 border border-white/10">
              <Sparkles className="w-3.5 h-3.5 text-pink-300" />
              <span>Multi-Agent AI Pipeline Ready</span>
            </div>
            <h2 className="text-2xl sm:text-3xl font-extrabold tracking-tight">
              Welcome back, Abhiram
            </h2>
            <p className="text-sm text-indigo-100/80 leading-relaxed">
              Your automated job search assistant is active. Run the Planner Agent to discover jobs, optimize your resume, and auto-track applications.
            </p>
          </div>
          <div className="flex items-center gap-3">
            <Button variant="ai" size="lg" leftIcon={<Sparkles className="w-4 h-4" />} onClick={() => navigate('/planner-history')}>
              Run Planner Agent
            </Button>
          </div>
        </div>
      </div>

      {/* ── Error Banner ────────────────────────────────────────────────── */}
      {errorMsg && <ApiError message={errorMsg} onRetry={refetch} />}

      {/* ── Stat Cards ──────────────────────────────────────────────────── */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        {isLoading ? (
          Array.from({ length: 5 }).map((_, i) => (
            <Card key={i} className="p-5 space-y-3">
              <Skeleton className="h-3 w-24" />
              <Skeleton className="h-8 w-16" />
            </Card>
          ))
        ) : (
          <>
            <StatCard title="Candidates" value={String(cards?.total_candidates ?? 0)} icon={<Users className="w-5 h-5" />} changeType="neutral" changeLabel="Uploaded resumes" iconBgColor="bg-indigo-500/10 text-indigo-500" />
            <StatCard title="Total Jobs" value={String(cards?.total_jobs ?? 0)} icon={<Briefcase className="w-5 h-5" />} changeType="neutral" changeLabel="Scraped & stored" iconBgColor="bg-sky-500/10 text-sky-500" />
            <StatCard title="Generated Resumes" value={String(cards?.generated_resumes ?? 0)} icon={<FileText className="w-5 h-5" />} changeType="neutral" changeLabel="PDF + DOCX ready" iconBgColor="bg-purple-500/10 text-purple-500" />
            <StatCard title="Applications" value={String(cards?.applications ?? 0)} icon={<Send className="w-5 h-5" />} changeType="neutral" changeLabel="Tracked" iconBgColor="bg-emerald-500/10 text-emerald-500" />
            <StatCard title="Planner Runs" value={String(cards?.planner_executions ?? 0)} icon={<Bot className="w-5 h-5" />} changeType="neutral" changeLabel="LangGraph executions" iconBgColor="bg-rose-500/10 text-rose-500" />
          </>
        )}
      </div>

      {/* ── Charts Row 1: Applications over Time + By Status ────────────── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* Applications over Time – Area Chart */}
        <Card className="lg:col-span-2 p-6">
          <CardHeader className="p-0 mb-4">
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>Applications Over Time</CardTitle>
                <CardDescription>Daily submission trend</CardDescription>
              </div>
              <Badge variant="purple" size="sm">Live</Badge>
            </div>
          </CardHeader>
          <div className="h-60">
            {isLoading ? (
              <Skeleton className="w-full h-full rounded-xl" />
            ) : (charts?.applications_over_time ?? []).length === 0 ? (
              <EmptyState title="No application data yet" description="Track applications to see this chart." icon={<Send className="w-8 h-8" />} />
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={charts!.applications_over_time as DateCount[]}>
                  <defs>
                    <linearGradient id="appGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#6366f1" stopOpacity={0.4} />
                      <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <XAxis dataKey="date" stroke="#94a3b8" fontSize={11} tickLine={false} tick={{ fill: '#94a3b8' }} />
                  <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} allowDecimals={false} tick={{ fill: '#94a3b8' }} />
                  <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: 12, color: '#f8fafc', fontSize: 12 }} />
                  <Area type="monotone" dataKey="count" name="Applications" stroke="#6366f1" strokeWidth={3} fillOpacity={1} fill="url(#appGrad)" />
                </AreaChart>
              </ResponsiveContainer>
            )}
          </div>
        </Card>

        {/* Applications by Status – Pie Chart */}
        <Card className="p-6">
          <CardHeader className="p-0 mb-4">
            <CardTitle>Status Breakdown</CardTitle>
            <CardDescription>Applications by stage</CardDescription>
          </CardHeader>
          <div className="h-60">
            {isLoading ? (
              <Skeleton className="w-full h-full rounded-xl" />
            ) : (charts?.applications_by_status ?? []).length === 0 ? (
              <EmptyState title="No applications yet" icon={<FileCheck className="w-8 h-8" />} />
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={charts!.applications_by_status as StatusCount[]}
                    dataKey="count"
                    nameKey="status"
                    cx="50%"
                    cy="45%"
                    outerRadius={80}
                    strokeWidth={2}
                  >
                    {charts!.applications_by_status.map((entry, i) => (
                      <Cell key={i} fill={STATUS_COLORS[entry.status] ?? '#6366f1'} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: 12, color: '#f8fafc', fontSize: 12 }} />
                  <Legend iconType="circle" iconSize={8} wrapperStyle={{ fontSize: 11 }} />
                </PieChart>
              </ResponsiveContainer>
            )}
          </div>
        </Card>
      </div>

      {/* ── Charts Row 2: ATS Distribution + Planner Success/Fail ────────── */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

        {/* ATS Score Distribution – Bar Chart */}
        <Card className="p-6">
          <CardHeader className="p-0 mb-4">
            <CardTitle>ATS Score Distribution</CardTitle>
            <CardDescription>Resumes by compatibility band</CardDescription>
          </CardHeader>
          <div className="h-56">
            {isLoading ? (
              <Skeleton className="w-full h-full rounded-xl" />
            ) : charts?.ats_score_distribution.every(r => r.count === 0) ? (
              <EmptyState title="No ATS analyses yet" icon={<FileCheck className="w-8 h-8" />} />
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={charts!.ats_score_distribution as AtsScoreRange[]} barSize={36}>
                  <XAxis dataKey="range" stroke="#94a3b8" fontSize={11} tickLine={false} tick={{ fill: '#94a3b8' }} />
                  <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} allowDecimals={false} tick={{ fill: '#94a3b8' }} />
                  <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: 12, color: '#f8fafc', fontSize: 12 }} />
                  <Bar dataKey="count" name="Resumes" radius={[6, 6, 0, 0]}>
                    {charts!.ats_score_distribution.map((_, i) => (
                      <Cell key={i} fill={ATS_COLORS[i % ATS_COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </Card>

        {/* Planner Success vs Failure – Bar Chart */}
        <Card className="p-6">
          <CardHeader className="p-0 mb-4">
            <CardTitle>Planner Execution Results</CardTitle>
            <CardDescription>Success vs failure rate</CardDescription>
          </CardHeader>
          <div className="h-56">
            {isLoading ? (
              <Skeleton className="w-full h-full rounded-xl" />
            ) : (charts?.planner_status ?? []).length === 0 ? (
              <EmptyState title="No planner runs yet" icon={<Bot className="w-8 h-8" />} />
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={charts!.planner_status as StatusCount[]} barSize={48}>
                  <XAxis dataKey="status" stroke="#94a3b8" fontSize={11} tickLine={false} tick={{ fill: '#94a3b8' }} />
                  <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} allowDecimals={false} tick={{ fill: '#94a3b8' }} />
                  <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: 12, color: '#f8fafc', fontSize: 12 }} />
                  <Bar dataKey="count" name="Runs" radius={[6, 6, 0, 0]}>
                    {charts!.planner_status.map((entry, i) => (
                      <Cell key={i} fill={PLANNER_COLORS[entry.status] ?? '#6366f1'} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </Card>
      </div>

      {/* ── Recent Activity + Quick Actions grid ────────────────────────── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* Recent Planner Executions table */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>Recent Planner Executions</CardTitle>
                <CardDescription>Latest LangGraph multi-agent runs</CardDescription>
              </div>
              <NavLink to="/planner-history">
                <Button variant="ghost" size="sm">View All</Button>
              </NavLink>
            </div>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Workflow ID</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Started</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {isLoading ? <SkeletonRows cols={3} /> :
                 (recent?.planner_executions ?? []).length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={3} className="py-8 text-center text-xs text-slate-400">
                      No planner executions yet — run your first workflow.
                    </TableCell>
                  </TableRow>
                ) : (
                  (recent?.planner_executions ?? []).map(p => (
                    <TableRow key={p.workflow_id}>
                      <TableCell>
                        <span className="font-mono text-xs text-indigo-500">{p.workflow_id.slice(0, 14)}…</span>
                      </TableCell>
                      <TableCell><PlannerStatusBadge status={p.status} /></TableCell>
                      <TableCell className="text-xs text-slate-500">{fmtDate(p.started_at)}</TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </CardContent>
        </Card>

        {/* Quick Actions launchpad */}
        <Card className="p-6 flex flex-col justify-between">
          <div>
            <CardTitle className="mb-1">Quick Actions</CardTitle>
            <CardDescription className="mb-4">Jump into any AI workflow</CardDescription>
            <div className="space-y-3">
              {[
                { to: '/resumes/upload', label: 'Upload Resume', sub: 'PDF or DOCX', icon: <UploadCloud className="w-4 h-4" />, color: 'text-indigo-600 dark:text-indigo-400 bg-indigo-500/10', hover: 'hover:border-indigo-500/50 hover:bg-indigo-500/5' },
                { to: '/jobs', label: 'Search Jobs', sub: 'Scrape & store', icon: <Briefcase className="w-4 h-4" />, color: 'text-sky-600 dark:text-sky-400 bg-sky-500/10', hover: 'hover:border-sky-500/50 hover:bg-sky-500/5' },
                { to: '/planner-history', label: 'Run Planner', sub: 'LangGraph pipeline', icon: <Bot className="w-4 h-4" />, color: 'text-purple-600 dark:text-purple-400 bg-purple-500/10', hover: 'hover:border-purple-500/50 hover:bg-purple-500/5' },
                { to: '/generated-resumes', label: 'Generate Resume', sub: 'PDF + DOCX export', icon: <FileText className="w-4 h-4" />, color: 'text-emerald-600 dark:text-emerald-400 bg-emerald-500/10', hover: 'hover:border-emerald-500/50 hover:bg-emerald-500/5' },
              ].map(a => (
                <NavLink key={a.to} to={a.to} className="block">
                  <div className={`p-3.5 rounded-xl border border-slate-200 dark:border-slate-800 ${a.hover} transition-all flex items-center justify-between group`}>
                    <div className="flex items-center gap-3">
                      <div className={`p-2 rounded-lg ${a.color}`}>{a.icon}</div>
                      <div className="flex flex-col">
                        <span className="text-xs font-semibold text-slate-900 dark:text-slate-100">{a.label}</span>
                        <span className="text-[11px] text-slate-500">{a.sub}</span>
                      </div>
                    </div>
                    <ArrowRight className="w-4 h-4 text-slate-400 group-hover:translate-x-1 transition-transform" />
                  </div>
                </NavLink>
              ))}
            </div>
          </div>
          <div className="pt-4 border-t border-slate-100 dark:border-slate-800 mt-4 text-center">
            <span className="text-xs text-slate-500">Powered by Gemini 3 Pro · LangGraph</span>
          </div>
        </Card>
      </div>

      {/* ── Recent Jobs + Recent Candidates ─────────────────────────────── */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

        {/* Recent Jobs */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>Recent Jobs</CardTitle>
                <CardDescription>Latest scraped job listings</CardDescription>
              </div>
              <NavLink to="/jobs"><Button variant="ghost" size="sm">View All</Button></NavLink>
            </div>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Title & Company</TableHead>
                  <TableHead>Source</TableHead>
                  <TableHead>Date</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {isLoading ? <SkeletonRows cols={3} rows={4} /> :
                 (recent?.jobs ?? []).length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={3} className="py-8 text-center text-xs text-slate-400">
                      No jobs found yet. Use Search Jobs to scrape listings.
                    </TableCell>
                  </TableRow>
                ) : (
                  (recent?.jobs ?? []).map(j => (
                    <TableRow key={j.id}>
                      <TableCell>
                        <div className="font-semibold text-xs text-slate-900 dark:text-slate-100">{j.title}</div>
                        <div className="text-[11px] text-slate-500">{j.company} · {j.location}</div>
                      </TableCell>
                      <TableCell>
                        <Badge variant="neutral" size="sm">{j.source}</Badge>
                      </TableCell>
                      <TableCell className="text-xs text-slate-500">{fmtDate(j.created_at)}</TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </CardContent>
        </Card>

        {/* Recent Candidates */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>Recent Resume Uploads</CardTitle>
                <CardDescription>Latest parsed candidate profiles</CardDescription>
              </div>
              <NavLink to="/profile"><Button variant="ghost" size="sm">View All</Button></NavLink>
            </div>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Candidate</TableHead>
                  <TableHead>Role</TableHead>
                  <TableHead>Uploaded</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {isLoading ? <SkeletonRows cols={3} rows={4} /> :
                 (recent?.candidates ?? []).length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={3} className="py-8 text-center text-xs text-slate-400">
                      No resumes uploaded yet. Upload your first resume to get started.
                    </TableCell>
                  </TableRow>
                ) : (
                  (recent?.candidates ?? []).map(c => (
                    <TableRow key={c.id}>
                      <TableCell>
                        <div className="font-semibold text-xs text-slate-900 dark:text-slate-100">{c.full_name || 'Unknown'}</div>
                        <div className="text-[11px] text-slate-500">{c.email || '—'}</div>
                      </TableCell>
                      <TableCell className="text-xs text-slate-600 dark:text-slate-400">{c.primary_role || '—'}</TableCell>
                      <TableCell className="text-xs text-slate-500">{fmtDate(c.created_at)}</TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      </div>

      {/* ── Recent Generated Resumes ─────────────────────────────────────── */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Recent Generated Resumes</CardTitle>
              <CardDescription>AI-tailored DOCX and PDF outputs</CardDescription>
            </div>
            <NavLink to="/generated-resumes"><Button variant="ghost" size="sm">View All</Button></NavLink>
          </div>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Template</TableHead>
                <TableHead>DOCX Path</TableHead>
                <TableHead>PDF Path</TableHead>
                <TableHead>Created</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading ? <SkeletonRows cols={4} rows={3} /> :
               (recent?.generated_resumes ?? []).length === 0 ? (
                <TableRow>
                  <TableCell colSpan={4} className="py-8 text-center text-xs text-slate-400">
                    No generated resumes yet. Run the Planner Agent to create one.
                  </TableCell>
                </TableRow>
              ) : (
                (recent?.generated_resumes ?? []).map(r => (
                  <TableRow key={r.id}>
                    <TableCell>
                      <Badge variant="purple" size="sm">{r.template_name}</Badge>
                    </TableCell>
                    <TableCell className="font-mono text-[11px] text-slate-500 truncate max-w-[160px]">{r.docx_path}</TableCell>
                    <TableCell className="font-mono text-[11px] text-slate-500 truncate max-w-[160px]">{r.pdf_path}</TableCell>
                    <TableCell className="text-xs text-slate-500">{fmtDate(r.created_at)}</TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
};
