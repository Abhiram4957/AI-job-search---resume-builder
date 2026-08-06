import React, { useCallback, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { UploadCloud, FileText, CheckCircle, XCircle, AlertCircle } from 'lucide-react';
import { toast } from 'sonner';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { useUploadResume } from '@/hooks/useApi';

export const ResumeUploadPage: React.FC = () => {
  const navigate = useNavigate();
  const [dragging, setDragging] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [progress, setProgress] = useState(0);

  const { mutate: uploadResume, isPending, isSuccess, isError, error } = useUploadResume();

  const errorMsg = isError ? (error as { message?: string })?.message ?? 'Upload failed.' : null;

  const handleFile = (file: File) => {
    if (file.type !== 'application/pdf') {
      toast.error('Only PDF files are supported.');
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      toast.error('File size must be under 10 MB.');
      return;
    }
    setSelectedFile(file);
    setProgress(0);
  };

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  }, []);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleFile(file);
  };

  const handleUpload = () => {
    if (!selectedFile) return;
    uploadResume(
      {
        file: selectedFile,
        onProgress: (pct) => setProgress(pct),
      },
      {
        onSuccess: (profile) => {
          toast.success('Resume parsed successfully!');
          setTimeout(() => navigate(`/profile?id=${profile.id}`), 800);
        },
        onError: (err: unknown) => {
          const msg = (err as { message?: string })?.message ?? 'Upload failed.';
          toast.error(msg);
        },
      }
    );
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-900 dark:text-white">Upload Resume</h2>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
          Upload a PDF resume. The AI parser will extract your profile data automatically.
        </p>
      </div>

      {/* Drop Zone */}
      <Card
        className={`relative p-10 flex flex-col items-center justify-center text-center border-2 border-dashed cursor-pointer transition-all
          ${dragging ? 'border-indigo-500 bg-indigo-500/5 scale-[1.01]' : 'border-slate-300 dark:border-slate-700 hover:border-indigo-400 hover:bg-indigo-500/5'}`}
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
        onClick={() => document.getElementById('resume-file-input')?.click()}
      >
        <input
          id="resume-file-input"
          type="file"
          accept="application/pdf"
          className="hidden"
          onChange={handleInputChange}
        />

        {selectedFile ? (
          <div className="flex flex-col items-center gap-3">
            <div className="p-4 rounded-2xl bg-indigo-500/10 text-indigo-500">
              <FileText className="w-10 h-10" />
            </div>
            <div>
              <p className="font-semibold text-slate-900 dark:text-slate-100">{selectedFile.name}</p>
              <p className="text-xs text-slate-500 mt-1">{(selectedFile.size / 1024).toFixed(1)} KB · PDF</p>
            </div>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-3">
            <div className="p-4 rounded-2xl bg-slate-100 dark:bg-slate-800 text-slate-400">
              <UploadCloud className="w-10 h-10" />
            </div>
            <div>
              <p className="font-semibold text-slate-900 dark:text-slate-100">
                Drop your PDF here or <span className="text-indigo-500 underline">browse</span>
              </p>
              <p className="text-xs text-slate-500 mt-1">PDF only · Max 10 MB</p>
            </div>
          </div>
        )}
      </Card>

      {/* Progress Bar */}
      {isPending && (
        <div className="space-y-2">
          <div className="flex justify-between text-xs text-slate-500">
            <span>Uploading & parsing resume…</span>
            <span>{progress}%</span>
          </div>
          <div className="w-full h-2 bg-slate-200 dark:bg-slate-700 rounded-full overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-indigo-500 to-purple-500 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      )}

      {/* Success State */}
      {isSuccess && (
        <div className="flex items-center gap-3 p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-600 dark:text-emerald-400 text-sm">
          <CheckCircle className="w-5 h-5 shrink-0" />
          Resume parsed! Redirecting to your Candidate Profile…
        </div>
      )}

      {/* Error State */}
      {errorMsg && (
        <div className="flex items-center gap-3 p-4 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-600 dark:text-rose-400 text-sm">
          <AlertCircle className="w-5 h-5 shrink-0" />
          {errorMsg}
        </div>
      )}

      <div className="flex items-center gap-3">
        <Button
          variant="primary"
          onClick={handleUpload}
          disabled={!selectedFile || isPending}
          isLoading={isPending}
          leftIcon={<UploadCloud className="w-4 h-4" />}
          className="w-full"
        >
          {isPending ? 'Uploading…' : 'Upload & Parse Resume'}
        </Button>
        {selectedFile && !isPending && (
          <Button variant="outline" onClick={() => { setSelectedFile(null); setProgress(0); }}>
            Clear
          </Button>
        )}
      </div>

      <p className="text-xs text-center text-slate-500">
        Resume text is parsed locally by the AI parser and stored securely.
      </p>
    </div>
  );
};
