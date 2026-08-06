import React from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { cn } from '@/utils/cn';
import {
  LayoutDashboard,
  UploadCloud,
  User,
  Briefcase,
  FileCheck,
  Wand2,
  Star,
  FileText,
  Send,
  History,
  Settings,
  Sparkles,
  Bot,
  ChevronRight,
  X,
} from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';

export interface NavGroup {
  label: string;
  items: {
    name: string;
    path: string;
    icon: React.ReactNode;
    badge?: string;
    isAi?: boolean;
  }[];
}

const navGroups: NavGroup[] = [
  {
    label: 'Overview',
    items: [
      { name: 'Dashboard', path: '/', icon: <LayoutDashboard className="w-4 h-4" /> },
      { name: 'Candidate Profile', path: '/profile', icon: <User className="w-4 h-4" /> },
      { name: 'Jobs', path: '/jobs', icon: <Briefcase className="w-4 h-4" /> },
    ],
  },
  {
    label: 'AI Automation',
    items: [
      { name: 'ATS Analysis', path: '/ats-analysis', icon: <FileCheck className="w-4 h-4" />, badge: 'AI', isAi: true },
      { name: 'Resume Optimization', path: '/resume-optimization', icon: <Wand2 className="w-4 h-4" />, isAi: true },
      { name: 'Planner History', path: '/planner-history', icon: <History className="w-4 h-4" />, badge: 'Orchestrator' },
    ],
  },
  {
    label: 'Resume Hub',
    items: [
      { name: 'Resume Upload', path: '/resumes/upload', icon: <UploadCloud className="w-4 h-4" /> },
      { name: 'Resume Reviews', path: '/resume-reviews', icon: <Star className="w-4 h-4" /> },
      { name: 'Generated Resumes', path: '/generated-resumes', icon: <FileText className="w-4 h-4" /> },
    ],
  },
  {
    label: 'Tracking & System',
    items: [
      { name: 'Applications', path: '/applications', icon: <Send className="w-4 h-4" /> },
      { name: 'Settings', path: '/settings', icon: <Settings className="w-4 h-4" /> },
    ],
  },
];

interface SidebarProps {
  isMobileOpen?: boolean;
  onCloseMobile?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ isMobileOpen, onCloseMobile }) => {
  const location = useLocation();

  return (
    <>
      {/* Mobile Backdrop */}
      {isMobileOpen && (
        <div
          onClick={onCloseMobile}
          className="fixed inset-0 z-40 bg-slate-950/60 backdrop-blur-sm lg:hidden"
        />
      )}

      <aside
        className={cn(
          'fixed top-0 bottom-0 left-0 z-40 w-64 glass-sidebar flex flex-col transition-transform duration-300 ease-in-out lg:translate-x-0',
          isMobileOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        )}
      >
        {/* Brand Header */}
        <div className="h-16 px-6 flex items-center justify-between border-b border-slate-200/80 dark:border-slate-800/80">
          <NavLink to="/" className="flex items-center gap-2.5 group">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-indigo-600 via-purple-600 to-pink-500 p-0.5 shadow-md shadow-indigo-500/20 group-hover:scale-105 transition-transform">
              <div className="w-full h-full bg-slate-950 rounded-[10px] flex items-center justify-center">
                <Bot className="w-5 h-5 text-indigo-400" />
              </div>
            </div>
            <div className="flex flex-col">
              <span className="font-bold text-base tracking-tight text-slate-900 dark:text-white flex items-center gap-1">
                AgentHire
                <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-indigo-500/10 text-indigo-500 dark:text-indigo-400 border border-indigo-500/20">
                  v1.0
                </span>
              </span>
              <span className="text-[11px] text-slate-500 dark:text-slate-400 font-medium">
                AI Job Search OS
              </span>
            </div>
          </NavLink>

          {onCloseMobile && (
            <Button
              variant="ghost"
              size="icon"
              onClick={onCloseMobile}
              className="lg:hidden w-8 h-8 rounded-lg"
            >
              <X className="w-4 h-4" />
            </Button>
          )}
        </div>

        {/* Agent Active Banner */}
        <div className="mx-4 mt-4 p-3 rounded-xl bg-gradient-to-r from-indigo-500/10 via-purple-500/10 to-pink-500/10 border border-indigo-500/20 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="relative flex h-2.5 w-2.5">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500"></span>
            </span>
            <span className="text-xs font-semibold text-slate-800 dark:text-slate-200">
              LangGraph Orchestrator
            </span>
          </div>
          <Sparkles className="w-3.5 h-3.5 text-purple-500 animate-pulse" />
        </div>

        {/* Navigation Links */}
        <nav className="flex-1 overflow-y-auto px-4 py-4 space-y-6">
          {navGroups.map((group) => (
            <div key={group.label} className="space-y-1">
              <div className="px-3 text-[11px] font-semibold uppercase tracking-wider text-slate-400 dark:text-slate-500 mb-2">
                {group.label}
              </div>
              {group.items.map((item) => {
                const isActive =
                  item.path === '/'
                    ? location.pathname === '/'
                    : location.pathname.startsWith(item.path);

                return (
                  <NavLink
                    key={item.path}
                    to={item.path}
                    onClick={() => onCloseMobile && onCloseMobile()}
                    className={cn(
                      'group flex items-center justify-between px-3 py-2.2 rounded-xl text-sm font-medium transition-all duration-150',
                      isActive
                        ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/25 dark:bg-indigo-600 dark:text-white'
                        : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-100 hover:bg-slate-100 dark:hover:bg-slate-800/60'
                    )}
                  >
                    <div className="flex items-center gap-3">
                      <span
                        className={cn(
                          'transition-colors',
                          isActive
                            ? 'text-white'
                            : item.isAi
                            ? 'text-purple-500 dark:text-purple-400 group-hover:scale-110 transition-transform'
                            : 'text-slate-500 dark:text-slate-400 group-hover:text-slate-900 dark:group-hover:text-slate-200'
                        )}
                      >
                        {item.icon}
                      </span>
                      <span>{item.name}</span>
                    </div>

                    <div className="flex items-center gap-1.5">
                      {item.badge && (
                        <Badge
                          variant={isActive ? 'purple' : 'neutral'}
                          size="sm"
                          className={cn(
                            isActive && 'bg-white/20 text-white border-white/20'
                          )}
                        >
                          {item.badge}
                        </Badge>
                      )}
                      {isActive && <ChevronRight className="w-3.5 h-3.5 opacity-80" />}
                    </div>
                  </NavLink>
                );
              })}
            </div>
          ))}
        </nav>

        {/* User Card in Sidebar Footer */}
        <div className="p-4 border-t border-slate-200/80 dark:border-slate-800/80">
          <div className="p-3 rounded-xl bg-slate-100/70 dark:bg-slate-900/70 border border-slate-200 dark:border-slate-800/80 flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-indigo-500 to-purple-500 text-white font-semibold text-xs flex items-center justify-center shadow-sm">
                AG
              </div>
              <div className="flex flex-col truncate">
                <span className="text-xs font-semibold text-slate-800 dark:text-slate-200 truncate">
                  Abhiram G.
                </span>
                <span className="text-[10px] text-slate-500 dark:text-slate-400 truncate">
                  Software Engineer
                </span>
              </div>
            </div>
            <div className="w-2 h-2 rounded-full bg-emerald-500" title="Online" />
          </div>
        </div>
      </aside>
    </>
  );
};
