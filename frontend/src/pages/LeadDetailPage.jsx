import { useEffect, useState } from 'react'
import { useNavigate, useParams, Link } from 'react-router-dom'
import { leadsApi } from '../api/leadsApi'
import { callsApi } from '../api/callsApi'
import { ArrowLeft, Phone, Mail, Tag, TrendingUp, MessageSquare, Zap, Clock } from 'lucide-react'
import toast from 'react-hot-toast'

function ScoreRing({ score }) {
    const r = 44, c = 2 * Math.PI * r
    const dash = c * (score / 100)
    const color = score >= 70 ? '#22c55e' : score >= 40 ? '#f59e0b' : '#ef4444'
    return (
        <div className="flex flex-col items-center">
            <svg width="120" height="120" viewBox="0 0 110 110">
                <circle cx="55" cy="55" r={r} fill="none" stroke="rgba(255,255,255,0.07)" strokeWidth="12" />
                <circle cx="55" cy="55" r={r} fill="none" stroke={color} strokeWidth="12"
                    strokeDasharray={`${dash} ${c}`} strokeLinecap="round" transform="rotate(-90 55 55)"
                    style={{ transition: 'stroke-dasharray 1s ease' }} />
                <text x="55" y="55" dominantBaseline="middle" textAnchor="middle" fill={color} fontSize="24" fontWeight="bold">{score ?? 0}</text>
                <text x="55" y="72" dominantBaseline="middle" textAnchor="middle" fill="#94a3b8" fontSize="10">AI Score</text>
            </svg>
        </div>
    )
}

export default function LeadDetailPage() {
    const { id } = useParams()
    const [lead, setLead] = useState(null)
    const [timeline, setTimeline] = useState([])
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        const fetchData = async () => {
            try {
                const [leadRes, tlRes] = await Promise.all([leadsApi.get(id), leadsApi.timeline(id)])
                setLead(leadRes.data)
                setTimeline(tlRes.data.timeline || [])
            } catch { toast.error('Lead not found') }
            finally { setLoading(false) }
        }
        fetchData()
    }, [id])

    const navigate = useNavigate()

    const [actionLoading, setActionLoading] = useState(false)

    const handleStartChat = async () => {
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

    const handleStartCall = async () => {
        const tid = toast.loading('Initiating AI Call...')
        setActionLoading(true)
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
        } finally {
            setActionLoading(false)
        }
    }

    const handleRequalify = async () => {
        const tid = toast.loading('AI Re-qualifying...')
        setActionLoading(true)
        try {
            await leadsApi.qualify(id)
            toast.success('AI re-qualification complete!', { id: tid })
            const res = await leadsApi.get(id)
            setLead(res.data)
        } catch (err) {
            const msg = err.response?.data?.detail || 'Failed to re-qualify'
            toast.error(msg, { id: tid })
        } finally {
            setActionLoading(false)
        }
    }

    if (loading) return <div className="flex justify-center py-20"><div className="w-8 h-8 border-2 border-brand-500 border-t-transparent rounded-full animate-spin" /></div>
    if (!lead) return <div className="text-center text-slate-400 py-20">Lead not found.</div>

    return (
        <div className="space-y-5 animate-fade-in">
            {/* Back */}
            <Link to="/leads" className="inline-flex items-center gap-2 text-slate-400 hover:text-white text-sm transition-colors">
                <ArrowLeft className="w-4 h-4" /> Back to Leads
            </Link>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
                {/* Score + Profile Card */}
                <div className="glass-card p-6 flex flex-col items-center gap-4">
                    <ScoreRing score={Math.round(lead.score || 0)} />
                    <div className="text-center">
                        <h2 className="text-white text-xl font-bold">{lead.name}</h2>
                        <p className="text-slate-400 text-sm capitalize">{lead.source?.replace('_', ' ')} • {lead.status}</p>
                    </div>
                    <div className="w-full space-y-2 text-sm">
                        {lead.email && <div className="flex items-center gap-2 text-slate-400"><Mail className="w-4 h-4 flex-shrink-0 text-brand-400" />{lead.email}</div>}
                        {lead.phone && <div className="flex items-center gap-2 text-slate-400"><Phone className="w-4 h-4 flex-shrink-0 text-brand-400" />{lead.phone}</div>}
                        {lead.tags?.length > 0 && (
                            <div className="flex items-start gap-2 text-slate-400">
                                <Tag className="w-4 h-4 flex-shrink-0 text-brand-400 mt-0.5" />
                                <div className="flex flex-wrap gap-1">
                                    {lead.tags.map((t, i) => <span key={i} className="px-2 py-0.5 bg-brand-500/15 text-brand-400 rounded-full text-xs">{t}</span>)}
                                </div>
                            </div>
                        )}
                    </div>
                    <div className="w-full space-y-2">
                        <button
                            onClick={handleRequalify}
                            disabled={actionLoading}
                            className="btn-primary w-full flex items-center justify-center gap-2 text-sm disabled:opacity-50"
                        >
                            <Zap className={`w-4 h-4 ${actionLoading ? 'animate-pulse' : ''}`} /> Re-qualify with AI
                        </button>
                        <button
                            onClick={handleStartCall}
                            disabled={actionLoading || !lead.phone}
                            className="btn-secondary w-full flex items-center justify-center gap-2 text-sm bg-blue-500/10 hover:bg-blue-500/20 text-blue-400 border-blue-500/20 disabled:opacity-30 disabled:cursor-not-allowed"
                            title={!lead.phone ? "Lead has no phone number" : "Start AI Call"}
                        >
                            <Phone className="w-4 h-4" /> Start AI Call
                        </button>
                        <button
                            onClick={handleStartChat}
                            disabled={actionLoading}
                            className="btn-secondary w-full flex items-center justify-center gap-2 text-sm disabled:opacity-50"
                        >
                            <MessageSquare className="w-4 h-4" /> Start AI Chat
                        </button>
                    </div>
                </div>

                {/* Details + AI info */}
                <div className="lg:col-span-2 space-y-4">
                    {/* AI Analysis */}
                    {lead.ai_reasoning && (
                        <div className="glass-card p-5">
                            <h3 className="text-white font-semibold mb-3 flex items-center gap-2">
                                <Zap className="w-4 h-4 text-brand-400" /> AI Analysis
                            </h3>
                            <div className="grid grid-cols-2 gap-3 mb-3">
                                <div className="bg-white/[0.04] rounded-xl p-3">
                                    <p className="text-slate-500 text-xs mb-1">Conversion Probability</p>
                                    <p className="text-white font-bold">{Math.round((lead.conversion_probability || 0) * 100)}%</p>
                                </div>
                                <div className="bg-white/[0.04] rounded-xl p-3">
                                    <p className="text-slate-500 text-xs mb-1">Recommendation</p>
                                    <p className="text-white font-bold capitalize">{lead.ai_recommendation || 'Pending'}</p>
                                </div>
                            </div>
                            <p className="text-slate-400 text-sm leading-relaxed">{lead.ai_reasoning}</p>
                        </div>
                    )}

                    {/* Activity Timeline */}
                    <div className="glass-card p-5">
                        <h3 className="text-white font-semibold mb-4 flex items-center gap-2">
                            <Clock className="w-4 h-4 text-brand-400" /> Activity Timeline
                        </h3>
                        {timeline.length > 0 ? (
                            <div className="space-y-3">
                                {timeline.slice(0, 10).map((item, i) => (
                                    <div key={i} className="flex items-start gap-3">
                                        <div className="w-2 h-2 bg-brand-500 rounded-full mt-1.5 flex-shrink-0" />
                                        <div>
                                            <p className="text-slate-300 text-sm capitalize">
                                                {item.type === 'conversation' && `Conversation via ${item.channel}`}
                                                {item.type === 'call' && `Call – ${item.status} (${item.duration}s)`}
                                                {item.type === 'agent_action' && `${item.agent} Agent – ${item.action}`}
                                            </p>
                                            <p className="text-slate-500 text-xs">
                                                {item.date ? new Date(item.date).toLocaleString() : ''}
                                            </p>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <p className="text-slate-500 text-sm">No activity yet.</p>
                        )}
                    </div>
                </div>
            </div>
        </div>
    )
}
