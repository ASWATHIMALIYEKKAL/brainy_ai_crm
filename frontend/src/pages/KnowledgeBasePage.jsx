import { useEffect, useState } from 'react'
import { knowledgeApi } from '../api/knowledgeApi'
import { Plus, Search, Trash2, Upload, Loader2, BookOpen, X } from 'lucide-react'
import toast from 'react-hot-toast'

function CreateDocModal({ onClose, onCreated }) {
    const [form, setForm] = useState({ title: '', content: '', doc_type: 'faq' })
    const [loading, setLoading] = useState(false)

    const handleSubmit = async (e) => {
        e.preventDefault()
        setLoading(true)
        try {
            await knowledgeApi.createDoc(form)
            toast.success('Document created and indexed for RAG!')
            onCreated()
            onClose()
        } catch { toast.error('Failed to create document') }
        finally { setLoading(false) }
    }

    return (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
            <div className="glass-card w-full max-w-md p-6 animate-slide-up">
                <div className="flex items-center justify-between mb-5">
                    <h2 className="text-white font-semibold text-lg">Add Knowledge Document</h2>
                    <button onClick={onClose}><X className="w-5 h-5 text-slate-400 hover:text-white" /></button>
                </div>
                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="text-slate-300 text-sm font-medium block mb-1.5">Title *</label>
                        <input className="input-field" placeholder="Product Pricing FAQ" value={form.title}
                            onChange={e => setForm(f => ({ ...f, title: e.target.value }))} required />
                    </div>
                    <div>
                        <label className="text-slate-300 text-sm font-medium block mb-1.5">Type</label>
                        <select className="input-field" value={form.doc_type} onChange={e => setForm(f => ({ ...f, doc_type: e.target.value }))}>
                            <option value="faq">FAQ</option>
                            <option value="product">Product Info</option>
                            <option value="policy">Policy</option>
                            <option value="script">Call Script</option>
                        </select>
                    </div>
                    <div>
                        <label className="text-slate-300 text-sm font-medium block mb-1.5">Content *</label>
                        <textarea className="input-field h-32 resize-none" placeholder="Q: What is the pricing?\nA: Our starter plan is ₹4,999/month..." value={form.content}
                            onChange={e => setForm(f => ({ ...f, content: e.target.value }))} required />
                    </div>
                    <div className="flex gap-3 pt-2">
                        <button type="button" onClick={onClose} className="btn-secondary flex-1">Cancel</button>
                        <button type="submit" className="btn-primary flex-1 flex items-center justify-center gap-2" disabled={loading}>
                            {loading && <Loader2 className="w-4 h-4 animate-spin" />}
                            Add Document
                        </button>
                    </div>
                </form>
            </div>
        </div>
    )
}

const TYPE_COLORS = { faq: 'bg-blue-500/15 text-blue-400', product: 'bg-purple-500/15 text-purple-400', policy: 'bg-orange-500/15 text-orange-400', script: 'bg-green-500/15 text-green-400' }

export default function KnowledgeBasePage() {
    const [docs, setDocs] = useState([])
    const [searchQuery, setSearchQuery] = useState('')
    const [searchResults, setSearchResults] = useState([])
    const [loading, setLoading] = useState(true)
    const [searching, setSearching] = useState(false)
    const [showCreate, setShowCreate] = useState(false)

    const fetchDocs = () => knowledgeApi.listDocs().then(r => { setDocs(r.data || []); setLoading(false) })
    useEffect(() => { fetchDocs() }, [])

    const handleSearch = async (e) => {
        e.preventDefault()
        if (!searchQuery.trim()) return
        setSearching(true)
        try {
            const res = await knowledgeApi.search({ query: searchQuery, top_k: 5 })
            setSearchResults(res.data.results || [])
        } catch { toast.error('Search failed') }
        finally { setSearching(false) }
    }

    const handleDelete = async (id) => {
        try { await knowledgeApi.deleteDoc(id); toast.success('Deleted'); fetchDocs() }
        catch { toast.error('Delete failed') }
    }

    const handlePdfUpload = async (e) => {
        const file = e.target.files[0]
        if (!file) return
        const formData = new FormData()
        formData.append('title', file.name.replace('.pdf', ''))
        formData.append('doc_type', 'product')
        formData.append('file', file)
        try {
            const res = await knowledgeApi.uploadPdf(formData)
            toast.success(`PDF indexed! ${res.data.chunks_indexed || 0} chunks created.`)
            fetchDocs()
        } catch { toast.error('PDF upload failed') }
        e.target.value = ''
    }

    return (
        <div className="space-y-5 animate-fade-in">
            <div className="flex items-center justify-between">
                <div><h2 className="text-white font-semibold text-lg">Knowledge Base</h2>
                    <p className="text-slate-500 text-sm">{docs.length} documents indexed for RAG</p></div>
                <div className="flex gap-3">
                    <label className="btn-secondary flex items-center gap-2 cursor-pointer">
                        <Upload className="w-4 h-4" /> Upload PDF
                        <input type="file" accept=".pdf" className="hidden" onChange={handlePdfUpload} />
                    </label>
                    <button onClick={() => setShowCreate(true)} className="btn-primary flex items-center gap-2">
                        <Plus className="w-4 h-4" /> Add FAQ
                    </button>
                </div>
            </div>

            {/* Semantic Search */}
            <div className="glass-card p-5">
                <h3 className="text-white font-semibold mb-3 flex items-center gap-2">
                    <Search className="w-4 h-4 text-brand-400" /> Semantic Search (RAG Test)
                </h3>
                <form onSubmit={handleSearch} className="flex gap-3 mb-4">
                    <input className="input-field flex-1" placeholder="What is the pricing?" value={searchQuery}
                        onChange={e => setSearchQuery(e.target.value)} />
                    <button type="submit" className="btn-primary flex items-center gap-2" disabled={searching}>
                        {searching ? <Loader2 className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />}
                        Search
                    </button>
                </form>
                {searchResults.length > 0 && (
                    <div className="space-y-2">
                        {searchResults.map((r, i) => (
                            <div key={i} className="bg-white/[0.04] border border-white/[0.06] rounded-xl p-3">
                                <div className="flex items-center justify-between mb-1">
                                    <span className="text-xs text-slate-500">Result #{i + 1}</span>
                                    <span className="text-xs text-brand-400 font-semibold">{(r.score * 100).toFixed(0)}% match</span>
                                </div>
                                <p className="text-slate-300 text-sm">{r.chunk_text}</p>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            {/* Documents List */}
            <div className="glass-card overflow-hidden">
                <div className="p-4 border-b border-white/[0.06]">
                    <h3 className="text-white font-semibold flex items-center gap-2">
                        <BookOpen className="w-4 h-4 text-brand-400" /> Documents
                    </h3>
                </div>
                {loading ? <div className="flex justify-center py-10"><Loader2 className="w-5 h-5 animate-spin text-brand-400" /></div>
                    : docs.length === 0 ? <p className="text-center py-10 text-slate-500 text-sm">No documents yet. Add FAQs or upload PDFs to power the AI chatbot.</p>
                        : (
                            <div className="divide-y divide-white/[0.04]">
                                {docs.map(doc => (
                                    <div key={doc.id} className="flex items-center gap-4 px-5 py-4 hover:bg-white/[0.02] transition-colors">
                                        <div className="flex-1 min-w-0">
                                            <div className="flex items-center gap-2 mb-0.5">
                                                <p className="text-white text-sm font-medium truncate">{doc.title}</p>
                                                <span className={`px-2 py-0.5 rounded-full text-xs font-semibold flex-shrink-0 ${TYPE_COLORS[doc.doc_type]}`}>{doc.doc_type}</span>
                                            </div>
                                            <p className="text-slate-500 text-xs truncate">{doc.content?.slice(0, 100)}...</p>
                                        </div>
                                        <button onClick={() => handleDelete(doc.id)} className="text-slate-500 hover:text-red-400 transition-colors flex-shrink-0">
                                            <Trash2 className="w-4 h-4" />
                                        </button>
                                    </div>
                                ))}
                            </div>
                        )}
            </div>

            {showCreate && <CreateDocModal onClose={() => setShowCreate(false)} onCreated={fetchDocs} />}
        </div>
    )
}
