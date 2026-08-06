import React from 'react';
import { cn } from '@/utils/cn';
import { Loader2 } from 'lucide-react';

export interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg' | 'xl';
  text?: string;
  className?: string;
}

export const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({
  size = 'md',
  text,
  className,
}) => {
  const sizes = {
    sm: 'w-4 h-4',
    md: 'w-6 h-6',
    lg: 'w-8 h-8',
    xl: 'w-12 h-12',
  };

  return (
    <div className={cn('flex flex-col items-center justify-center p-4 gap-3', className)}>
      <Loader2 className={cn('animate-spin text-indigo-600 dark:text-indigo-400', sizes[size])} />
      {text && (
        <span className="text-sm font-medium text-slate-600 dark:text-slate-400 animate-pulse">
          {text}
        </span>
      )}
    </div>
  );
};
