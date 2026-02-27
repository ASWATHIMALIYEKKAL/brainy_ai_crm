import { useEffect, useState } from 'react'
import { analyticsApi } from '../api/analyticsApi'
import { BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import { BarChart3, TrendingUp, Zap, Loader2, RefreshCw } from 'lucide-react'
import toast from 'react-hot-toast'

const PIE_COLORS = ['#6366f1', '#a855f7', '#22c55e', '#f59e0b', '#ef4444', '#f97316']

export default function AnalyticsPage() {
    const [pipeline, setPipeline] = useState([])
    const [metrics, setMetrics] = useState(null)
    const [insights, setInsights] = useState('')
    const [loading, setLoading] = useState(true)
    const [generating, setGenerating] = useState(false)

    const fetchData = async () => {
        setLoading(true)
        try {
            const [pRes, mRes, iRes] = await Promise.allSettled([
                analyticsApi.pipeline(),
                analyticsApi.dashboard(),
                analyticsApi.insights(),
            ])
            if (pRes.status === 'fulfilled') setPipeline(pRes.value.data.stages || [])
            if (mRes.status === 'fulfilled') setMetrics(mRes.value.data)
            if (iRes.status === 'fulfilled') setInsights(iRes.value.data.insights || '')
        } finally { setLoading(false) }
    }

    useEffect(() => { fetchData() }, [])

    const handleGenerateReport = async () => {
        setGenerating(true)
        try {
            const res = await analyticsApi.reports()
            setInsights(res.data.ai_insights || '')
            setMetrics(res.data.metrics)
            toast.success('Report generated with AI insights!')
        } catch { toast.error('Failed to generate report') }
        finally { setGenerating(false) }
    }

    if (loading) return <div className="flex justify-center py-20"><div className="w-8 h-8 border-2 border-brand-500 border-t-transparent rounded-full animate-spin" /></div>

    const stats = [
        { label: 'Total Leads', value: metrics?.total_leads ?? 0 },
        { label: 'New Leads', value: metrics?.new_leads ?? 0 },
        { label: 'Qualified', value: metrics?.qualified_leads ?? 0 },
        { label: 'Won', value: metrics?.won_leads ?? 0 },
        { label: 'Revenue Pipeline', value: `₹${(metrics?.revenue_pipeline ?? 0).toLocaleString()}` },
        { label: 'Conversion Rate', value: `${metrics?.conversion_rate ?? 0}%` },
        { label: 'Avg Score', value: metrics?.avg_score ?? 0 },
    ]

    return (
        <div className="space-y-5 animate-fade-in">
            <div className="flex items-center justify-between">
                <div><h2 className="text-white font-semibold text-lg">Analytics & Reports</h2>
                    <p className="text-slate-500 text-sm">AI-powered sales intelligence</p></div>
                <button onClick={handleGenerateReport} disabled={generating} className="btn-primary flex items-center gap-2">
                    {generating ? <Loader2 className="w-4 h-4 animate-spin" /> : <RefreshCw className="w-4 h-4" />}
                    {generating ? 'Generating...' : 'Generate Report'}
                </button>
            </div>

            {/* KPI Summary */}
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
                {stats.map(s => (
                    <div key={s.label} className="glass-card p-4 text-center">
                        <p className="text-white text-2xl font-bold">{s.value}</p>
                        <p className="text-slate-500 text-xs mt-1">{s.label}</p>
                    </div>
                ))}
            </div>

            {/* Charts Row */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
                {/* Bar Chart */}
                <div className="glass-card p-5">
                    <h3 className="text-white font-semibold mb-4 flex items-center gap-2">
                        <BarChart3 className="w-4 h-4 text-brand-400" /> Pipeline Distribution
                    </h3>
                    {pipeline.length > 0 ? (
                        <ResponsiveContainer width="100%" height={220}>
                            <BarChart data={pipeline} barSize={32}>
                                <XAxis dataKey="status" tick={{ fill: '#94a3b8', fontSize: 11 }} axisLine={false} tickLine={false} />
                                <YAxis tick={{ fill: '#94a3b8', fontSize: 11 }} axisLine={false} tickLine={false} />
                                <Tooltip contentStyle={{ background: '#15152a', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 12, color: '#f1f5f9' }} />
                                <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                                    {pipeline.map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
                                </Bar>
                            </BarChart>
                        </ResponsiveContainer>
                    ) : <p className="text-slate-500 text-sm text-center py-12">No data yet</p>}
                </div>

                {/* Pie Chart: Revenue by Status */}
                <div className="glass-card p-5">
                    <h3 className="text-white font-semibold mb-4 flex items-center gap-2">
                        <TrendingUp className="w-4 h-4 text-brand-400" /> Revenue Distribution (₹)
                    </h3>
                    {metrics?.revenue_by_status ? (
                        <ResponsiveContainer width="100%" height={220}>
                            <PieChart>
                                <Pie
                                    data={Object.entries(metrics.revenue_by_status).map(([k, v]) => ({ name: k, value: v }))}
                                    dataKey="value"
                                    nameKey="name"
                                    cx="50%" cy="50%" outerRadius={80}
                                    label={({ name, value }) => `${name}: ₹${value.toLocaleString()}`}
                                    labelLine={false}
                                >
                                    {Object.entries(metrics.revenue_by_status).map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
                                </Pie>
                                <Tooltip formatter={(value) => `₹${value.toLocaleString()}`} contentStyle={{ background: '#15152a', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 12, color: '#f1f5f9' }} />
                                <Legend verticalAlign="bottom" height={36} />
                            </PieChart>
                        </ResponsiveContainer>
                    ) : <p className="text-slate-500 text-sm text-center py-12">No revenue data yet</p>}
                </div>
            </div>

            {/* AI Insights */}
            <div className="glass-card p-5">
                <h3 className="text-white font-semibold mb-4 flex items-center gap-2">
                    <Zap className="w-4 h-4 text-brand-400" /> AI Business Insights
                </h3>
                {insights ? (
                    <div className="prose prose-invert max-w-none">
                        <div className="text-slate-300 text-sm leading-relaxed space-y-2">
                            {insights.split('\n').filter(Boolean).map((line, i) => (
                                <p key={i} className={line.trim().startsWith('•') || line.trim().startsWith('-') ? 'flex gap-2 items-start' : ''}>
                                    {(line.trim().startsWith('•') || line.trim().startsWith('-')) && <span className="text-brand-400 flex-shrink-0 mt-0.5">•</span>}
                                    {line.replace(/^[•\-\*]\s*/, '')}
                                </p>
                            ))}
                        </div>
                    </div>
                ) : (
                    <div className="text-center py-6">
                        <p className="text-slate-500 text-sm mb-3">No insights yet. Click "Generate Report" to get AI-powered business insights.</p>
                        <button onClick={handleGenerateReport} disabled={generating} className="btn-primary flex items-center gap-2 mx-auto">
                            <Zap className="w-4 h-4" /> Generate AI Insights
                        </button>
                    </div>
                )}
            </div>
        </div>
    )
}
