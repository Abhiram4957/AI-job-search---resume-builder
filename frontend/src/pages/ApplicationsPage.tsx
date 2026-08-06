import React, { useState, useMemo } from 'react';
import { Plus, Search, Filter, Trash2, Edit3, Send, CheckCircle, Clock, XCircle, FileText } from 'lucide-react';
import { toast } from 'sonner';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { Input } from '@/components/ui/Input';
import { Table, TableHeader, TableBody, TableHead, TableRow, TableCell } from '@/components/ui/Table';
import { Skeleton } from '@/components/ui/Skeleton';
import { EmptyState } from '@/components/ui/EmptyState';
import { Modal } from '@/components/ui/Modal';
import { StatCard } from '@/components/ui/StatCard';
import {
  useApplications,
  useApplicationAnalytics,
  useCreateApplication,
  useUpdateApplication,
  useDeleteApplication,
  useJobs,
  useCandidates,
} from '@/hooks/useApi';
import type { ApplicationStatus, ApplicationCreate, ApplicationRead } from '@/types';

const ALL_STATUSES: ApplicationStatus[] = [
  'Saved', 'Applied', 'Viewed', 'Shortlisted', 'Interview Scheduled', 'Rejected', 'Offer Received', 'Accepted', 'Withdrawn',
];

const STATUS_VARIANTS: Record<ApplicationStatus, 'neutral' | 'info' | 'purple' | 'success' | 'warning' | 'error' | 'danger'> = {
  Saved: 'neutral',
  Applied: 'info',
  Viewed: 'purple',
  Shortlisted: 'purple',
  'Interview Scheduled': 'info',
  Rejected: 'error',
  'Offer Received': 'success',
  Accepted: 'success',
  Withdrawn: 'neutral',
};

export const ApplicationsPage: React.FC = () => {
  const { data: applications, isLoading, refetch } = useApplications();
  const { data: analytics, isLoading: analyticsLoading } = useApplicationAnalytics();
  const { data: jobs } = useJobs();
  const { data: candidates } = useCandidates();

  const { mutate: createApp, isPending: creating } = useCreateApplication();
  const { mutate: updateApp, isPending: updating } = useUpdateApplication();
  const { mutate: deleteApp, isPending: deleting } = useDeleteApplication();

  // Filters & search
  const [filterStatus, setFilterStatus] = useState<string>('ALL');
  const [searchQuery, setSearchQuery] = useState('');

  // Modal states
  const [createModalOpen, setCreateModalOpen] = useState(false);
  const [editModalOpen, setEditModalOpen] = useState(false);
  const [editingApp, setEditingApp] = useState<ApplicationRead | null>(null);

  // New Application Form
  const [formCandidateId, setFormCandidateId] = useState('');
  const [formJobId, setFormJobId] = useState('');
  const [formStatus, setFormStatus] = useState<ApplicationStatus>('Saved');
  const [formNotes, setFormNotes] = useState('');
  const [formRecruiterName, setFormRecruiterName] = useState('');
  const [formRecruiterEmail, setFormRecruiterEmail] = useState('');

  // Filtering applications
  const filteredApps = useMemo(() => {
    if (!applications) return [];
    return applications.filter(app => {
      const matchStatus = filterStatus === 'ALL' || app.application_status === filterStatus;
      const job = jobs?.find(j => j.id === app.job_id);
      const q = searchQuery.toLowerCase();
      const matchQuery =
        !q ||
        app.application_status.toLowerCase().includes(q) ||
        (app.notes ?? '').toLowerCase().includes(q) ||
        (job?.title ?? '').toLowerCase().includes(q) ||
        (job?.company ?? '').toLowerCase().includes(q);
      return matchStatus && matchQuery;
    });
  }, [applications, filterStatus, searchQuery, jobs]);

  // Create handler
  const handleCreate = () => {
    const candidateId = formCandidateId || candidates?.[0]?.id;
    const jobId = formJobId || jobs?.[0]?.id;
    if (!candidateId || !jobId) {
      toast.error('Candidate and Job selection are required.');
      return;
    }
    const payload: ApplicationCreate = {
      candidate_id: candidateId,
      job_id: jobId,
      application_status: formStatus,
      notes: formNotes || null,
      recruiter_name: formRecruiterName || null,
      recruiter_email: formRecruiterEmail || null,
      application_date: formStatus === 'Applied' ? new Date().toISOString() : null,
    };
    createApp(payload, {
      onSuccess: () => {
        toast.success('Application created!');
        setCreateModalOpen(false);
        setFormNotes('');
      },
      onError: (err: unknown) => toast.error((err as { message?: string })?.message ?? 'Creation failed.'),
    });
  };

  // Update handler
  const handleUpdate = () => {
    if (!editingApp) return;
    updateApp(
      {
        id: editingApp.id,
        payload: {
          application_status: formStatus,
          notes: formNotes || null,
          recruiter_name: formRecruiterName || null,
          recruiter_email: formRecruiterEmail || null,
        },
      },
      {
        onSuccess: () => {
          toast.success('Application updated!');
          setEditModalOpen(false);
          setEditingApp(null);
        },
        onError: (err: unknown) => toast.error((err as { message?: string })?.message ?? 'Update failed.'),
      }
    );
  };

  // Delete handler
  const handleDelete = (id: string) => {
    if (confirm('Are you sure you want to delete this application?')) {
      deleteApp(id, {
        onSuccess: () => toast.success('Application deleted.'),
        onError: (err: unknown) => toast.error((err as { message?: string })?.message ?? 'Deletion failed.'),
      });
    }
  };

  const openEdit = (app: ApplicationRead) => {
    setEditingApp(app);
    setFormStatus(app.application_status);
    setFormNotes(app.notes || '');
    setFormRecruiterName(app.recruiter_name || '');
    setFormRecruiterEmail(app.recruiter_email || '');
    setEditModalOpen(true);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 dark:text-white">Application Tracker</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">Manage and track your job applications</p>
        </div>
        <Button variant="primary" leftIcon={<Plus className="w-4 h-4" />} onClick={() => setCreateModalOpen(true)}>
          New Application
        </Button>
      </div>

      {/* Analytics Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-3">
        {analyticsLoading ? (
          Array.from({ length: 8 }).map((_, i) => (
            <Card key={i} className="p-3 space-y-2">
              <Skeleton className="h-3 w-16" />
              <Skeleton className="h-6 w-10" />
            </Card>
          ))
        ) : (
          <>
            <StatCard title="Total" value={String(analytics?.total ?? 0)} icon={<Send className="w-4 h-4" />} />
            <StatCard title="Applied" value={String(analytics?.applied ?? 0)} icon={<Clock className="w-4 h-4" />} iconBgColor="bg-sky-500/10 text-sky-500" />
            <StatCard title="Shortlisted" value={String(analytics?.shortlisted ?? 0)} icon={<CheckCircle className="w-4 h-4" />} iconBgColor="bg-purple-500/10 text-purple-500" />
            <StatCard title="Interviews" value={String(analytics?.interviews ?? 0)} icon={<Clock className="w-4 h-4" />} iconBgColor="bg-indigo-500/10 text-indigo-500" />
            <StatCard title="Offers" value={String(analytics?.offers ?? 0)} icon={<CheckCircle className="w-4 h-4" />} iconBgColor="bg-emerald-500/10 text-emerald-500" />
            <StatCard title="Rejected" value={String(analytics?.rejected ?? 0)} icon={<XCircle className="w-4 h-4" />} iconBgColor="bg-rose-500/10 text-rose-500" />
            <StatCard title="Interview %" value={`${(analytics?.interview_rate ?? 0).toFixed(0)}%`} icon={<Clock className="w-4 h-4" />} />
            <StatCard title="Offer %" value={`${(analytics?.acceptance_rate ?? 0).toFixed(0)}%`} icon={<CheckCircle className="w-4 h-4" />} />
          </>
        )}
      </div>

      {/* Filters & Search */}
      <Card className="p-4 flex flex-col sm:flex-row items-center gap-3">
        <div className="w-full sm:w-72">
          <Input
            placeholder="Search company, job title, notes…"
            value={searchQuery}
            onChange={e => setSearchQuery(e.target.value)}
            leftIcon={<Search className="w-4 h-4" />}
          />
        </div>
        <div className="flex items-center gap-2 overflow-x-auto w-full pb-1 sm:pb-0">
          <Button
            variant={filterStatus === 'ALL' ? 'primary' : 'outline'}
            size="sm"
            onClick={() => setFilterStatus('ALL')}
          >
            All ({applications?.length ?? 0})
          </Button>
          {ALL_STATUSES.map(s => {
            const count = applications?.filter(a => a.application_status === s).length ?? 0;
            if (count === 0 && filterStatus !== s) return null;
            return (
              <Button
                key={s}
                variant={filterStatus === s ? 'primary' : 'outline'}
                size="sm"
                onClick={() => setFilterStatus(s)}
              >
                {s} ({count})
              </Button>
            );
          })}
        </div>
      </Card>

      {/* Table */}
      <Card>
        <CardContent className="p-0">
          {isLoading ? (
            <div className="p-6 space-y-3">
              {Array.from({ length: 5 }).map((_, i) => <Skeleton key={i} className="h-10 w-full" />)}
            </div>
          ) : filteredApps.length === 0 ? (
            <EmptyState
              title="No applications found"
              description="Click 'New Application' to start tracking your job submissions."
              actionLabel="New Application"
              onAction={() => setCreateModalOpen(true)}
              icon={<Send className="w-10 h-10 text-indigo-400" />}
            />
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Job & Company</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Recruiter</TableHead>
                  <TableHead>Dates</TableHead>
                  <TableHead>Notes</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredApps.map(app => {
                  const job = jobs?.find(j => j.id === app.job_id);
                  return (
                    <TableRow key={app.id}>
                      <TableCell>
                        <div className="font-semibold text-xs text-slate-900 dark:text-slate-100">{job?.title || 'Unknown Job'}</div>
                        <div className="text-[11px] text-slate-500">{job?.company || 'Company'}</div>
                      </TableCell>
                      <TableCell>
                        <Badge variant={STATUS_VARIANTS[app.application_status] || 'neutral'} size="sm">
                          {app.application_status}
                        </Badge>
                      </TableCell>
                      <TableCell className="text-xs text-slate-600 dark:text-slate-400">
                        {app.recruiter_name || '—'}
                        {app.recruiter_email && <div className="text-[10px] text-slate-400">{app.recruiter_email}</div>}
                      </TableCell>
                      <TableCell className="text-xs text-slate-500">
                        {app.application_date ? new Date(app.application_date).toLocaleDateString('en-IN') : '—'}
                      </TableCell>
                      <TableCell className="text-xs text-slate-500 max-w-[150px] truncate">{app.notes || '—'}</TableCell>
                      <TableCell className="text-right space-x-1">
                        <Button variant="ghost" size="sm" onClick={() => openEdit(app)}><Edit3 className="w-3.5 h-3.5" /></Button>
                        <Button variant="ghost" size="sm" onClick={() => handleDelete(app.id)} disabled={deleting}>
                          <Trash2 className="w-3.5 h-3.5 text-rose-500" />
                        </Button>
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {/* Create Modal */}
      <Modal
        isOpen={createModalOpen}
        onClose={() => setCreateModalOpen(false)}
        title="Add New Application"
        description="Track a job application in the database."
        footer={
          <>
            <Button variant="outline" onClick={() => setCreateModalOpen(false)}>Cancel</Button>
            <Button variant="primary" onClick={handleCreate} isLoading={creating}>Create</Button>
          </>
        }
      >
        <div className="space-y-3">
          <div>
            <label className="text-xs font-medium text-slate-600 dark:text-slate-400">Job</label>
            <select
              className="w-full text-sm border border-slate-200 dark:border-slate-700 rounded-xl px-3 py-2 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 mt-1"
              value={formJobId}
              onChange={e => setFormJobId(e.target.value)}
            >
              {(jobs ?? []).map(j => <option key={j.id} value={j.id}>{j.title} — {j.company}</option>)}
            </select>
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600 dark:text-slate-400">Candidate Profile</label>
            <select
              className="w-full text-sm border border-slate-200 dark:border-slate-700 rounded-xl px-3 py-2 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 mt-1"
              value={formCandidateId}
              onChange={e => setFormCandidateId(e.target.value)}
            >
              {(candidates ?? []).map(c => <option key={c.id} value={c.id}>{c.full_name || c.id}</option>)}
            </select>
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600 dark:text-slate-400">Status</label>
            <select
              className="w-full text-sm border border-slate-200 dark:border-slate-700 rounded-xl px-3 py-2 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 mt-1"
              value={formStatus}
              onChange={e => setFormStatus(e.target.value as ApplicationStatus)}
            >
              {ALL_STATUSES.map(s => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <Input label="Recruiter Name" placeholder="John Doe" value={formRecruiterName} onChange={e => setFormRecruiterName(e.target.value)} />
          <Input label="Recruiter Email" placeholder="john@company.com" value={formRecruiterEmail} onChange={e => setFormRecruiterEmail(e.target.value)} />
          <Input label="Notes" placeholder="Referral from team member…" value={formNotes} onChange={e => setFormNotes(e.target.value)} />
        </div>
      </Modal>

      {/* Edit Modal */}
      <Modal
        isOpen={editModalOpen}
        onClose={() => setEditModalOpen(false)}
        title="Update Application"
        description="Change status or add notes."
        footer={
          <>
            <Button variant="outline" onClick={() => setEditModalOpen(false)}>Cancel</Button>
            <Button variant="primary" onClick={handleUpdate} isLoading={updating}>Save Changes</Button>
          </>
        }
      >
        <div className="space-y-3">
          <div>
            <label className="text-xs font-medium text-slate-600 dark:text-slate-400">Status</label>
            <select
              className="w-full text-sm border border-slate-200 dark:border-slate-700 rounded-xl px-3 py-2 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 mt-1"
              value={formStatus}
              onChange={e => setFormStatus(e.target.value as ApplicationStatus)}
            >
              {ALL_STATUSES.map(s => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <Input label="Recruiter Name" value={formRecruiterName} onChange={e => setFormRecruiterName(e.target.value)} />
          <Input label="Recruiter Email" value={formRecruiterEmail} onChange={e => setFormRecruiterEmail(e.target.value)} />
          <Input label="Notes" value={formNotes} onChange={e => setFormNotes(e.target.value)} />
        </div>
      </Modal>
    </div>
  );
};
