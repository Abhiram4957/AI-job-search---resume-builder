import React from 'react';
import { Toaster as SonnerToaster } from 'sonner';
import { useTheme } from '@/context/ThemeContext';

export const ToastProvider: React.FC = () => {
  const { isDark } = useTheme();

  return (
    <SonnerToaster
      theme={isDark ? 'dark' : 'light'}
      position="top-right"
      richColors
      closeButton
      toastOptions={{
        className: 'font-sans rounded-xl border border-slate-200 dark:border-slate-800 shadow-xl',
        style: {
          background: isDark ? '#0f172a' : '#ffffff',
          color: isDark ? '#f8fafc' : '#0f172a',
        },
      }}
    />
  );
};
