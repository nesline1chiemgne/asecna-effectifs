import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuth } from './contexts/AuthContext'
import Layout from './components/Layout'
import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'
import EmployeesPage from './pages/EmployeesPage'
import CongesPage from './pages/CongesPage'
import CoulissementPage from './pages/CoulissementPage'
import ChatbotPage from './pages/ChatbotPage'
import MissionsPage from './pages/MissionsPage'
import CompetencesPage from './pages/CompetencesPage'
import NotificationsPage from './pages/NotificationsPage'
import AbsencesPage from './pages/AbsencesPage'
import StagesPage from './pages/StagesPage'
import ProfilPage from './pages/ProfilPage'
import RegisterPage from './pages/RegisterPage'
import ForgotPasswordPage from './pages/ForgotPasswordPage'
import AnalyticsPage from './pages/AnalyticsPage'
import BusinessRuleModal from './components/BusinessRuleModal'

function PrivateRoute({ children }: { children: JSX.Element }) {
  const { isAuthenticated, loading } = useAuth()
  if (loading) {
    return (
      <div className="h-screen flex items-center justify-center bg-slate-100 dark:bg-slate-900">
        <div className="flex flex-col items-center gap-3">
          <div className="w-10 h-10 rounded-md bg-asecna-primary flex items-center justify-center animate-pulse">
            <span className="text-white font-bold">A</span>
          </div>
          <div className="flex gap-1">
            <span className="w-2 h-2 bg-asecna-primary rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
            <span className="w-2 h-2 bg-asecna-primary rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
            <span className="w-2 h-2 bg-asecna-primary rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
          </div>
        </div>
      </div>
    )
  }
  return isAuthenticated ? children : <Navigate to="/login" replace />
}

function AppLayout({ children }: { children: JSX.Element }) {
  return (
    <PrivateRoute>
      <Layout>{children}</Layout>
    </PrivateRoute>
  )
}

export default function App() {
  return (
    <>
    <BusinessRuleModal />
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/forgot-password" element={<ForgotPasswordPage />} />
      <Route path="/dashboard" element={<AppLayout><DashboardPage /></AppLayout>} />
      <Route path="/profil" element={<AppLayout><ProfilPage /></AppLayout>} />
      <Route path="/stages" element={<AppLayout><StagesPage /></AppLayout>} />
      <Route path="/employees" element={<AppLayout><EmployeesPage /></AppLayout>} />
      <Route path="/conges" element={<AppLayout><CongesPage /></AppLayout>} />
      <Route path="/coulissement" element={<AppLayout><CoulissementPage /></AppLayout>} />
      <Route path="/chatbot" element={<AppLayout><ChatbotPage /></AppLayout>} />
      <Route path="/missions" element={<AppLayout><MissionsPage /></AppLayout>} />
      <Route path="/competences" element={<AppLayout><CompetencesPage /></AppLayout>} />
      <Route path="/notifications" element={<AppLayout><NotificationsPage /></AppLayout>} />
      <Route path="/absences" element={<AppLayout><AbsencesPage /></AppLayout>} />
      <Route path="/analytics" element={<AppLayout><AnalyticsPage /></AppLayout>} />
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
    </>
  )
}
