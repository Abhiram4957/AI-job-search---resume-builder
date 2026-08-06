import React, { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  User, Mail, Phone, MapPin, FileText, Star, Briefcase,
  GraduationCap, Award, Lightbulb, Link, Code, ChevronRight,
} from 'lucide-react';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Badge } from '@/components/ui/Badge';
import { Skeleton } from '@/components/ui/Skeleton';
import { EmptyState } from '@/components/ui/EmptyState';
import { useCandidates, useCandidate } from '@/hooks/useApi';

function Section({ title, icon, children }: { title: string; icon: React.ReactNode; children: React.ReactNode }) {
  return (
    <Card className="p-5 space-y-3">
      <div className="flex items-center gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
        <span className="text-indigo-500">{icon}</span>
        <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">{title}</h3>
      </div>
      {children}
    </Card>
  );
}

function TagList({ items, variant = 'neutral' }: { items: string[]; variant?: 'neutral' | 'purple' | 'success' }) {
  if (!items.length) return <p className="text-xs text-slate-400">No data extracted.</p>;
  return (
    <div className="flex flex-wrap gap-2">
      {items.map((item, i) => (
        <Badge key={i} variant={variant} size="sm">{item}</Badge>
      ))}
    </div>
  );
}

function BulletList({ items }: { items: string[] }) {
  if (!items.length) return <p className="text-xs text-slate-400">No data extracted.</p>;
  return (
    <ul className="space-y-1.5">
      {items.map((item, i) => (
        <li key={i} className="flex items-start gap-2 text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
          <ChevronRight className="w-3.5 h-3.5 text-indigo-400 mt-0.5 shrink-0" />
          <span>{item}</span>
        </li>
      ))}
    </ul>
  );
}

export const CandidateProfilePage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const idFromQuery = searchParams.get('id') ?? '';

  const { data: candidates, isLoading: listLoading } = useCandidates();
  const [selectedId, setSelectedId] = useState(idFromQuery);

  const activeId = selectedId || candidates?.[0]?.id || '';
  const { data: profile, isLoading: profileLoading, isError } = useCandidate(activeId);

  const isLoading = listLoading || profileLoading;

  if (!listLoading && !candidates?.length) {
    return (
      <EmptyState
        title="No Candidates Found"
        description="Upload a resume first to create your candidate profile."
        actionLabel="Upload Resume"
        onAction={() => window.location.href = '/resumes/upload'}
        icon={<User className="w-10 h-10 text-indigo-400" />}
      />
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 dark:text-white">Candidate Profile</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">AI-extracted resume data</p>
        </div>
        {/* Candidate Selector */}
        {(candidates?.length ?? 0) > 1 && (
          <select
            className="text-sm border border-slate-200 dark:border-slate-700 rounded-xl px-3 py-2 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100"
            value={activeId}
            onChange={e => setSelectedId(e.target.value)}
          >
            {candidates!.map(c => (
              <option key={c.id} value={c.id}>{c.full_name || c.id}</option>
            ))}
          </select>
        )}
      </div>

      {isLoading ? (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Card className="p-5 space-y-3">
            {Array.from({ length: 5 }).map((_, i) => <Skeleton key={i} className="h-4 w-full" />)}
          </Card>
          <div className="lg:col-span-2 space-y-4">
            {Array.from({ length: 4 }).map((_, i) => (
              <Card key={i} className="p-5 space-y-2">
                <Skeleton className="h-4 w-32" />
                <Skeleton className="h-3 w-full" />
                <Skeleton className="h-3 w-3/4" />
              </Card>
            ))}
          </div>
        </div>
      ) : isError || !profile ? (
        <EmptyState title="Profile not found" description="Select a valid candidate or upload a new resume." icon={<User className="w-10 h-10" />} />
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left column — identity */}
          <div className="space-y-4">
            <Card className="p-5 space-y-4">
              <div className="flex items-center gap-3">
                <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center text-white text-xl font-bold shrink-0">
                  {profile.full_name?.[0] ?? '?'}
                </div>
                <div>
                  <h3 className="font-bold text-slate-900 dark:text-slate-100">{profile.full_name || 'Unknown'}</h3>
                  <p className="text-xs text-slate-500">{profile.primary_role ?? 'Software Engineer'}</p>
                </div>
              </div>
              <div className="space-y-2 pt-2 border-t border-slate-100 dark:border-slate-800">
                {[
                  { icon: <Mail className="w-3.5 h-3.5" />, val: profile.email },
                  { icon: <Phone className="w-3.5 h-3.5" />, val: profile.phone },
                  { icon: <MapPin className="w-3.5 h-3.5" />, val: profile.location },
                ].map((row, i) => row.val && (
                  <div key={i} className="flex items-center gap-2 text-xs text-slate-600 dark:text-slate-400">
                    <span className="text-slate-400">{row.icon}</span>
                    {row.val}
                  </div>
                ))}
              </div>
            </Card>

            {profile.links.length > 0 && (
              <Section title="Links" icon={<Link className="w-4 h-4" />}>
                <div className="space-y-1">
                  {profile.links.map((link, i) => (
                    <a key={i} href={link} target="_blank" rel="noopener noreferrer"
                      className="block text-xs text-indigo-500 hover:underline truncate">{link}</a>
                  ))}
                </div>
              </Section>
            )}

            <Section title="Skills" icon={<Code className="w-4 h-4" />}>
              <TagList items={profile.skills} variant="purple" />
            </Section>

            <Section title="Certifications" icon={<Award className="w-4 h-4" />}>
              <TagList items={profile.certifications} variant="success" />
            </Section>
          </div>

          {/* Right column — detail */}
          <div className="lg:col-span-2 space-y-4">
            <Section title="Work Experience" icon={<Briefcase className="w-4 h-4" />}>
              <BulletList items={profile.experience} />
            </Section>
            <Section title="Education" icon={<GraduationCap className="w-4 h-4" />}>
              <BulletList items={profile.education} />
            </Section>
            <Section title="Projects" icon={<Lightbulb className="w-4 h-4" />}>
              <BulletList items={profile.projects} />
            </Section>
            <Section title="Achievements" icon={<Star className="w-4 h-4" />}>
              <BulletList items={profile.achievements} />
            </Section>

            {profile.resume_file_path && (
              <Card className="p-4">
                <div className="flex items-center gap-3 text-xs text-slate-600 dark:text-slate-400">
                  <FileText className="w-4 h-4 text-indigo-500" />
                  <div>
                    <span className="font-semibold text-slate-900 dark:text-slate-100">Resume File: </span>
                    <span className="font-mono">{profile.resume_file_path}</span>
                  </div>
                </div>
              </Card>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
