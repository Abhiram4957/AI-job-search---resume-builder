import React, { useState } from 'react';
import { useLocation, NavLink } from 'react-router-dom';
import {
  Menu,
  Search,
  Bell,
  Sparkles,
  Command,
  CheckCircle2,
  ChevronDown,
  User,
  Settings,
  LogOut,
} from 'lucide-react';
import { ThemeToggle } from '@/components/theme/ThemeToggle';
import { Button } from '@/components/ui/Button';

interface TopNavbarProps {
  onToggleMobileSidebar: () => void;
}

const pageTitles: Record<string, { title: string; category: string }> = {
  '/': { title: 'Dashboard', category: 'Overview' },
  '/resumes/upload': { title: 'Resume Upload', category: 'Resume Hub' },
  '/profile': { title: 'Candidate Profile', category: 'Overview' },
  '/jobs': { title: 'Job Listings & Search', category: 'Overview' },
  '/ats-analysis': { title: 'ATS Score & Keyword Analysis', category: 'AI Tools' },
  '/resume-optimization': { title: 'AI Resume Tailoring', category: 'AI Tools' },
  '/resume-reviews': { title: 'Resume Reviews & Feedback', category: 'Resume Hub' },
  '/generated-resumes': { title: 'Generated Resume Library', category: 'Resume Hub' },
  '/applications': { title: 'Application Tracker', category: 'Tracking' },
  '/planner-history': { title: 'Multi-Agent Execution Logs', category: 'Orchestrator' },
  '/settings': { title: 'System & API Settings', category: 'Settings' },
};

export const TopNavbar: React.FC<TopNavbarProps> = ({ onToggleMobileSidebar }) => {
  const location = useLocation();
  const [showNotifications, setShowNotifications] = useState(false);
  const [showUserDropdown, setShowUserDropdown] = useState(false);

  const currentPage = pageTitles[location.pathname] || {
    title: 'AgentHire AI Platform',
    category: 'AgentHire',
  };

  return (
    <header className="sticky top-0 z-30 h-16 glass-navbar px-4 lg:px-8 flex items-center justify-between transition-colors">
      {/* Left: Mobile Toggle & Breadcrumbs */}
      <div className="flex items-center gap-3">
        <Button
          variant="ghost"
          size="icon"
          onClick={onToggleMobileSidebar}
          className="lg:hidden w-9 h-9 rounded-xl border border-slate-200 dark:border-slate-800"
        >
          <Menu className="w-5 h-5" />
        </Button>

        <div className="flex flex-col">
          <div className="flex items-center gap-1.5 text-xs text-slate-500 dark:text-slate-400">
            <span>AgentHire</span>
            <span>/</span>
            <span className="font-medium text-slate-700 dark:text-slate-300">
              {currentPage.category}
            </span>
          </div>
          <h1 className="text-base font-bold tracking-tight text-slate-900 dark:text-white">
            {currentPage.title}
          </h1>
        </div>
      </div>

      {/* Center: Search input shortcut */}
      <div className="hidden md:flex items-center relative max-w-sm w-full mx-4">
        <Search className="w-4 h-4 absolute left-3 text-slate-400 pointer-events-none" />
        <input
          type="text"
          placeholder="Search jobs, resumes, workflows..."
          className="w-full h-9 pl-9 pr-12 rounded-xl bg-slate-100/80 dark:bg-slate-900/80 border border-slate-200/80 dark:border-slate-800 text-xs text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/40 transition-all"
        />
        <div className="absolute right-2.5 flex items-center gap-0.5 px-1.5 py-0.5 rounded bg-slate-200/80 dark:bg-slate-800 text-[10px] font-mono text-slate-500 dark:text-slate-400 border border-slate-300 dark:border-slate-700">
          <Command className="w-2.5 h-2.5" />
          <span>K</span>
        </div>
      </div>

      {/* Right Controls */}
      <div className="flex items-center gap-2 sm:gap-3">
        {/* System Status Pill */}
        <div className="hidden xl:flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-600 dark:text-emerald-400 text-xs font-medium">
          <CheckCircle2 className="w-3.5 h-3.5" />
          <span>AI Engine Online</span>
        </div>

        {/* Quick Action Sparkle Button */}
        <NavLink to="/resume-optimization">
          <Button
            variant="ai"
            size="sm"
            leftIcon={<Sparkles className="w-3.5 h-3.5" />}
            className="hidden sm:inline-flex"
          >
            Optimize Resume
          </Button>
        </NavLink>

        {/* Theme Toggle */}
        <ThemeToggle />

        {/* Notification Bell */}
        <div className="relative">
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setShowNotifications(!showNotifications)}
            className="w-9 h-9 rounded-xl border border-slate-200 dark:border-slate-800 relative"
          >
            <Bell className="w-4 h-4 text-slate-600 dark:text-slate-300" />
            <span className="absolute top-2 right-2 w-2 h-2 rounded-full bg-indigo-500" />
          </Button>

          {/* Notification Popover */}
          {showNotifications && (
            <div className="absolute right-0 mt-2 w-80 rounded-2xl glass-panel p-4 shadow-2xl z-50 border border-slate-200 dark:border-slate-800 animate-in fade-in duration-200">
              <div className="flex items-center justify-between pb-2 border-b border-slate-100 dark:border-slate-800">
                <span className="text-xs font-semibold text-slate-900 dark:text-white">
                  System Alerts
                </span>
                <span className="text-[10px] text-indigo-500 font-medium cursor-pointer">
                  Mark all read
                </span>
              </div>
              <div className="space-y-3 pt-3">
                <div className="p-2.5 rounded-xl bg-indigo-50/50 dark:bg-indigo-500/10 border border-indigo-100 dark:border-indigo-500/20 text-xs space-y-1">
                  <div className="font-semibold text-slate-900 dark:text-slate-100 flex items-center justify-between">
                    <span>LangGraph Execution Finished</span>
                    <span className="text-[10px] text-slate-400">2m ago</span>
                  </div>
                  <p className="text-slate-600 dark:text-slate-400">
                    Full optimization finished for Senior React Developer application.
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Profile Dropdown */}
        <div className="relative">
          <button
            onClick={() => setShowUserDropdown(!showUserDropdown)}
            className="flex items-center gap-2 p-1 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800/60 transition-colors focus:outline-none"
          >
            <div className="w-8 h-8 rounded-xl bg-indigo-600 text-white font-bold text-xs flex items-center justify-center shadow-sm">
              AG
            </div>
            <ChevronDown className="w-3.5 h-3.5 text-slate-400 hidden sm:block" />
          </button>

          {showUserDropdown && (
            <div className="absolute right-0 mt-2 w-48 rounded-2xl glass-panel p-2 shadow-2xl z-50 border border-slate-200 dark:border-slate-800">
              <div className="px-3 py-2 border-b border-slate-100 dark:border-slate-800">
                <div className="text-xs font-semibold text-slate-900 dark:text-white">
                  Abhiram G.
                </div>
                <div className="text-[10px] text-slate-500 dark:text-slate-400">
                  abhiram@agenthire.ai
                </div>
              </div>
              <div className="py-1">
                <NavLink
                  to="/profile"
                  onClick={() => setShowUserDropdown(false)}
                  className="flex items-center gap-2 px-3 py-2 text-xs rounded-lg text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800"
                >
                  <User className="w-3.5 h-3.5" />
                  Profile
                </NavLink>
                <NavLink
                  to="/settings"
                  onClick={() => setShowUserDropdown(false)}
                  className="flex items-center gap-2 px-3 py-2 text-xs rounded-lg text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800"
                >
                  <Settings className="w-3.5 h-3.5" />
                  Settings
                </NavLink>
              </div>
              <div className="pt-1 border-t border-slate-100 dark:border-slate-800">
                <button
                  onClick={() => setShowUserDropdown(false)}
                  className="w-full flex items-center gap-2 px-3 py-2 text-xs rounded-lg text-rose-600 dark:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-500/10"
                >
                  <LogOut className="w-3.5 h-3.5" />
                  Sign Out
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
