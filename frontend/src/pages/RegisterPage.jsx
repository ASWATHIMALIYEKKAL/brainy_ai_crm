import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { Brain, Mail, Lock, User, Loader2 } from 'lucide-react'
import toast from 'react-hot-toast'

export default function RegisterPage() {
    const [form, setForm] = useState({ name: '', email: '', password: '' })
    const [loading, setLoading] = useState(false)
    const { register } = useAuth()
    const navigate = useNavigate()

    const handleSubmit = async (e) => {
        e.preventDefault()
        setLoading(true)
        try {
            await register({ ...form, role: 'owner' })
            toast.success('Account created! Welcome to BrainyWorks.')
            navigate('/')
        } catch (err) {
            toast.error(err.response?.data?.detail || 'Registration failed')
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="min-h-screen bg-dark-950 flex items-center justify-center p-4 relative overflow-hidden">
            <div className="orb w-96 h-96 bg-brand-600 -top-20 -right-20" />
            <div className="orb w-80 h-80 bg-purple-600 bottom-0 -left-20" />

            <div className="w-full max-w-md relative z-10 animate-fade-in">
                <div className="flex flex-col items-center mb-8">
                    <div className="w-16 h-16 bg-gradient-to-br from-brand-500 to-brand-700 rounded-2xl flex items-center justify-center shadow-2xl shadow-brand-500/40 mb-4">
                        <Brain className="w-9 h-9 text-white" />
                    </div>
                    <h1 className="text-3xl font-bold text-white">Get Started</h1>
                    <p className="text-slate-400 text-sm mt-1">Create your free BrainyWorks account</p>
                </div>

                <div className="glass-card p-8">
                    <h2 className="text-xl font-semibold text-white mb-1">Create account</h2>
                    <p className="text-slate-400 text-sm mb-6">14-day free trial · No credit card required</p>

                    <form onSubmit={handleSubmit} className="space-y-4">
                        {[
                            { label: 'Full Name', key: 'name', type: 'text', icon: User, placeholder: 'John Smith' },
                            { label: 'Email', key: 'email', type: 'email', icon: Mail, placeholder: 'you@company.com' },
                            { label: 'Password', key: 'password', type: 'password', icon: Lock, placeholder: '••••••••' },
                        ].map(({ label, key, type, icon: Icon, placeholder }) => (
                            <div key={key}>
                                <label className="block text-slate-300 text-sm font-medium mb-1.5">{label}</label>
                                <div className="relative">
                                    <Icon className="w-4 h-4 text-slate-500 absolute left-3.5 top-1/2 -translate-y-1/2" />
                                    <input
                                        type={type}
                                        value={form[key]}
                                        onChange={e => setForm(f => ({ ...f, [key]: e.target.value }))}
                                        className="input-field pl-10"
                                        placeholder={placeholder}
                                        required
                                    />
                                </div>
                            </div>
                        ))}
                        <button type="submit" className="btn-primary w-full flex items-center justify-center gap-2" disabled={loading}>
                            {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : null}
                            {loading ? 'Creating account...' : 'Create Account'}
                        </button>
                    </form>

                    <p className="text-center text-slate-400 text-sm mt-6">
                        Already have an account?{' '}
                        <Link to="/login" className="text-brand-400 hover:text-brand-300 font-medium transition-colors">Sign in</Link>
                    </p>
                </div>
            </div>
        </div>
    )
}
