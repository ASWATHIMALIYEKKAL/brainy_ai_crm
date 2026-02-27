import React from 'react'

export default function AppBackground() {
    return (
        <div className="fixed inset-0 -z-10 bg-[#0a0a0f] overflow-hidden">
            {/* Animated Mesh Gradients */}
            <div className="absolute top-[-20%] left-[-10%] w-[70vw] h-[70vw] bg-brand-600/10 rounded-full blur-[120px] animate-blob"></div>
            <div className="absolute bottom-[-20%] right-[-10%] w-[60vw] h-[60vw] bg-purple-600/10 rounded-full blur-[120px] animate-blob" style={{ animationDelay: '4s' }}></div>
            <div className="absolute top-[20%] right-[10%] w-[40vw] h-[40vw] bg-indigo-600/10 rounded-full blur-[120px] animate-blob" style={{ animationDelay: '2s' }}></div>

            {/* Fine texture/noise overlay */}
            <div className="absolute inset-0 opacity-[0.03] pointer-events-none bg-[url('https://grainy-gradients.vercel.app/noise.svg')]"></div>

            {/* Subtle Grid */}
            <div className="absolute inset-0 bg-[linear-gradient(to_right,#ffffff05_1px,transparent_1px),linear-gradient(to_bottom,#ffffff05_1px,transparent_1px)] bg-[size:40px_40px] [mask-image:radial-gradient(ellipse_60%_50%_at_50%_0%,#000_70%,transparent_100%)]"></div>
        </div>
    )
}
