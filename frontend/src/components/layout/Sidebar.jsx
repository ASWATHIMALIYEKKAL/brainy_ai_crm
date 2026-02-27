import { NavLink, useLocation } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import {
    LayoutDashboard, Users, MessageSquare, Megaphone,
    BookOpen, BarChart3, Settings, Brain, LogOut, Zap, Phone
} from 'lucide-react'

const navItems = [
    { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
    { to: '/leads', icon: Users, label: 'Leads' },
    { to: '/calls', icon: Phone, label: 'AI Calls' },
    { to: '/conversations', icon: MessageSquare, label: 'Conversations' },
    { to: '/campaigns', icon: Megaphone, label: 'Campaigns' },
    { to: '/kb', icon: BookOpen, label: 'Knowledge Base' },
    { to: '/analytics', icon: BarChart3, label: 'Analytics' },
    { to: '/settings', icon: Settings, label: 'Settings' },
]

import { useBranding } from '../../context/BrandingContext'

export default function Sidebar() {
    const { user, logout } = useAuth()
    const { settings } = useBranding()
    const location = useLocation()

    return (
        <aside className="w-64 h-screen flex flex-col bg-dark-900 border-r border-white/[0.06] fixed left-0 top-0 z-30">
            {/* Logo */}
            <div className="flex items-center gap-3 px-6 py-5 border-b border-white/[0.06]">
                <div className="w-9 h-9 bg-gradient-to-br from-brand-500 to-brand-700 rounded-xl flex items-center justify-center shadow-lg shadow-brand-500/30 overflow-hidden">
                    {settings?.logo_url ? (
                        <img src={settings.logo_url} alt="Logo" className="w-full h-full object-cover" />
                    ) : (
                        <Brain className="w-5 h-5 text-white" />
                    )}
                </div>
                <div className="min-w-0">
                    <span className="text-white font-bold text-base leading-none truncate block">
                        {settings?.business_name || 'BrainyWorks'}
                    </span>
                    <p className="text-brand-400 text-[10px] font-medium mt-0.5 truncate">
                        {settings?.business_name ? 'AI Powered CRM' : 'AI CRM Platform'}
                    </p>
                </div>
            </div>

            {/* AI Status Badge */}
            <div className="mx-4 mt-4">
                <div className="flex items-center gap-2 px-3 py-2 bg-green-500/10 border border-green-500/20 rounded-xl">
                    <span className="w-2 h-2 bg-green-400 rounded-full animate-pulse" />
                    <span className="text-green-400 text-xs font-semibold">AI Agents Active</span>
                    <Zap className="w-3 h-3 text-green-400 ml-auto" />
                </div>
            </div>

            {/* Navigation */}
            <nav className="flex-1 px-3 py-4 space-y-0.5 overflow-y-auto">
                <p className="px-3 py-2 text-[10px] text-slate-500 font-semibold uppercase tracking-widest">Main Menu</p>
                {navItems.map(({ to, icon: Icon, label }) => (
                    <NavLink
                        key={to}
                        to={to}
                        end={to === '/'}
                        className={({ isActive }) =>
                            `sidebar-link ${isActive ? 'active' : ''}`
                        }
                    >
                        <Icon className="w-4 h-4 flex-shrink-0" />
                        {label}
                    </NavLink>
                ))}
            </nav>

            {/* User Profile */}
            <div className="px-4 py-4 border-t border-white/[0.06]">
                <div className="flex items-center gap-3 mb-3">
                    <div className="w-8 h-8 bg-gradient-to-br from-brand-500 to-purple-600 rounded-full flex items-center justify-center flex-shrink-0">
                        <span className="text-white text-xs font-bold">{user?.name?.[0]?.toUpperCase() || 'U'}</span>
                    </div>
                    <div className="flex-1 min-w-0">
                        <p className="text-white text-sm font-medium truncate">{user?.name || 'User'}</p>
                        <p className="text-slate-500 text-xs truncate">{user?.role || 'agent'}</p>
                    </div>
                </div>
                <button
                    onClick={logout}
                    className="flex items-center gap-2 w-full px-3 py-2 text-slate-400 hover:text-red-400 hover:bg-red-500/10 rounded-xl transition-all duration-200 text-sm"
                >
                    <LogOut className="w-4 h-4" />
                    Sign Out
                </button>
            </div>
        </aside>
    )
}
