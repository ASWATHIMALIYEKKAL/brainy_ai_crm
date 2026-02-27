import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import Layout from './components/layout/Layout'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import LeadsPage from './pages/LeadsPage'
import LeadDetailPage from './pages/LeadDetailPage'
import CallsPage from './pages/CallsPage'
import ConversationsPage from './pages/ConversationsPage'
import CampaignsPage from './pages/CampaignsPage'
import KnowledgeBasePage from './pages/KnowledgeBasePage'
import AnalyticsPage from './pages/AnalyticsPage'
import SettingsPage from './pages/SettingsPage'

// Route guard: redirect to /login if not authenticated
function PrivateRoute({ children }) {
    const { user } = useAuth()
    return user ? children : <Navigate to="/login" replace />
}

// Route guard: redirect to / if already authenticated
function PublicRoute({ children }) {
    const { user } = useAuth()
    return !user ? children : <Navigate to="/" replace />
}

function AppRoutes() {
    return (
        <Routes>
            {/* Public routes */}
            <Route path="/login" element={<PublicRoute><LoginPage /></PublicRoute>} />
            <Route path="/register" element={<PublicRoute><RegisterPage /></PublicRoute>} />

            {/* Protected routes inside Layout */}
            <Route path="/" element={<PrivateRoute><Layout><DashboardPage /></Layout></PrivateRoute>} />
            <Route path="/leads" element={<PrivateRoute><Layout><LeadsPage /></Layout></PrivateRoute>} />
            <Route path="/leads/:id" element={<PrivateRoute><Layout><LeadDetailPage /></Layout></PrivateRoute>} />
            <Route path="/calls" element={<PrivateRoute><Layout><CallsPage /></Layout></PrivateRoute>} />
            <Route path="/conversations" element={<PrivateRoute><Layout><ConversationsPage /></Layout></PrivateRoute>} />
            <Route path="/campaigns" element={<PrivateRoute><Layout><CampaignsPage /></Layout></PrivateRoute>} />
            <Route path="/kb" element={<PrivateRoute><Layout><KnowledgeBasePage /></Layout></PrivateRoute>} />
            <Route path="/analytics" element={<PrivateRoute><Layout><AnalyticsPage /></Layout></PrivateRoute>} />
            <Route path="/settings" element={<PrivateRoute><Layout><SettingsPage /></Layout></PrivateRoute>} />

            {/* Catch-all */}
            <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
    )
}

import AppBackground from './components/layout/AppBackground'

import { BrandingProvider } from './context/BrandingContext'

export default function App() {
    return (
        <BrowserRouter>
            <AuthProvider>
                <BrandingProvider>
                    <AppBackground />
                    <AppRoutes />
                </BrandingProvider>
            </AuthProvider>
        </BrowserRouter>
    )
}
