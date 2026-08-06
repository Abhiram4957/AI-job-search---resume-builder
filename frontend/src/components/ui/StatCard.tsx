import React from 'react';
import { Card } from './Card';
import { cn } from '@/utils/cn';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

export interface StatCardProps {
  title: string;
  value: string | number;
  change?: string | number;
  changeType?: 'positive' | 'negative' | 'neutral';
  changeLabel?: string;
  icon?: React.ReactNode;
  description?: string;
  className?: string;
  iconBgColor?: string;
}

export const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  change,
  changeType = 'positive',
  changeLabel = 'vs last month',
  icon,
  description,
  className,
  iconBgColor = 'bg-indigo-500/10 text-indigo-600 dark:text-indigo-400',
}) => {
  return (
    <Card className={cn('p-5 flex flex-col justify-between relative overflow-hidden', className)}>
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
          {title}
        </span>
        {icon && (
          <div className={cn('p-2.5 rounded-xl flex items-center justify-center', iconBgColor)}>
            {icon}
          </div>
        )}
      </div>

      <div className="mt-4 mb-2">
        <div className="text-2xl lg:text-3xl font-bold tracking-tight text-slate-900 dark:text-white">
          {value}
        </div>
      </div>

      {(change !== undefined || description) && (
        <div className="flex items-center text-xs space-x-1.5 mt-1">
          {change !== undefined && (
            <span
              className={cn(
                'inline-flex items-center font-semibold px-1.5 py-0.5 rounded-md',
                changeType === 'positive' && 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400',
                changeType === 'negative' && 'bg-rose-500/10 text-rose-600 dark:text-rose-400',
                changeType === 'neutral' && 'bg-slate-500/10 text-slate-600 dark:text-slate-400'
              )}
            >
              {changeType === 'positive' && <TrendingUp className="w-3 h-3 mr-1" />}
              {changeType === 'negative' && <TrendingDown className="w-3 h-3 mr-1" />}
              {changeType === 'neutral' && <Minus className="w-3 h-3 mr-1" />}
              {change}
            </span>
          )}
          <span className="text-slate-500 dark:text-slate-400">
            {changeLabel || description}
          </span>
        </div>
      )}
    </Card>
  );
};
