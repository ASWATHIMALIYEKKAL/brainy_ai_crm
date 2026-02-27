import { useEffect, useState } from 'react'
import { analyticsApi } from '../api/analyticsApi'
import { leadsApi } from '../api/leadsApi'
import { Users, TrendingUp, MessageSquare, Target, Zap, ArrowUpRight, DollarSign } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { Link } from 'react-router-dom'

const STATUS_COLORS = {
    new: '#6366f1', contacted: '#f59e0b', qualified: '#a855f7',
    proposal: '#f97316', won: '#22c55e', lost: '#ef4444',
}

function StatCard({ icon: Icon, label, value, color, sub }) {
    return (
        <div className="glass-card-hover p-5 animate-fade-in">
            <div className="flex items-start justify-between mb-4">
                <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${color}`}>
                    <Icon className="w-5 h-5 text-white" />
                </div>
                <ArrowUpRight className="w-4 h-4 text-slate-500" />
            </div>
            <p className="text-slate-400 text-sm">{label}</p>
            <p className="text-white text-3xl font-bold mt-0.5">{value ?? '—'}</p>
            {sub && <p className="text-slate-500 text-xs mt-1">{sub}</p>}
        </div>
    )
}

export default function DashboardPage() {
    const [metrics, setMetrics] = useState(null)
    const [pipeline, setPipeline] = useState([])
    const [recentLeads, setRecentLeads] = useState([])
    const [insights, setInsights] = useState('')
    const [health, setHealth] = useState(null)
    const [churnRisks, setChurnRisks] = useState([])
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        const fetchAll = async () => {
            try {
                const [mRes, pRes, lRes, iRes] = await Promise.allSettled([
                    analyticsApi.dashboard(),
                    analyticsApi.pipeline(),
                    leadsApi.list({ page: 1, page_size: 5 }),
                    analyticsApi.insights(),
                ])
                if (mRes.status === 'fulfilled') {
                    setMetrics(mRes.value.data)
                    setHealth(mRes.value.data.pipeline_health)
                    setChurnRisks(mRes.value.data.churn_risks || [])
                }
                if (pRes.status === 'fulfilled') setPipeline(pRes.value.data.stages || [])
                if (lRes.status === 'fulfilled') setRecentLeads(lRes.value.data.leads || [])
                if (iRes.status === 'fulfilled') setInsights(iRes.value.data.insights || '')
            } finally {
                setLoading(false)
            }
        }
        fetchAll()
    }, [])

    if (loading) return (
        <div className="flex items-center justify-center h-64">
            <div className="w-8 h-8 border-2 border-brand-500 border-t-transparent rounded-full animate-spin" />
        </div>
    )

    return (
        <div className="space-y-6 animate-fade-in">
            {/* KPI Cards */}
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
                <StatCard icon={Users} label="Total Leads" value={metrics?.total_leads} color="bg-indigo-600" sub={`${metrics?.new_leads} new leads`} />
                <StatCard icon={DollarSign} label="Pipeline Value" value={`₹${metrics?.revenue_pipeline?.toLocaleString() ?? 0}`} color="bg-green-600" sub="Total potential" />
                <StatCard icon={Target} label="Conversion" value={`${metrics?.conversion_rate ?? 0}%`} color="bg-purple-600" sub="Won leads ratio" />
                <StatCard icon={MessageSquare} label="Conversations" value={metrics?.total_conversations} color="bg-orange-600" sub="AI active chats" />
            </div>

            {/* Pipeline Chart + AI Insights Row */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
                {/* Pipeline Revenue Chart */}
                <div className="glass-card p-5 lg:col-span-2">
                    <div className="flex items-center justify-between mb-4">
                        <h3 className="text-white font-semibold flex items-center gap-2">
                            <Target className="w-4 h-4 text-brand-400" /> Pipeline Revenue
                        </h3>
                        <span className="text-slate-500 text-xs italic">Value per stage (₹)</span>
                    </div>
                    {pipeline.length > 0 ? (
                        <ResponsiveContainer width="100%" height={200}>
                            <BarChart data={pipeline.map(p => ({ ...p, revenue: metrics?.revenue_by_status?.[p.status] || 0 }))} barSize={36}>
                                <XAxis dataKey="status" tick={{ fill: '#94a3b8', fontSize: 12 }} axisLine={false} tickLine={false} />
                                <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} axisLine={false} tickLine={false} />
                                <Tooltip
                                    contentStyle={{ background: '#15152a', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 12, color: '#f1f5f9' }}
                                    cursor={{ fill: 'rgba(99,102,241,0.1)' }}
                                    formatter={(value) => [`₹${value.toLocaleString()}`, 'Revenue']}
                                />
                                <Bar dataKey="revenue" radius={[6, 6, 0, 0]}>
                                    {pipeline.map((entry, i) => (
                                        <Cell key={i} fill={STATUS_COLORS[entry.status] || '#6366f1'} />
                                    ))}
                                </Bar>
                            </BarChart>
                        </ResponsiveContainer>
                    ) : (
                        <div className="h-48 flex items-center justify-center text-slate-500 text-sm">No revenue data. Add deal values!</div>
                    )}
                </div>

                {/* Pipeline Bar Chart */}
                <div className="glass-card p-5 lg:col-span-2">
                    <h3 className="text-white font-semibold mb-4 flex items-center gap-2">
                        <Target className="w-4 h-4 text-brand-400" /> Leads by Stage
                    </h3>
                    {pipeline.length > 0 ? (
                        <ResponsiveContainer width="100%" height={200}>
                            <BarChart data={pipeline} barSize={36}>
                                <XAxis dataKey="status" tick={{ fill: '#94a3b8', fontSize: 12 }} axisLine={false} tickLine={false} />
                                <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} axisLine={false} tickLine={false} />
                                <Tooltip
                                    contentStyle={{ background: '#15152a', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 12, color: '#f1f5f9' }}
                                    cursor={{ fill: 'rgba(99,102,241,0.1)' }}
                                    formatter={(value) => [value.toLocaleString(), 'Leads']}
                                />
                                <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                                    {pipeline.map((entry, i) => (
                                        <Cell key={i} fill={STATUS_COLORS[entry.status] || '#6366f1'} />
                                    ))}
                                </Bar>
                            </BarChart>
                        </ResponsiveContainer>
                    ) : (
                        <div className="h-48 flex items-center justify-center text-slate-500 text-sm">No lead data. Add your first lead!</div>
                    )}
                </div>

                {/* AI Insights & Health */}
                <div className="space-y-4">
                    <div className="glass-card p-5">
                        <h3 className="text-white font-semibold mb-3 flex items-center gap-2">
                            <Zap className="w-4 h-4 text-brand-400" /> Pipeline Health
                        </h3>
                        {health ? (
                            <div className="space-y-2">
                                <div className="flex items-end justify-between">
                                    <span className={`text-2xl font-bold ${health.score >= 80 ? 'text-green-400' : health.score >= 50 ? 'text-yellow-400' : 'text-red-400'}`}>
                                        {health.score}%
                                    </span>
                                    <span className="text-slate-500 text-xs badge-gray uppercase">{health.status}</span>
                                </div>
                                <div className="w-full bg-white/10 h-1.5 rounded-full overflow-hidden">
                                    <div className={`h-full transition-all duration-1000 ${health.score >= 80 ? 'bg-green-500' : health.score >= 50 ? 'bg-yellow-500' : 'bg-red-500'}`}
                                        style={{ width: `${health.score}%` }} />
                                </div>
                                <p className="text-slate-500 text-xs mt-2">{health.stagnant_leads} stagnant leads detected</p>
                            </div>
                        ) : <div className="h-20 animate-pulse bg-white/5 rounded-lg" />}
                    </div>

                    <div className="glass-card p-5">
                        <h3 className="text-white font-semibold mb-3 flex items-center gap-2">
                            <Target className="w-4 h-4 text-brand-400" /> Churn Risks
                        </h3>
                        <div className="space-y-3">
                            {churnRisks.length > 0 ? churnRisks.map((risk, i) => (
                                <div key={i} className="p-3 bg-red-500/10 border border-red-500/20 rounded-xl">
                                    <p className="text-white text-xs font-semibold">{risk.name}</p>
                                    <p className="text-red-400 text-[10px] mt-1 line-clamp-1">{risk.risk_reason}</p>
                                </div>
                            )) : <p className="text-slate-500 text-xs italic">No high-risk leads detected.</p>}
                        </div>
                    </div>
                </div>
            </div>

            {/* Recent Leads */}
            <div className="glass-card p-5">
                <div className="flex items-center justify-between mb-4">
                    <h3 className="text-white font-semibold">Recent Leads</h3>
                    <Link to="/leads" className="text-brand-400 text-sm hover:text-brand-300 transition-colors">View all →</Link>
                </div>
                {recentLeads.length > 0 ? (
                    <div className="space-y-2">
                        {recentLeads.map(lead => (
                            <Link key={lead.id} to={`/leads/${lead.id}`}
                                className="flex items-center gap-4 p-3 rounded-xl hover:bg-white/[0.04] transition-all">
                                <div className="w-9 h-9 bg-gradient-to-br from-brand-500 to-purple-600 rounded-full flex items-center justify-center text-white font-bold text-sm flex-shrink-0">
                                    {lead.name?.[0]?.toUpperCase() || '?'}
                                </div>
                                <div className="flex-1 min-w-0">
                                    <p className="text-white text-sm font-medium truncate">{lead.name}</p>
                                    <p className="text-slate-500 text-xs truncate">{lead.email || lead.phone || lead.source}</p>
                                </div>
                                <div className="text-right flex-shrink-0">
                                    <p className={`text-sm font-bold ${lead.score >= 70 ? 'score-high' : lead.score >= 40 ? 'score-mid' : 'score-low'}`}>
                                        {lead.score ?? 0}
                                    </p>
                                    <p className="text-slate-500 text-xs">score</p>
                                </div>
                                <span className={`badge-${lead.status}`}>{lead.status}</span>
                            </Link>
                        ))}
                    </div>
                ) : (
                    <div className="text-center py-8 text-slate-500 text-sm">
                        No leads yet.{' '}
                        <Link to="/leads" className="text-brand-400 hover:underline">Add your first lead →</Link>
                    </div>
                )}
            </div>
        </div>
    )
}
