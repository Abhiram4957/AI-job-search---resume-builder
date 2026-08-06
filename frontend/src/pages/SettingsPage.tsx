import React, { useState } from 'react';
import { Moon, Sun, Server, Cpu, Check } from 'lucide-react';
import { toast } from 'sonner';
import { Card } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import { useTheme } from '@/context/ThemeContext';

export const SettingsPage: React.FC = () => {
  const { theme, setTheme, isDark } = useTheme();
  const [backendUrl, setBackendUrl] = useState(import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000');
  const [llmProvider, setLlmProvider] = useState('Google Gemini');
  const [llmModel, setLlmModel] = useState('gemini-2.5-flash');

  const handleSave = () => {
    toast.success('Settings saved successfully!');
  };

  const toggleThemeMode = () => {
    setTheme(isDark ? 'light' : 'dark');
  };

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-900 dark:text-white">System Settings</h2>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">Configure appearance, API endpoints, and LLM providers</p>
      </div>

      {/* Appearance */}
      <Card className="p-5 space-y-4">
        <div className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-slate-100 border-b border-slate-100 dark:border-slate-800 pb-3">
          <Sun className="w-4 h-4 text-indigo-500" /> Appearance Theme
        </div>
        <div className="flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold text-slate-900 dark:text-slate-100">Interface Theme</p>
            <p className="text-xs text-slate-500 mt-0.5">Switch between light and dark mode</p>
          </div>
          <Button variant="outline" size="sm" onClick={toggleThemeMode} leftIcon={isDark ? <Moon className="w-4 h-4" /> : <Sun className="w-4 h-4" />}>
            {isDark ? 'Dark Mode' : 'Light Mode'}
          </Button>
        </div>
      </Card>

      {/* Backend API */}
      <Card className="p-5 space-y-4">
        <div className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-slate-100 border-b border-slate-100 dark:border-slate-800 pb-3">
          <Server className="w-4 h-4 text-indigo-500" /> Backend Connection
        </div>
        <Input
          label="FastAPI Backend Service URL"
          value={backendUrl}
          onChange={e => setBackendUrl(e.target.value)}
          placeholder="http://127.0.0.1:8000"
        />
        <p className="text-[11px] text-slate-500">
          Requests are automatically proxied via Vite development proxy (`/api/*`).
        </p>
      </Card>

      {/* LLM Configuration */}
      <Card className="p-5 space-y-4">
        <div className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-slate-100 border-b border-slate-100 dark:border-slate-800 pb-3">
          <Cpu className="w-4 h-4 text-indigo-500" /> LLM Orchestration Provider
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="space-y-1">
            <label className="text-xs font-medium text-slate-600 dark:text-slate-400">LLM Provider</label>
            <select
              className="w-full text-sm border border-slate-200 dark:border-slate-700 rounded-xl px-3 py-2 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100"
              value={llmProvider}
              onChange={e => setLlmProvider(e.target.value)}
            >
              <option value="Google Gemini">Google Gemini</option>
              <option value="OpenAI">OpenAI</option>
              <option value="Anthropic">Anthropic</option>
            </select>
          </div>
          <div className="space-y-1">
            <label className="text-xs font-medium text-slate-600 dark:text-slate-400">Model Name</label>
            <select
              className="w-full text-sm border border-slate-200 dark:border-slate-700 rounded-xl px-3 py-2 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100"
              value={llmModel}
              onChange={e => setLlmModel(e.target.value)}
            >
              <option value="gemini-2.5-flash">gemini-2.5-flash</option>
              <option value="gemini-2.5-pro">gemini-2.5-pro</option>
              <option value="gpt-4o">gpt-4o</option>
            </select>
          </div>
        </div>
      </Card>

      <Button variant="primary" leftIcon={<Check className="w-4 h-4" />} onClick={handleSave}>
        Save Settings
      </Button>
    </div>
  );
};
