import Sidebar from './Sidebar'
import Navbar from './Navbar'

export default function Layout({ children }) {
    return (
        <div className="flex min-h-screen bg-[#0a0a0f] relative overflow-hidden">
            {/* Premium Background Elements */}
            <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-brand-600 rounded-full blur-[120px] opacity-[0.07] animate-pulse"></div>
            <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-purple-600 rounded-full blur-[120px] opacity-[0.07] animate-pulse" style={{ animationDelay: '2s' }}></div>

            <Sidebar />
            <div className="flex-1 ml-64 flex flex-col min-h-screen relative z-10">
                <Navbar />
                <main className="flex-1 p-6 overflow-y-auto">
                    {children}
                </main>
            </div>
        </div>
    )
}
