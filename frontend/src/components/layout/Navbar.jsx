import { useLocation } from 'react-router-dom'
import { Bell, Search } from 'lucide-react'

const pageTitles = {
    '/': 'Dashboard',
    '/leads': 'Leads',
    '/conversations': 'Conversations',
    '/campaigns': 'Campaigns',
    '/kb': 'Knowledge Base',
    '/analytics': 'Analytics',
    '/settings': 'Settings',
}

export default function Navbar() {
    const location = useLocation()
    // Match route prefix for dynamic routes like /leads/:id
    const title = Object.entries(pageTitles).find(([path]) =>
        path === '/' ? location.pathname === '/' : location.pathname.startsWith(path)
    )?.[1] || 'BrainyWorks'

    return (
        <header className="h-16 flex items-center justify-between px-6 bg-dark-900/80 backdrop-blur-xl border-b border-white/[0.06] sticky top-0 z-20">
            <div>
                <h1 className="text-white font-semibold text-lg">{title}</h1>
                <p className="text-slate-500 text-xs">AI-Powered Sales Automation</p>
            </div>
            <div className="flex items-center gap-3">
                <div className="relative hidden md:block">
                    <Search className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
                    <input
                        type="text"
                        placeholder="Search..."
                        className="bg-white/[0.05] border border-white/[0.08] rounded-xl pl-9 pr-4 py-2 text-sm text-slate-300 placeholder-slate-500 focus:outline-none focus:border-brand-500/50 w-52 transition-all"
                    />
                </div>
                <button className="relative w-9 h-9 flex items-center justify-center bg-white/[0.05] border border-white/[0.08] rounded-xl hover:bg-white/[0.08] transition-all">
                    <Bell className="w-4 h-4 text-slate-400" />
                    <span className="absolute top-1.5 right-1.5 w-1.5 h-1.5 bg-brand-500 rounded-full" />
                </button>
            </div>
        </header>
    )
}
