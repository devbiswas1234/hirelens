import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import Layout from "./components/Layout";
import ProtectedRoute from "./components/ProtectedRoute";
import LandingPage from "./pages/LandingPage";
import AuthPage from "./pages/AuthPage";
import DashboardPage from "./pages/DashboardPage";
import ResumeAnalyzerPage from "./pages/ResumeAnalyzerPage";
import JobAnalyzerPage from "./pages/JobAnalyzerPage";
import MatchResultsPage from "./pages/MatchResultsPage";
import CandidateComparisonPage from "./pages/CandidateComparisonPage";
import AnalysisHistoryPage from "./pages/AnalysisHistoryPage";
import ProfileSettingsPage from "./pages/ProfileSettingsPage";

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/auth" element={<AuthPage />} />

          <Route
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/resumes" element={<ResumeAnalyzerPage />} />
            <Route path="/jobs" element={<JobAnalyzerPage />} />
            <Route path="/match" element={<MatchResultsPage />} />
            <Route path="/compare" element={<CandidateComparisonPage />} />
            <Route path="/history" element={<AnalysisHistoryPage />} />
            <Route path="/settings" element={<ProfileSettingsPage />} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
