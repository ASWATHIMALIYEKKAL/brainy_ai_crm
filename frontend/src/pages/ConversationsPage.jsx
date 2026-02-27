import { useEffect, useState, useRef } from 'react'
import { conversationsApi } from '../api/conversationsApi'
import { Send, MessageSquare, Loader2, Bot, User, Phone, Video, MoreVertical, Search, Check, CheckCheck } from 'lucide-react'
import toast from 'react-hot-toast'

function MessageBubble({ msg, isLast }) {
    const isAI = msg.sender === 'ai'
    const isLead = msg.sender === 'lead'
    const isAgent = msg.sender === 'agent'

    return (
        <div className={`flex flex-col ${isLead ? 'items-start' : 'items-end'} mb-2`}>
            <div className={`max-w-[75%] px-4 py-2 rounded-lg text-sm shadow-sm relative
                ${isLead ? 'bg-slate-800 text-slate-100 rounded-tl-none border border-white/5'
                    : isAgent ? 'bg-brand-600 text-white rounded-tr-none'
                        : 'bg-indigo-600 text-white rounded-tr-none'}`}>

                <p className="leading-relaxed whitespace-pre-wrap">{msg.content}</p>

                <div className={`flex items-center justify-end gap-1 mt-1 opacity-70 text-[10px]`}>
                    <span>{msg.created_at ? new Date(msg.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : ''}</span>
                    {!isLead && (
                        <CheckCheck className="w-3 h-3" />
                    )}
                </div>
            </div>
            {isAI && <div className="text-[10px] text-brand-400 mt-1 flex items-center gap-1"><Bot className="w-3 h-3" /> AI Assistant</div>}
        </div>
    )
}

export default function ConversationsPage() {
    const [conversations, setConversations] = useState([])
    const [selected, setSelected] = useState(null)
    const [messages, setMessages] = useState([])
    const [input, setInput] = useState('')
    const [sending, setSending] = useState(false)
    const [loading, setLoading] = useState(true)
    const [searchQuery, setSearchQuery] = useState('')
    const messagesEndRef = useRef(null)

    useEffect(() => {
        loadConversations()
    }, [])

    const loadConversations = async () => {
        try {
            const r = await conversationsApi.list()
            setConversations(r.data || [])
        } catch (err) {
            toast.error('Failed to load conversations')
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        if (!selected) return
        const fetchMessages = async () => {
            try {
                const r = await conversationsApi.getMessages(selected.id)
                setMessages(r.data || [])
            } catch (err) {
                console.error('Error fetching messages:', err)
            }
        }
        fetchMessages()
        const interval = setInterval(fetchMessages, 3000)
        return () => clearInterval(interval)
    }, [selected])

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }, [messages])

    const handleSend = async (e) => {
        e.preventDefault()
        if (!input.trim()) return
        const content = input
        setInput('')
        setSending(true)

        try {
            const res = await conversationsApi.sendMessage(selected.id, {
                content: content,
                sender: 'agent',
                message_type: 'text'
            })

            // Optimistic update handled by the polling, but let's refresh manually for snappiness
            const r = await conversationsApi.getMessages(selected.id)
            setMessages(r.data || [])
        } catch {
            toast.error('Failed to send message')
            setInput(content)
        } finally {
            setSending(false)
        }
    }

    const filteredConversations = conversations.filter(c =>
        c.lead_name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
        c.channel?.toLowerCase().includes(searchQuery.toLowerCase())
    )

    return (
        <div className="flex glass-card h-[calc(100vh-8rem)] overflow-hidden rounded-xl border border-white/10">
            {/* Sidebar */}
            <div className="w-80 flex-shrink-0 flex flex-col border-r border-white/10 bg-slate-900/50">
                <div className="p-4 bg-slate-800/50 border-b border-white/10">
                    <div className="flex items-center justify-between mb-4">
                        <div className="w-10 h-10 rounded-full bg-brand-500/20 border border-brand-500/30 flex items-center justify-center">
                            <User className="w-6 h-6 text-brand-400" />
                        </div>
                        <div className="flex gap-4 text-slate-400">
                            <MessageSquare className="w-5 h-5 cursor-pointer hover:text-white" />
                            <MoreVertical className="w-5 h-5 cursor-pointer hover:text-white" />
                        </div>
                    </div>
                    <div className="relative">
                        <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
                        <input
                            type="text"
                            placeholder="Search chats..."
                            className="w-full bg-slate-950/50 border border-white/5 rounded-lg py-2 pl-10 pr-4 text-sm focus:outline-none focus:border-brand-500/50 transition-colors"
                            value={searchQuery}
                            onChange={(e) => setSearchQuery(e.target.value)}
                        />
                    </div>
                </div>

                <div className="flex-1 overflow-y-auto">
                    {loading ? (
                        <div className="flex justify-center py-12"><Loader2 className="w-6 h-6 animate-spin text-brand-500" /></div>
                    ) : filteredConversations.length === 0 ? (
                        <div className="text-center py-12 px-6">
                            <p className="text-slate-500 text-sm">No conversations found</p>
                        </div>
                    ) : (
                        filteredConversations.map(conv => (
                            <div
                                key={conv.id}
                                onClick={() => setSelected(conv)}
                                className={`flex items-center gap-3 p-4 border-b border-white/5 cursor-pointer transition-colors
                                    ${selected?.id === conv.id ? 'bg-brand-600/10 border-l-4 border-l-brand-500' : 'hover:bg-white/5'}`}
                            >
                                <div className="w-12 h-12 rounded-full bg-gradient-to-br from-slate-700 to-slate-800 border border-white/10 flex items-center justify-center text-white font-semibold shadow-inner">
                                    {conv.lead_name?.[0]?.toUpperCase() || '?'}
                                </div>
                                <div className="flex-1 min-w-0">
                                    <div className="flex justify-between items-baseline mb-0.5">
                                        <h4 className="text-slate-100 text-sm font-medium truncate">{conv.lead_name || 'Unknown'}</h4>
                                        <span className="text-slate-500 text-[10px]">
                                            {conv.updated_at ? new Date(conv.updated_at).toLocaleDateString() : ''}
                                        </span>
                                    </div>
                                    <p className="text-slate-400 text-xs truncate flex items-center gap-1">
                                        {conv.ai_handled && <Bot className="w-3 h-3 text-brand-400" />}
                                        <span className="capitalize">{conv.channel?.replace('_', ' ')}</span> • {conv.status}
                                    </p>
                                </div>
                            </div>
                        ))
                    )}
                </div>
            </div>

            {/* Chat Area */}
            <div className="flex-1 flex flex-col bg-[#0b141a]/95 relative">
                {!selected ? (
                    <div className="flex-1 flex flex-col items-center justify-center text-slate-500 p-8 text-center">
                        <div className="w-20 h-20 bg-slate-800/50 rounded-full flex items-center justify-center mb-6">
                            <MessageSquare className="w-10 h-10 opacity-20" />
                        </div>
                        <h2 className="text-xl font-light text-slate-300 mb-2">BrainyWorks Web</h2>
                        <p className="max-w-xs text-sm opacity-60">Send and receive messages in real-time. Lead responses are automatically handled by the AI Orchestrator.</p>
                        <div className="absolute bottom-10 flex items-center gap-2 opacity-30 text-xs">
                            <Bot className="w-4 h-4" /> End-to-end AI optimized
                        </div>
                    </div>
                ) : (
                    <>
                        {/* Header */}
                        <div className="p-3 bg-slate-800/80 backdrop-blur-md border-b border-white/5 flex items-center justify-between z-10">
                            <div className="flex items-center gap-3">
                                <div className="w-10 h-10 rounded-full bg-slate-700 flex items-center justify-center text-white font-medium border border-white/10 shadow-sm">
                                    {selected.lead_name?.[0]?.toUpperCase() || '?'}
                                </div>
                                <div>
                                    <h3 className="text-slate-100 text-sm font-semibold">{selected.lead_name}</h3>
                                    <div className="flex items-center gap-1.5">
                                        <span className="w-1.5 h-1.5 rounded-full bg-green-500"></span>
                                        <span className="text-slate-400 text-[10px] capitalize">{selected.channel?.replace('_', ' ')} · {selected.status}</span>
                                    </div>
                                </div>
                            </div>
                            <div className="flex gap-5 text-slate-400">
                                <button
                                    onClick={async () => {
                                        try {
                                            toast.loading('Triggering AI reply...', { id: 'ai-reply' })
                                            await conversationsApi.triggerAI(selected.id)
                                            toast.success('AI reply generated', { id: 'ai-reply' })
                                            const r = await conversationsApi.getMessages(selected.id)
                                            setMessages(r.data || [])
                                        } catch (err) {
                                            toast.error('AI reply failed', { id: 'ai-reply' })
                                        }
                                    }}
                                    className="flex items-center gap-1 hover:text-brand-400 text-xs font-medium transition-colors"
                                    title="Force AI to generate a reply"
                                >
                                    <Bot className="w-4 h-4" />
                                    <span>Test AI</span>
                                </button>
                                <Search className="w-5 h-5 cursor-pointer hover:text-white" />
                                <Phone className="w-5 h-5 cursor-pointer hover:text-brand-400" />
                                <Video className="w-5 h-5 cursor-pointer hover:text-brand-400" />
                                <MoreVertical className="w-5 h-5 cursor-pointer hover:text-white" />
                            </div>
                        </div>

                        {/* Messages Board */}
                        <div className="flex-1 overflow-y-auto p-4 md:p-6 space-y-1 relative" style={{ backgroundImage: 'url("https://w0.peakpx.com/wallpaper/508/606/HD-wallpaper-whatsapp-dark-background-whatsapp-dark-mode.jpg")', backgroundSize: 'cover', backgroundBlendMode: 'overlay' }}>
                            <div className="flex justify-center mb-6">
                                <span className="bg-slate-800/80 text-slate-400 text-[10px] px-3 py-1 rounded-full border border-white/5 tracking-wider uppercase backdrop-blur-sm">
                                    {new Date(selected.created_at).toLocaleDateString(undefined, { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
                                </span>
                            </div>

                            {messages.length === 0 ? (
                                <div className="flex justify-center py-20">
                                    <p className="bg-slate-900/60 backdrop-blur-sm text-slate-500 text-xs px-4 py-2 rounded-lg border border-white/5 italic">No messages in this conversation yet</p>
                                </div>
                            ) : (
                                messages.map((msg, idx) => (
                                    <MessageBubble key={msg.id} msg={msg} isLast={idx === messages.length - 1} />
                                ))
                            )}
                            <div ref={messagesEndRef} />
                        </div>

                        {/* Input Area */}
                        <div className="px-4 py-3 bg-slate-800/80 backdrop-blur-md border-t border-white/5">
                            <form onSubmit={handleSend} className="flex items-center gap-3">
                                <div className="flex-1 relative">
                                    <textarea
                                        rows="1"
                                        value={input}
                                        onChange={e => setInput(e.target.value)}
                                        onKeyDown={(e) => {
                                            if (e.key === 'Enter' && !e.shiftKey) {
                                                e.preventDefault();
                                                handleSend(e);
                                            }
                                        }}
                                        className="w-full bg-slate-950 border border-white/5 rounded-xl py-3 px-4 text-sm text-slate-200 placeholder:text-slate-600 focus:outline-none focus:border-brand-500/30 transition-all resize-none max-h-32"
                                        placeholder="Type a message (Enter to send)"
                                    />
                                </div>
                                <button
                                    type="submit"
                                    className="w-12 h-12 flex-shrink-0 bg-brand-600 hover:bg-brand-500 rounded-full flex items-center justify-center transition-all shadow-lg active:scale-95 disabled:bg-slate-700 disabled:shadow-none"
                                    disabled={sending || !input.trim()}
                                >
                                    {sending ? <Loader2 className="w-5 h-5 animate-spin text-white" /> : <Send className="w-5 h-5 text-white ml-0.5" />}
                                </button>
                            </form>
                        </div>
                    </>
                )}
            </div>
        </div>
    )
}
