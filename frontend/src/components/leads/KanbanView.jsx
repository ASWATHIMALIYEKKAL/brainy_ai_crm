import { useState } from 'react'
import { Link } from 'react-router-dom'
import { MoreVertical, DollarSign, Calendar, RefreshCw, Flame } from 'lucide-react'

const STAGES = ['new', 'contacted', 'qualified', 'proposal', 'won', 'lost']

export default function KanbanView({ leads, onUpdateStatus }) {
    const [draggingId, setDraggingId] = useState(null)

    const columns = STAGES.reduce((acc, stage) => {
        acc[stage] = leads.filter(l => l.status === stage)
        return acc
    }, {})

    const handleDragStart = (id) => setDraggingId(id)
    const handleDragOver = (e) => e.preventDefault()

    const handleDrop = (stage) => {
        if (!draggingId) return
        onUpdateStatus(draggingId, stage)
        setDraggingId(null)
    }

    return (
        <div className="flex gap-4 overflow-x-auto pb-6 min-h-[600px] snap-x scroll-smooth">
            {STAGES.map(stage => (
                <div
                    key={stage}
                    className="flex-shrink-0 w-80 flex flex-col snap-start"
                    onDragOver={handleDragOver}
                    onDrop={() => handleDrop(stage)}
                >
                    <div className="flex items-center justify-between mb-4 px-1">
                        <div className="flex items-center gap-2">
                            <h3 className="text-white font-semibold capitalize text-sm">{stage}</h3>
                            <span className="bg-white/10 text-slate-400 text-[10px] px-2 py-0.5 rounded-full">
                                {columns[stage].length}
                            </span>
                        </div>
                        <button className="text-slate-500 hover:text-white transition-colors">
                            <MoreVertical className="w-4 h-4" />
                        </button>
                    </div>

                    <div className={`flex-1 space-y-3 p-2 rounded-2xl transition-colors duration-200 ${draggingId ? 'bg-white/[0.02] border-2 border-dashed border-white/10' : ''}`}>
                        {columns[stage].map(lead => (
                            <div
                                key={lead.id}
                                draggable
                                onDragStart={() => handleDragStart(lead.id)}
                                className={`glass-card-hover p-4 cursor-grab active:cursor-grabbing group animate-fade-in relative ${lead.is_hot ? 'border-brand-500/30 bg-brand-500/[0.02]' : ''}`}
                            >
                                {lead.is_hot && (
                                    <div className="absolute -top-1 -right-1 bg-orange-500 text-white p-1 rounded-full shadow-lg shadow-orange-500/20 animate-pulse z-10">
                                        <Flame className="w-2.5 h-2.5" />
                                    </div>
                                )}
                                <div className="flex justify-between items-start mb-2">
                                    <Link to={`/leads/${lead.id}`} className="text-white text-sm font-medium hover:text-brand-400 transition-colors">
                                        {lead.name}
                                    </Link>
                                    <span className={`text-[10px] font-bold ${lead.score >= 70 ? 'text-green-400' : lead.score >= 40 ? 'text-amber-400' : 'text-slate-500'}`}>
                                        {lead.score ?? 0}
                                    </span>
                                </div>

                                <div className="flex items-center gap-3 text-slate-500 text-[11px] mb-1">
                                    <span className="capitalize">{lead.source?.replace('_', ' ')}</span>
                                    <span>•</span>
                                    <span className="truncate max-w-[120px]">{lead.email || lead.phone || 'No contact'}</span>
                                </div>

                                {lead.conversion_probability > 0 && (
                                    <p className="text-[10px] text-brand-400 font-medium mb-1">
                                        {lead.conversion_probability}% conv. prob.
                                    </p>
                                )}

                                <div className="flex items-center justify-between pt-3 border-t border-white/[0.04]">
                                    <div className="flex items-center gap-1.5 text-slate-400">
                                        <DollarSign className="w-3 h-3 text-green-500" />
                                        <span className="text-xs font-semibold text-white">
                                            ₹{lead.deal_value?.toLocaleString() || '0'}
                                        </span>
                                    </div>
                                    <div className="flex items-center gap-1.5 text-slate-500">
                                        <Calendar className="w-3 h-3" />
                                        <span className="text-[10px]">
                                            {lead.expected_close_date ? new Date(lead.expected_close_date).toLocaleDateString() : 'Set date'}
                                        </span>
                                    </div>
                                </div>
                            </div>
                        ))}

                        {columns[stage].length === 0 && (
                            <div className="h-24 border border-dashed border-white/5 rounded-xl flex items-center justify-center text-slate-600 text-xs italic">
                                Drop leads here
                            </div>
                        )}
                    </div>
                </div>
            ))}
        </div>
    )
}
