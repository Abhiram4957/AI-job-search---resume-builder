import React from 'react';
import { GlobalLayout } from './GlobalLayout';

export const ProtectedLayout: React.FC = () => {
  // Authentication check can be added here once API integration occurs
  const isAuthenticated = true;

  if (!isAuthenticated) {
    return <div>Redirecting to login...</div>;
  }

  return <GlobalLayout />;
};
