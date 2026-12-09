import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import ProtectedRoute from './components/ProtectedRoute';
import { AuthProvider } from './context/AuthContext';
import AnalysisHistory from './pages/AnalysisHistory';
import BulkMatching from './pages/BulkMatching';
import Dashboard from './pages/Dashboard';
import Home from './pages/Home';
import Login from './pages/Login';
import MatchingResults from './pages/MatchingResults';
import ModelComparison from './pages/ModelComparison';
import Profile from './pages/Profile';
import Register from './pages/Register';
import ResumeUpload from './pages/ResumeUpload';
import SkillGapAnalysis from './pages/SkillGapAnalysis';

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />

          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/analyze"
            element={
              <ProtectedRoute>
                <ResumeUpload />
              </ProtectedRoute>
            }
          />
          <Route
            path="/results/:analysisId"
            element={
              <ProtectedRoute>
                <MatchingResults />
              </ProtectedRoute>
            }
          />
          <Route
            path="/bulk-matching"
            element={
              <ProtectedRoute>
                <BulkMatching />
              </ProtectedRoute>
            }
          />
          <Route
            path="/skill-gap"
            element={
              <ProtectedRoute>
                <SkillGapAnalysis />
              </ProtectedRoute>
            }
          />
          <Route
            path="/skill-gap/:analysisId"
            element={
              <ProtectedRoute>
                <SkillGapAnalysis />
              </ProtectedRoute>
            }
          />
          <Route
            path="/ml-comparison"
            element={
              <ProtectedRoute>
                <ModelComparison />
              </ProtectedRoute>
            }
          />
          <Route
            path="/history"
            element={
              <ProtectedRoute>
                <AnalysisHistory />
              </ProtectedRoute>
            }
          />
          <Route
            path="/profile"
            element={
              <ProtectedRoute>
                <Profile />
              </ProtectedRoute>
            }
          />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
