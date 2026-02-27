import { useEffect, useState } from 'react'
import { callsApi } from '../api/callsApi'
import { Phone, Clock, FileText, User, ChevronRight, Loader2, Search } from 'lucide-react'

export default function CallsPage() {
    const [calls, setCalls] = useState([])
    const [loading, setLoading] = useState(true)
    const [search, setSearch] = useState('')

    const fetchCalls = async () => {
        setLoading(true)
        try {
            const res = await callsApi.getLogs()
            setCalls(res.data || [])
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        fetchCalls()
    }, [])

    const filteredCalls = calls.filter(c =>
        c.lead_id?.toLowerCase().includes(search.toLowerCase()) ||
        c.status?.toLowerCase().includes(search.toLowerCase())
    )

    return (
        <div className="space-y-6 animate-fade-in">
            <div className="flex items-center justify-between">
                <div>
                    <h2 className="text-white font-semibold text-2xl">AI Call Logs</h2>
                    <p className="text-slate-500 text-sm">Review interaction transcripts and AI summaries</p>
                </div>
                <div className="relative w-64">
                    <Search className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
                    <input
                        className="input-field pl-9"
                        placeholder="Search logs..."
                        value={search}
                        onChange={e => setSearch(e.target.value)}
                    />
                </div>
            </div>

            {loading ? (
                <div className="flex justify-center py-20">
                    <Loader2 className="w-8 h-8 animate-spin text-brand-500" />
                </div>
            ) : filteredCalls.length === 0 ? (
                <div className="glass-card p-12 text-center text-slate-500">
                    <Phone className="w-12 h-12 mx-auto mb-4 opacity-10" />
                    <p>No call logs found.</p>
                </div>
            ) : (
                <div className="grid grid-cols-1 gap-4">
                    {filteredCalls.map(call => (
                        <div key={call.id} className="glass-card hover:bg-white/[0.03] transition-all p-5 group">
                            <div className="flex flex-wrap items-start justify-between gap-4">
                                <div className="flex items-start gap-4">
                                    <div className="w-10 h-10 rounded-full bg-blue-500/10 flex items-center justify-center text-blue-400">
                                        <Phone className="w-5 h-5" />
                                    </div>
                                    <div>
                                        <div className="flex items-center gap-2 mb-1">
                                            <span className="text-white font-medium">Outbound Call</span>
                                            <span className={`px-2 py-0.5 rounded-full text-[10px] uppercase font-bold ${call.status === 'completed' ? 'bg-green-500/10 text-green-400' : 'bg-yellow-500/10 text-yellow-400'
                                                }`}>
                                                {call.status}
                                            </span>
                                        </div>
                                        <div className="flex items-center gap-4 text-xs text-slate-500">
                                            <span className="flex items-center gap-1"><User className="w-3 h-3" /> {call.lead_id}</span>
                                            <span className="flex items-center gap-1"><Clock className="w-3 h-3" /> {new Date(call.created_at).toLocaleString()}</span>
                                            {call.duration_seconds > 0 && <span>{call.duration_seconds}s</span>}
                                        </div>
                                    </div>
                                </div>
                                <div className="flex items-center gap-2">
                                    <span className="text-xs text-slate-500">Sentiment:</span>
                                    <div className="w-24 h-1.5 bg-white/10 rounded-full overflow-hidden">
                                        <div
                                            className={`h-full ${call.sentiment_score > 0 ? 'bg-green-500' : 'bg-red-500'}`}
                                            style={{ width: `${Math.abs(call.sentiment_score * 100)}%`, marginLeft: call.sentiment_score < 0 ? 'auto' : '0' }}
                                        />
                                    </div>
                                </div>
                            </div>

                            {call.ai_summary && (
                                <div className="mt-4 p-3 rounded-lg bg-brand-500/5 border border-brand-500/10">
                                    <div className="flex items-center gap-2 text-brand-400 text-xs font-bold uppercase mb-2">
                                        <FileText className="w-3 h-3" /> AI Summary
                                    </div>
                                    <p className="text-slate-300 text-sm italic">"{call.ai_summary}"</p>
                                </div>
                            )}

                            {call.transcript && (
                                <details className="mt-4 cursor-pointer">
                                    <summary className="text-xs text-slate-500 hover:text-white flex items-center gap-1 outline-none">
                                        <ChevronRight className="w-3 h-3 group-open:rotate-90 transition-transform" /> View Full Transcript
                                    </summary>
                                    <div className="mt-2 p-4 rounded-lg bg-black/40 text-slate-400 text-xs font-mono whitespace-pre-wrap border border-white/5 max-h-40 overflow-y-auto">
                                        {call.transcript}
                                    </div>
                                </details>
                            )}
                        </div>
                    ))}
                </div>
            )}
        </div>
    )
}
