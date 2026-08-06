import React from 'react';
import { useTheme } from '@/context/ThemeContext';
import { Sun, Moon, Laptop } from 'lucide-react';
import { Button } from '@/components/ui/Button';

export const ThemeToggle: React.FC = () => {
  const { theme, setTheme } = useTheme();

  const cycleTheme = () => {
    if (theme === 'light') setTheme('dark');
    else if (theme === 'dark') setTheme('system');
    else setTheme('light');
  };

  return (
    <Button
      variant="ghost"
      size="icon"
      onClick={cycleTheme}
      title={`Theme: ${theme.toUpperCase()} (Click to toggle)`}
      className="w-9 h-9 rounded-xl border border-slate-200/80 dark:border-slate-800"
    >
      {theme === 'light' && <Sun className="w-4 h-4 text-amber-500 transition-transform rotate-0 hover:rotate-45" />}
      {theme === 'dark' && <Moon className="w-4 h-4 text-indigo-400 transition-transform rotate-0 hover:-rotate-12" />}
      {theme === 'system' && <Laptop className="w-4 h-4 text-slate-400" />}
    </Button>
  );
};
