import { useEffect, useState } from 'react'
import { campaignsApi } from '../api/campaignsApi'
import { Plus, Send, BarChart3, X, Loader2, Megaphone } from 'lucide-react'
import toast from 'react-hot-toast'

function CreateCampaignModal({ onClose, onCreated }) {
    const [form, setForm] = useState({ name: '', type: 'email', message_template: '', target_filters: {} })
    const [loading, setLoading] = useState(false)

    const handleSubmit = async (e) => {
        e.preventDefault()
        setLoading(true)
        try {
            await campaignsApi.create(form)
            toast.success('Campaign created!')
            onCreated()
            onClose()
        } catch { toast.error('Failed to create campaign') }
        finally { setLoading(false) }
    }

    return (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
            <div className="glass-card w-full max-w-md p-6 animate-slide-up">
                <div className="flex items-center justify-between mb-5">
                    <h2 className="text-white font-semibold text-lg">New Campaign</h2>
                    <button onClick={onClose}><X className="w-5 h-5 text-slate-400 hover:text-white" /></button>
                </div>
                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="text-slate-300 text-sm font-medium block mb-1.5">Campaign Name *</label>
                        <input className="input-field" placeholder="Q1 Follow-up Campaign" value={form.name}
                            onChange={e => setForm(f => ({ ...f, name: e.target.value }))} required />
                    </div>
                    <div>
                        <label className="text-slate-300 text-sm font-medium block mb-1.5">Channel</label>
                        <select className="input-field" value={form.type} onChange={e => setForm(f => ({ ...f, type: e.target.value }))}>
                            <option value="email">Email</option>
                            <option value="whatsapp">WhatsApp</option>
                            <option value="sms">SMS</option>
                        </select>
                    </div>
                    <div>
                        <label className="text-slate-300 text-sm font-medium block mb-1.5">Message Template *</label>
                        <textarea className="input-field h-28 resize-none" placeholder="Hi {{name}}, I wanted to follow up..." value={form.message_template}
                            onChange={e => setForm(f => ({ ...f, message_template: e.target.value }))} required />
                    </div>
                    <div className="flex gap-3 pt-2">
                        <button type="button" onClick={onClose} className="btn-secondary flex-1">Cancel</button>
                        <button type="submit" className="btn-primary flex-1 flex items-center justify-center gap-2" disabled={loading}>
                            {loading && <Loader2 className="w-4 h-4 animate-spin" />}
                            Create
                        </button>
                    </div>
                </form>
            </div>
        </div>
    )
}

const TYPE_COLORS = { email: 'bg-blue-500/15 text-blue-400', whatsapp: 'bg-green-500/15 text-green-400', sms: 'bg-orange-500/15 text-orange-400' }
const STATUS_COLORS = { draft: 'text-slate-400', active: 'text-yellow-400', completed: 'text-green-400', paused: 'text-orange-400' }

export default function CampaignsPage() {
    const [campaigns, setCampaigns] = useState([])
    const [loading, setLoading] = useState(true)
    const [showCreate, setShowCreate] = useState(false)
    const [launching, setLaunching] = useState(null)

    const fetchCampaigns = () => campaignsApi.list().then(r => { setCampaigns(r.data || []); setLoading(false) })
    useEffect(() => { fetchCampaigns() }, [])

    const handleLaunch = async (id) => {
        setLaunching(id)
        try {
            await campaignsApi.launch(id)
            toast.success('Campaign launched!')
            fetchCampaigns()
        } catch { toast.error('Launch failed') }
        finally { setLaunching(null) }
    }

    return (
        <div className="space-y-4 animate-fade-in">
            <div className="flex items-center justify-between">
                <div>
                    <h2 className="text-white font-semibold text-lg">Campaigns</h2>
                    <p className="text-slate-500 text-sm">{campaigns.length} campaigns</p>
                </div>
                <button onClick={() => setShowCreate(true)} className="btn-primary flex items-center gap-2">
                    <Plus className="w-4 h-4" /> New Campaign
                </button>
            </div>

            {loading ? (
                <div className="flex justify-center py-12"><Loader2 className="w-6 h-6 animate-spin text-brand-400" /></div>
            ) : campaigns.length === 0 ? (
                <div className="glass-card p-12 text-center">
                    <Megaphone className="w-12 h-12 text-slate-600 mx-auto mb-3" />
                    <p className="text-slate-400 font-medium mb-1">No campaigns yet</p>
                    <p className="text-slate-500 text-sm mb-4">Create your first automated campaign to reach leads at scale.</p>
                    <button onClick={() => setShowCreate(true)} className="btn-primary">Create Campaign</button>
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {campaigns.map(camp => (
                        <div key={camp.id} className="glass-card-hover p-5 space-y-4">
                            <div className="flex items-start justify-between">
                                <div>
                                    <h3 className="text-white font-semibold">{camp.name}</h3>
                                    <p className={`text-xs font-semibold mt-1 capitalize ${STATUS_COLORS[camp.status]}`}>{camp.status}</p>
                                </div>
                                <span className={`px-2.5 py-1 rounded-full text-xs font-semibold ${TYPE_COLORS[camp.type]}`}>
                                    {camp.type}
                                </span>
                            </div>

                            <p className="text-slate-400 text-sm line-clamp-2">{camp.message_template}</p>

                            <div className="flex items-center gap-2 text-xs text-slate-500">
                                <BarChart3 className="w-3.5 h-3.5" />
                                {new Date(camp.created_at).toLocaleDateString()}
                            </div>

                            {camp.status === 'draft' && (
                                <button
                                    onClick={() => handleLaunch(camp.id)}
                                    disabled={launching === camp.id}
                                    className="btn-primary w-full flex items-center justify-center gap-2 text-sm py-2"
                                >
                                    {launching === camp.id ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
                                    {launching === camp.id ? 'Launching...' : 'Launch Campaign'}
                                </button>
                            )}
                            {camp.status === 'completed' && (
                                <div className="flex items-center gap-1.5 text-green-400 text-sm font-medium">
                                    <span className="w-2 h-2 bg-green-400 rounded-full" /> Completed
                                </div>
                            )}
                        </div>
                    ))}
                </div>
            )}

            {showCreate && <CreateCampaignModal onClose={() => setShowCreate(false)} onCreated={fetchCampaigns} />}
        </div>
    )
}
