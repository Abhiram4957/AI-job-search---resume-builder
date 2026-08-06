import React, { useState, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, Briefcase, MapPin, ExternalLink, RefreshCw, ChevronLeft, ChevronRight, Bot } from 'lucide-react';
import { toast } from 'sonner';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { Input } from '@/components/ui/Input';
import { Skeleton } from '@/components/ui/Skeleton';
import { EmptyState } from '@/components/ui/EmptyState';
import { Modal } from '@/components/ui/Modal';
import { useJobs, useSearchJobs, useAnalyzeJob } from '@/hooks/useApi';

const PAGE_SIZE = 10;

export const JobsPage: React.FC = () => {
  const navigate = useNavigate();
  const [searchOpen, setSearchOpen] = useState(false);
  const [keywords, setKeywords] = useState('');
  const [location, setLocation] = useState('');
  const [maxJobs, setMaxJobs] = useState('10');
  const [filterText, setFilterText] = useState('');
  const [page, setPage] = useState(1);

  const { data: jobs, isLoading, refetch } = useJobs();
  const { mutate: searchJobs, isPending: searching } = useSearchJobs();
  const { mutate: analyzeJob, isPending: analyzing } = useAnalyzeJob();

  const filtered = useMemo(() => {
    if (!jobs) return [];
    const q = filterText.toLowerCase();
    return jobs.filter(j =>
      j.title.toLowerCase().includes(q) ||
      j.company.toLowerCase().includes(q) ||
      (j.location ?? '').toLowerCase().includes(q)
    );
  }, [jobs, filterText]);

  const totalPages = Math.ceil(filtered.length / PAGE_SIZE);
  const paginated = filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

  const handleSearch = () => {
    if (!keywords.trim() || !location.trim()) {
      toast.error('Keywords and location are required.');
      return;
    }
    searchJobs(
      { keywords, location, max_jobs: Number(maxJobs) },
      {
        onSuccess: (result) => {
          toast.success(`Found ${result.jobs_found} jobs, ${result.new_jobs} new.`);
          setSearchOpen(false);
          refetch();
        },
        onError: (err: unknown) => toast.error((err as { message?: string })?.message ?? 'Search failed.'),
      }
    );
  };

  const handleAnalyze = (jobId: string) => {
    analyzeJob(jobId, {
      onSuccess: () => {
        toast.success('Job analyzed!');
        navigate(`/ats-analysis?job_id=${jobId}`);
      },
      onError: (err: unknown) => toast.error((err as { message?: string })?.message ?? 'Analysis failed.'),
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 dark:text-white">Job Board</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">{jobs?.length ?? 0} jobs stored in database</p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" leftIcon={<RefreshCw className="w-4 h-4" />} onClick={() => refetch()}>Refresh</Button>
          <Button variant="primary" leftIcon={<Search className="w-4 h-4" />} onClick={() => setSearchOpen(true)}>
            Search & Scrape Jobs
          </Button>
        </div>
      </div>

      {/* Filter */}
      <Input
        placeholder="Filter by title, company, or location…"
        value={filterText}
        onChange={(e) => { setFilterText(e.target.value); setPage(1); }}
        leftIcon={<Search className="w-4 h-4" />}
      />

      {/* Jobs List */}
      {isLoading ? (
        <div className="space-y-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <Card key={i} className="p-5 space-y-2">
              <Skeleton className="h-4 w-48" />
              <Skeleton className="h-3 w-32" />
            </Card>
          ))}
        </div>
      ) : paginated.length === 0 ? (
        <EmptyState
          title="No jobs found"
          description="Use the Search & Scrape button to pull jobs from job boards."
          actionLabel="Search Jobs"
          onAction={() => setSearchOpen(true)}
          icon={<Briefcase className="w-10 h-10 text-indigo-400" />}
        />
      ) : (
        <div className="space-y-3">
          {paginated.map(job => (
            <Card key={job.id} className="p-5">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div className="space-y-1.5 flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <h3 className="font-semibold text-slate-900 dark:text-slate-100 text-sm">{job.title}</h3>
                    {job.source && <Badge variant="neutral" size="sm">{job.source}</Badge>}
                  </div>
                  <div className="flex items-center gap-3 text-xs text-slate-500 flex-wrap">
                    <span className="flex items-center gap-1"><Briefcase className="w-3 h-3" />{job.company}</span>
                    {job.location && <span className="flex items-center gap-1"><MapPin className="w-3 h-3" />{job.location}</span>}
                    <span>{new Date(job.created_at).toLocaleDateString('en-IN')}</span>
                  </div>
                  {job.description && (
                    <p className="text-xs text-slate-500 dark:text-slate-400 line-clamp-2 leading-relaxed">{job.description}</p>
                  )}
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  {job.apply_url && (
                    <a href={job.apply_url} target="_blank" rel="noopener noreferrer">
                      <Button variant="outline" size="sm" leftIcon={<ExternalLink className="w-3.5 h-3.5" />}>Apply</Button>
                    </a>
                  )}
                  <Button
                    variant="ai"
                    size="sm"
                    leftIcon={<Bot className="w-3.5 h-3.5" />}
                    isLoading={analyzing}
                    onClick={() => handleAnalyze(job.id)}
                  >
                    Analyze
                  </Button>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-3">
          <Button variant="outline" size="sm" leftIcon={<ChevronLeft className="w-4 h-4" />}
            onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}>Prev</Button>
          <span className="text-xs text-slate-500">Page {page} of {totalPages}</span>
          <Button variant="outline" size="sm" leftIcon={<ChevronRight className="w-4 h-4" />}
            onClick={() => setPage(p => Math.min(totalPages, p + 1))} disabled={page === totalPages}>Next</Button>
        </div>
      )}

      {/* Search Modal */}
      <Modal
        isOpen={searchOpen}
        onClose={() => setSearchOpen(false)}
        title="Search & Scrape Jobs"
        description="Pulls jobs from all configured job boards and stores new ones."
        footer={
          <>
            <Button variant="outline" onClick={() => setSearchOpen(false)}>Cancel</Button>
            <Button variant="primary" onClick={handleSearch} isLoading={searching}>Start Scraping</Button>
          </>
        }
      >
        <div className="space-y-4">
          <Input label="Keywords" placeholder="e.g. React Developer" value={keywords} onChange={e => setKeywords(e.target.value)} />
          <Input label="Location" placeholder="e.g. India, Remote" value={location} onChange={e => setLocation(e.target.value)} />
          <Input label="Max Jobs per Source" type="number" value={maxJobs} onChange={e => setMaxJobs(e.target.value)} />
        </div>
      </Modal>
    </div>
  );
};
