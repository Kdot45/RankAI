import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './contexts/AuthContext'
import { LoginPage } from './pages/LoginPage'
import { RegisterPage } from './pages/RegisterPage'
import { Dashboard } from './pages/Dashboard'
import { WebsitesPage } from './pages/WebsitesPage'
import { AuditsPage } from './pages/AuditsPage'
import { CompetitorsPage } from './pages/CompetitorsPage'
import { AISearchPage } from './pages/AISearchPage'
import { CitationsPage } from './pages/CitationsPage'
import { ContentOptimizationPage } from './pages/ContentOptimizationPage'
import { ReportsPage } from './pages/ReportsPage'
import { AdminPage } from './pages/AdminPage'
import { Sidebar } from './components/Sidebar'
import { Header } from './components/Header'
import { Toaster } from './components/ui/sonner'
import './App.css'

function AppContent() {
  const { user, loading } = useAuth()

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  if (!user) {
    return (
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50 flex">
      <Sidebar />
      <div className="flex-1 flex flex-col">
        <Header />
        <main className="flex-1 p-6">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/websites" element={<WebsitesPage />} />
            <Route path="/audits" element={<AuditsPage />} />
            <Route path="/competitors" element={<CompetitorsPage />} />
            <Route path="/ai-search" element={<AISearchPage />} />
            <Route path="/citations" element={<CitationsPage />} />
            <Route path="/content-optimization" element={<ContentOptimizationPage />} />
            <Route path="/reports" element={<ReportsPage />} />
            {user.role === 'admin' && <Route path="/admin" element={<AdminPage />} />}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </div>
  )
}

function App() {
  return (
    <Router>
      <AuthProvider>
        <AppContent />
        <Toaster />
      </AuthProvider>
    </Router>
  )
}

export default App
