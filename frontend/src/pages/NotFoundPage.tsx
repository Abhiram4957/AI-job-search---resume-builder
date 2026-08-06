import React from 'react';
import { NavLink } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { Home, ArrowLeft, Bot } from 'lucide-react';

export const NotFoundPage: React.FC = () => {
  return (
    <div className="min-h-[70vh] flex items-center justify-center p-6 text-center">
      <div className="max-w-md w-full glass-panel p-8 sm:p-12 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-2xl relative overflow-hidden">
        <div className="absolute top-0 right-0 -mt-8 -mr-8 w-40 h-40 bg-indigo-500/10 rounded-full blur-2xl pointer-events-none" />

        <div className="w-16 h-16 rounded-2xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-500 flex items-center justify-center mx-auto mb-6">
          <Bot className="w-8 h-8 animate-bounce" />
        </div>

        <h1 className="text-5xl font-extrabold tracking-tight text-slate-900 dark:text-white mb-2">
          404
        </h1>
        <h2 className="text-lg font-semibold text-slate-800 dark:text-slate-200 mb-3">
          Page Not Found
        </h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mb-8 leading-relaxed">
          The agent route you requested does not exist or has been moved to another pipeline node.
        </p>

        <div className="flex items-center justify-center gap-3">
          <NavLink to="/">
            <Button variant="primary" leftIcon={<Home className="w-4 h-4" />}>
              Back to Dashboard
            </Button>
          </NavLink>
        </div>
      </div>
    </div>
  );
};
