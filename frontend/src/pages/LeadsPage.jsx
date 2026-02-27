import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { leadsApi } from '../api/leadsApi'
import { callsApi } from '../api/callsApi'
import { Plus, Search, Filter, RefreshCw, Loader2, X, Phone, Flame, MessageSquare, LayoutGrid, List as ListIcon } from 'lucide-react'
import toast from 'react-hot-toast'
import KanbanView from '../components/leads/KanbanView'

const SOURCES = ['', 'website', 'whatsapp', 'meta_ads', 'google_ads', 'manual']
const STATUSES = ['', 'new', 'contacted', 'qualified', 'proposal', 'won', 'lost']

function ScoreBadge({ score, is_hot }) {
    const cls = score >= 70 ? 'score-high' : score >= 40 ? 'score-mid' : 'score-low'
    return (
        <div className="flex items-center gap-1.5">
            <span className={`${cls} text-sm`}>{score ?? 0}</span>
            {is_hot && <Flame className="w-3.5 h-3.5 text-orange-500 animate-pulse" />}
        </div>
    )
}

function CreateLeadModal({ onClose, onCreated }) {
    const [form, setForm] = useState({ name: '', email: '', phone: '', source: 'manual', tags: '' })
    const [loading, setLoading] = useState(false)

    const handleSubmit = async (e) => {
        e.preventDefault()
        setLoading(true)
        try {
            const data = { ...form, tags: form.tags ? form.tags.split(',').map(t => t.trim()) : [] }
            await leadsApi.create(data)
            toast.success('Lead created! AI qualification started...')
            onCreated()
            onClose()
        } catch (err) {
            const msg = err.response?.data?.detail || 'Failed to create lead'
            toast.error(msg)
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
            <div className="glass-card w-full max-w-md p-6 animate-slide-up">
                <div className="flex items-center justify-between mb-5">
                    <h2 className="text-white font-semibold text-lg">Add New Lead</h2>
                    <button onClick={onClose} className="text-slate-400 hover:text-white transition-colors">
                        <X className="w-5 h-5" />
                    </button>
                </div>
                <form onSubmit={handleSubmit} className="space-y-4">
                    {[
                        { key: 'name', label: 'Full Name *', type: 'text', placeholder: 'John Smith' },
                        { key: 'email', label: 'Email', type: 'email', placeholder: 'john@company.com' },
                        { key: 'phone', label: 'Phone', type: 'tel', placeholder: '+91 98765 43210' },
                        { key: 'tags', label: 'Tags (comma separated)', type: 'text', placeholder: 'enterprise, urgent' },
                    ].map(({ key, label, type, placeholder }) => (
                        <div key={key}>
                            <label className="text-slate-300 text-sm font-medium block mb-1.5">{label}</label>
                            <input type={type} className="input-field" placeholder={placeholder} value={form[key]}
                                onChange={e => setForm(f => ({ ...f, [key]: e.target.value }))}
                                required={key === 'name'} />
                        </div>
                    ))}
                    <div>
                        <label className="text-slate-300 text-sm font-medium block mb-1.5">Source</label>
                        <select className="input-field" value={form.source} onChange={e => setForm(f => ({ ...f, source: e.target.value }))}>
                            {SOURCES.filter(Boolean).map(s => <option key={s} value={s}>{s.replace('_', ' ')}</option>)}
                        </select>
                    </div>
                    <div className="flex gap-3 pt-2">
                        <button type="button" onClick={onClose} className="btn-secondary flex-1">Cancel</button>
                        <button type="submit" className="btn-primary flex-1 flex items-center justify-center gap-2" disabled={loading}>
                            {loading && <Loader2 className="w-4 h-4 animate-spin" />}
                            {loading ? 'Creating...' : 'Create Lead'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    )
}


export default function LeadsPage() {
    const navigate = useNavigate()
    const [leads, setLeads] = useState([])
    // ... skipping state

    const handleStartChat = async (id, e) => {
        e.preventDefault()
        e.stopPropagation()
        const tid = toast.loading('Starting AI Chat...')
        try {
            await leadsApi.startChat(id)
            toast.success('Conversation initiated!', { id: tid })
            navigate('/conversations')
        } catch (err) {
            const msg = err.response?.data?.detail || 'Failed to start chat'
            toast.error(msg, { id: tid })
        }
    }

    const handleStartCall = async (id, e) => {
        e.preventDefault()
        e.stopPropagation()
        const tid = toast.loading('Initiating AI Call...')
        try {
            const res = await callsApi.initiate(id)
            if (res.data.is_simulated) {
                toast.success('AI Call Simulated (Twilio not active)', { id: tid })
            } else {
                toast.success('AI Call initiated!', { id: tid })
            }
        } catch (err) {
            const msg = err.response?.data?.detail || 'Failed to initiate call'
            toast.error(msg, { id: tid })
        }
    }
    const [total, setTotal] = useState(0)
    const [loading, setLoading] = useState(true)
    const [showCreate, setShowCreate] = useState(false)
    const [search, setSearch] = useState('')
    const [status, setStatus] = useState('')
    const [source, setSource] = useState('')
    const [page, setPage] = useState(1)
    const [viewMode, setViewMode] = useState('list') // 'list' or 'kanban'

    const fetchLeads = async () => {
        setLoading(true)
        try {
            const res = await leadsApi.list({ search: search || undefined, status: status || undefined, source: source || undefined, page, page_size: viewMode === 'list' ? 20 : 100 })
            setLeads(res.data.leads || [])
            setTotal(res.data.total || 0)
        } finally { setLoading(false) }
    }

    useEffect(() => { fetchLeads() }, [search, status, source, page, viewMode])

    const handleQualify = async (id, e) => {
        e.preventDefault()
        e.stopPropagation()
        const tid = toast.loading('AI Qualifying...')
        try {
            await leadsApi.qualify(id)
            toast.success('AI qualification triggered!', { id: tid })
            fetchLeads()
        } catch (err) {
            const msg = err.response?.data?.detail || 'Failed to re-qualify'
            toast.error(msg, { id: tid })
        }
    }

    const handleUpdateStatus = async (id, newStatus) => {
        try {
            await leadsApi.update(id, { status: newStatus })
            toast.success(`Lead moved to ${newStatus}`)
            fetchLeads()
        } catch { toast.error('Failed to update status') }
    }

    return (
        <div className="space-y-4 animate-fade-in">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h2 className="text-white font-semibold text-lg">Lead Pipeline</h2>
                    <p className="text-slate-500 text-sm">{total} leads total</p>
                </div>
                <div className="flex items-center gap-3">
                    <div className="flex bg-white/[0.04] p-1 rounded-xl">
                        <button
                            onClick={() => setViewMode('list')}
                            className={`p-2 rounded-lg transition-all ${viewMode === 'list' ? 'bg-brand-500 text-white shadow-lg shadow-brand-500/20' : 'text-slate-500 hover:text-slate-300'}`}
                        >
                            <ListIcon className="w-4 h-4" />
                        </button>
                        <button
                            onClick={() => setViewMode('kanban')}
                            className={`p-2 rounded-lg transition-all ${viewMode === 'kanban' ? 'bg-brand-500 text-white shadow-lg shadow-brand-500/20' : 'text-slate-500 hover:text-slate-300'}`}
                        >
                            <LayoutGrid className="w-4 h-4" />
                        </button>
                    </div>
                    <button onClick={() => setShowCreate(true)} className="btn-primary flex items-center gap-2">
                        <Plus className="w-4 h-4" /> Add Lead
                    </button>
                </div>
            </div>

            {/* Filters */}
            <div className="glass-card p-4 flex flex-wrap gap-3">
                <div className="relative flex-1 min-w-48">
                    <Search className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
                    <input className="input-field pl-9" placeholder="Search name, email, phone..." value={search}
                        onChange={e => { setSearch(e.target.value); setPage(1) }} />
                </div>
                <select className="input-field w-36" value={status} onChange={e => { setStatus(e.target.value); setPage(1) }}>
                    {STATUSES.map(s => <option key={s} value={s}>{s || 'All Status'}</option>)}
                </select>
                <select className="input-field w-36" value={source} onChange={e => { setSource(e.target.value); setPage(1) }}>
                    {SOURCES.map(s => <option key={s} value={s}>{s ? s.replace('_', ' ') : 'All Sources'}</option>)}
                </select>
                <button onClick={fetchLeads} className="btn-secondary flex items-center gap-2">
                    <RefreshCw className="w-4 h-4" />
                </button>
            </div>

            {/* Leads View */}
            {viewMode === 'list' ? (
                <div className="glass-card overflow-hidden">
                    <div className="overflow-x-auto">
                        <table className="w-full">
                            <thead>
                                <tr className="border-b border-white/[0.06]">
                                    {['Name', 'Contact', 'Source', 'Status', 'Score', 'Actions'].map(h => (
                                        <th key={h} className="text-left text-slate-400 text-xs font-semibold uppercase tracking-wider px-4 py-3">{h}</th>
                                    ))}
                                </tr>
                            </thead>
                            <tbody>
                                {loading ? (
                                    <tr><td colSpan={6} className="text-center py-12">
                                        <Loader2 className="w-6 h-6 animate-spin text-brand-400 mx-auto" />
                                    </td></tr>
                                ) : leads.length === 0 ? (
                                    <tr><td colSpan={6} className="text-center py-12 text-slate-500 text-sm">No leads found</td></tr>
                                ) : leads.map(lead => (
                                    <tr key={lead.id} className="border-b border-white/[0.04] hover:bg-white/[0.03] transition-colors">
                                        <td className="px-4 py-3">
                                            <Link to={`/leads/${lead.id}`} className="flex items-center gap-3">
                                                <div className="w-8 h-8 bg-gradient-to-br from-brand-500 to-purple-600 rounded-full flex items-center justify-center text-white text-xs font-bold">
                                                    {lead.name?.[0]?.toUpperCase()}
                                                </div>
                                                <span className="text-white text-sm font-medium hover:text-brand-400 transition-colors">{lead.name}</span>
                                            </Link>
                                        </td>
                                        <td className="px-4 py-3 text-slate-400 text-sm">{lead.email || lead.phone || '—'}</td>
                                        <td className="px-4 py-3 text-slate-400 text-sm capitalize">{lead.source?.replace('_', ' ')}</td>
                                        <td className="px-4 py-3"><span className={`badge-${lead.status}`}>{lead.status}</span></td>
                                        <td className="px-4 py-3"><ScoreBadge score={lead.score} is_hot={lead.is_hot} /></td>
                                        <td className="px-4 py-3">
                                            <div className="flex items-center gap-3">
                                                <button
                                                    onClick={(e) => handleQualify(lead.id, e)}
                                                    disabled={loading}
                                                    className="text-xs text-brand-400 hover:text-brand-300 disabled:opacity-50 flex items-center gap-1 transition-colors"
                                                >
                                                    <RefreshCw className={`w-3 h-3 ${loading ? 'animate-spin' : ''}`} /> Score
                                                </button>
                                                <button
                                                    onClick={(e) => handleStartCall(lead.id, e)}
                                                    disabled={loading || !lead.phone}
                                                    className="text-xs text-brand-400 hover:text-brand-300 disabled:opacity-30 disabled:cursor-not-allowed flex items-center gap-1 transition-colors"
                                                    title={!lead.phone ? "Lead has no phone number" : "Start AI Call"}
                                                >
                                                    <Phone className="w-3 h-3" /> Call
                                                </button>
                                                <button
                                                    onClick={(e) => handleStartChat(lead.id, e)}
                                                    disabled={loading}
                                                    className="text-xs text-brand-400 hover:text-brand-300 disabled:opacity-50 flex items-center gap-1 transition-colors"
                                                >
                                                    <MessageSquare className="w-3 h-3" /> Chat
                                                </button>
                                            </div>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>

                    {/* Pagination */}
                    {total > 20 && (
                        <div className="flex items-center justify-between px-4 py-3 border-t border-white/[0.06]">
                            <p className="text-slate-500 text-sm">Showing {(page - 1) * 20 + 1}–{Math.min(page * 20, total)} of {total}</p>
                            <div className="flex gap-2">
                                <button className="btn-secondary py-1.5 px-3 text-sm" onClick={() => setPage(p => p - 1)} disabled={page === 1}>← Prev</button>
                                <button className="btn-secondary py-1.5 px-3 text-sm" onClick={() => setPage(p => p + 1)} disabled={page * 20 >= total}>Next →</button>
                            </div>
                        </div>
                    )}
                </div>
            ) : (
                <KanbanView leads={leads} onUpdateStatus={handleUpdateStatus} />
            )}

            {showCreate && <CreateLeadModal onClose={() => setShowCreate(false)} onCreated={fetchLeads} />}
        </div>
    )
}
