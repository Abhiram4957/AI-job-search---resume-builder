import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ThemeProvider } from '@/context/ThemeContext';
import { ReactQueryProvider } from '@/providers/QueryProvider';
import { ProtectedLayout } from '@/components/layout/ProtectedLayout';

// Pages
import { DashboardPage } from '@/pages/DashboardPage';
import { ResumeUploadPage } from '@/pages/ResumeUploadPage';
import { CandidateProfilePage } from '@/pages/CandidateProfilePage';
import { JobsPage } from '@/pages/JobsPage';
import { ATSAnalysisPage } from '@/pages/ATSAnalysisPage';
import { ResumeOptimizationPage } from '@/pages/ResumeOptimizationPage';
import { ResumeReviewsPage } from '@/pages/ResumeReviewsPage';
import { GeneratedResumesPage } from '@/pages/GeneratedResumesPage';
import { ApplicationsPage } from '@/pages/ApplicationsPage';
import { PlannerHistoryPage } from '@/pages/PlannerHistoryPage';
import { SettingsPage } from '@/pages/SettingsPage';
import { NotFoundPage } from '@/pages/NotFoundPage';

export const App: React.FC = () => {
  return (
    <ThemeProvider>
      <ReactQueryProvider>
        <BrowserRouter>
          <Routes>
            <Route element={<ProtectedLayout />}>
              <Route path="/" element={<DashboardPage />} />
              <Route path="/resumes/upload" element={<ResumeUploadPage />} />
              <Route path="/profile" element={<CandidateProfilePage />} />
              <Route path="/jobs" element={<JobsPage />} />
              <Route path="/ats-analysis" element={<ATSAnalysisPage />} />
              <Route path="/resume-optimization" element={<ResumeOptimizationPage />} />
              <Route path="/resume-reviews" element={<ResumeReviewsPage />} />
              <Route path="/generated-resumes" element={<GeneratedResumesPage />} />
              <Route path="/applications" element={<ApplicationsPage />} />
              <Route path="/planner-history" element={<PlannerHistoryPage />} />
              <Route path="/settings" element={<SettingsPage />} />
              <Route path="*" element={<NotFoundPage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </ReactQueryProvider>
    </ThemeProvider>
  );
};

export default App;
