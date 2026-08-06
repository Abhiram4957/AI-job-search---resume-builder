import React, { useState } from 'react';
import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { TopNavbar } from './TopNavbar';
import { ErrorBoundary } from '@/components/common/ErrorBoundary';
import { ToastProvider } from '@/providers/ToastProvider';

export const GlobalLayout: React.FC = () => {
  const [isMobileSidebarOpen, setIsMobileSidebarOpen] = useState(false);

  return (
    <ErrorBoundary>
      <div className="min-h-screen bg-slate-50 dark:bg-[#090d16] text-slate-900 dark:text-slate-100 flex flex-col font-sans transition-colors duration-200">
        {/* Ambient background glows */}
        <div className="fixed top-0 left-1/4 w-96 h-96 bg-indigo-500/10 rounded-full blur-3xl pointer-events-none -z-10 animate-pulse-glow" />
        <div className="fixed bottom-0 right-1/4 w-96 h-96 bg-purple-500/10 rounded-full blur-3xl pointer-events-none -z-10 animate-pulse-glow" />

        {/* Sidebar Navigation */}
        <Sidebar
          isMobileOpen={isMobileSidebarOpen}
          onCloseMobile={() => setIsMobileSidebarOpen(false)}
        />

        {/* Main Content Workspace */}
        <div className="flex-1 flex flex-col lg:pl-64 min-h-screen">
          <TopNavbar onToggleMobileSidebar={() => setIsMobileSidebarOpen(true)} />

          <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto space-y-6">
            <Outlet />
          </main>

          {/* Bottom Bar Footer */}
          <footer className="px-6 py-4 border-t border-slate-200/80 dark:border-slate-800/80 text-xs text-slate-500 dark:text-slate-400 flex flex-col sm:flex-row items-center justify-between gap-2">
            <span>AgentHire AI Platform — LangGraph Multi-Agent Architecture</span>
            <div className="flex items-center gap-4">
              <span className="hover:underline cursor-pointer">API Specs</span>
              <span>•</span>
              <span className="hover:underline cursor-pointer">System Status</span>
              <span>•</span>
              <span className="hover:underline cursor-pointer">Docs</span>
            </div>
          </footer>
        </div>

        {/* Toast Container */}
        <ToastProvider />
      </div>
    </ErrorBoundary>
  );
};
