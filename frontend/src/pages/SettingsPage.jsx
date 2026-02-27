import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { useBranding } from '../context/BrandingContext'
import { User, Key, Bell, Shield, Check } from 'lucide-react'
import { tenantsApi } from '../api/tenantsApi'
import toast from 'react-hot-toast'

const TABS = [
    { id: 'profile', label: 'Profile', icon: User },
    { id: 'api', label: 'API Keys', icon: Key },
    { id: 'notifications', label: 'Notifications', icon: Bell },
    { id: 'branding', label: 'White-label', icon: Shield },
    { id: 'security', label: 'Security', icon: Shield },
]

function ProfileTab({ user }) {
    const [form, setForm] = useState({ name: user?.name || '', email: user?.email || '' })
    return (
        <div className="space-y-4 max-w-md">
            <h3 className="text-white font-semibold">Profile Information</h3>
            {[{ key: 'name', label: 'Full Name' }, { key: 'email', label: 'Email', type: 'email' }].map(({ key, label, type = 'text' }) => (
                <div key={key}>
                    <label className="text-slate-300 text-sm font-medium block mb-1.5">{label}</label>
                    <input className="input-field" type={type} value={form[key]} onChange={e => setForm(f => ({ ...f, [key]: e.target.value }))} />
                </div>
            ))}
            <div className="bg-white/[0.04] border border-white/[0.06] rounded-xl p-3">
                <p className="text-slate-500 text-xs">Tenant ID: <span className="text-slate-300 font-mono">{user?.tenant_id}</span></p>
                <p className="text-slate-500 text-xs mt-1">Role: <span className="text-brand-400 font-semibold capitalize">{user?.role}</span></p>
            </div>
            <button className="btn-primary" onClick={() => toast.success('Profile updated! (demo)')}>Save Changes</button>
        </div>
    )
}

function APITab() {
    const envVars = [
        { key: 'GROQ_API_KEY', label: 'Groq API Key', placeholder: 'gsk_...' },
        { key: 'TWILIO_ACCOUNT_SID', label: 'Twilio SID', placeholder: 'AC...' },
        { key: 'TWILIO_AUTH_TOKEN', label: 'Twilio Auth Token', placeholder: '••••••' },
        { key: 'WHATSAPP_API_TOKEN', label: 'WhatsApp Token', placeholder: 'EAABs...' },
        { key: 'SMTP_USER', label: 'SMTP Email', placeholder: 'you@gmail.com' },
        { key: 'SMTP_PASS', label: 'SMTP Password', placeholder: 'App password' },
    ]
    return (
        <div className="space-y-4 max-w-lg">
            <div>
                <h3 className="text-white font-semibold">Integration API Keys</h3>
                <p className="text-slate-500 text-sm mt-1">Configure these in the <code className="text-brand-400 text-xs bg-brand-500/10 px-1.5 py-0.5 rounded">backend/.env</code> file.</p>
            </div>
            <div className="space-y-3">
                {envVars.map(({ key, label, placeholder }) => (
                    <div key={key}>
                        <label className="text-slate-300 text-sm font-medium block mb-1.5">{label}</label>
                        <input className="input-field font-mono text-xs" type="password" placeholder={placeholder} />
                    </div>
                ))}
            </div>
            <button className="btn-primary" onClick={() => toast.success('Save to backend/.env file')}>Update Keys</button>
        </div>
    )
}

function NotificationsTab() {
    const [settings, setSettings] = useState({ new_lead: true, ai_score: true, campaign: true, daily_report: false, weekly_report: true })
    return (
        <div className="space-y-4 max-w-md">
            <h3 className="text-white font-semibold">Notification Preferences</h3>
            {[
                { key: 'new_lead', label: 'New lead captured', desc: 'Get notified when a new lead is created' },
                { key: 'ai_score', label: 'AI scoring complete', desc: 'When AI finishes qualifying a lead' },
                { key: 'campaign', label: 'Campaign launched', desc: 'When a campaign is executed' },
                { key: 'daily_report', label: 'Daily report', desc: 'Receive daily analytics summary' },
                { key: 'weekly_report', label: 'Weekly report', desc: 'Receive weekly AI insights report' },
            ].map(({ key, label, desc }) => (
                <div key={key} className="flex items-center justify-between p-4 glass-card">
                    <div>
                        <p className="text-white text-sm font-medium">{label}</p>
                        <p className="text-slate-500 text-xs mt-0.5">{desc}</p>
                    </div>
                    <button onClick={() => setSettings(s => ({ ...s, [key]: !s[key] }))}
                        className={`w-11 h-6 rounded-full transition-all duration-200 flex items-center px-1 ${settings[key] ? 'bg-brand-600' : 'bg-white/10'}`}>
                        <span className={`w-4 h-4 bg-white rounded-full transition-all duration-200 ${settings[key] ? 'translate-x-5' : ''}`} />
                    </button>
                </div>
            ))}
            <button className="btn-primary" onClick={() => toast.success('Preferences saved!')}>Save Preferences</button>
        </div>
    )
}

function BrandingTab() {
    const [branding, setBranding] = useState({ brand_name: 'BrainyWorks', primary_color: '#6366f1', font_family: 'Inter', logo_url: '' })
    const [saving, setSaving] = useState(false)

    const { refreshBranding } = useBranding()

    const handleSave = async () => {
        setSaving(true)
        try {
            await tenantsApi.updateSettings({ branding })
            toast.success('Branding updated!')
            refreshBranding()
        } catch { toast.error('Failed to update branding') }
        finally { setSaving(false) }
    }

    return (
        <div className="space-y-6 max-w-md">
            <div>
                <h3 className="text-white font-semibold">White-label Settings</h3>
                <p className="text-slate-500 text-sm mt-1">Customize the CRM with your own brand.</p>
            </div>
            <div className="space-y-4">
                <div>
                    <label className="text-slate-300 text-sm font-medium block mb-1.5">Brand Name</label>
                    <input className="input-field" value={branding.brand_name} onChange={e => setBranding(b => ({ ...b, brand_name: e.target.value }))} />
                </div>
                <div>
                    <label className="text-slate-300 text-sm font-medium block mb-1.5">Primary Color</label>
                    <div className="flex gap-3">
                        <input type="color" className="w-10 h-10 rounded-lg bg-transparent border-0 cursor-pointer" value={branding.primary_color} onChange={e => setBranding(b => ({ ...b, primary_color: e.target.value }))} />
                        <input className="input-field flex-1 font-mono" value={branding.primary_color} onChange={e => setBranding(b => ({ ...b, primary_color: e.target.value }))} />
                    </div>
                </div>
                <div>
                    <label className="text-slate-300 text-sm font-medium block mb-1.5">Logo URL</label>
                    <input className="input-field" placeholder="https://..." value={branding.logo_url} onChange={e => setBranding(b => ({ ...b, logo_url: e.target.value }))} />
                </div>
            </div>
            <button className="btn-primary" onClick={handleSave} disabled={saving}>{saving ? 'Saving...' : 'Save Branding'}</button>
        </div>
    )
}

function SecurityTab() {
    const checks = [
        { label: 'JWT Authentication', status: true },
        { label: 'bcrypt Password Hashing', status: true },
        { label: 'Role-Based Access Control', status: true },
        { label: 'Audit Logging', status: true },
        { label: 'HTTPS/TLS', status: false, note: '(Enable in production with Nginx)' },
        { label: 'Two-Factor Auth', status: false, note: '(Coming in V2)' },
    ]
    return (
        <div className="space-y-4 max-w-md">
            <h3 className="text-white font-semibold">Security Status</h3>
            <div className="space-y-2">
                {checks.map(c => (
                    <div key={c.label} className="flex items-center gap-3 p-3 glass-card">
                        <div className={`w-5 h-5 rounded-full flex items-center justify-center flex-shrink-0 ${c.status ? 'bg-green-500/20' : 'bg-slate-600/30'}`}>
                            {c.status ? <Check className="w-3 h-3 text-green-400" /> : <span className="w-2 h-2 bg-slate-500 rounded-full" />}
                        </div>
                        <p className={`text-sm ${c.status ? 'text-slate-200' : 'text-slate-500'}`}>{c.label}{c.note && <span className="text-xs text-slate-600 ml-1">{c.note}</span>}</p>
                    </div>
                ))}
            </div>
        </div>
    )
}

export default function SettingsPage() {
    const [activeTab, setActiveTab] = useState('profile')
    const { user } = useAuth()

    return (
        <div className="space-y-5 animate-fade-in">
            <h2 className="text-white font-semibold text-lg">Settings</h2>
            <div className="flex gap-5">
                {/* Tab Nav */}
                <div className="w-48 flex-shrink-0 space-y-1">
                    {TABS.map(({ id, label, icon: Icon }) => (
                        <button key={id} onClick={() => setActiveTab(id)}
                            className={`sidebar-link w-full ${activeTab === id ? 'active' : ''}`}>
                            <Icon className="w-4 h-4" /> {label}
                        </button>
                    ))}
                </div>
                {/* Tab Content */}
                <div className="flex-1 glass-card p-6">
                    {activeTab === 'profile' && <ProfileTab user={user} />}
                    {activeTab === 'api' && <APITab />}
                    {activeTab === 'notifications' && <NotificationsTab />}
                    {activeTab === 'branding' && <BrandingTab />}
                    {activeTab === 'security' && <SecurityTab />}
                </div>
            </div>
        </div>
    )
}
