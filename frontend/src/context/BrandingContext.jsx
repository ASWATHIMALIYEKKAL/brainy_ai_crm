import { createContext, useContext, useState, useEffect } from 'react'
import { tenantsApi } from '../api/tenantsApi'
import { useAuth } from './AuthContext'

const BrandingContext = createContext(null)

export function BrandingProvider({ children }) {
    const { user } = useAuth()
    const [settings, setSettings] = useState(null)
    const [loading, setLoading] = useState(false)

    const fetchSettings = async () => {
        if (!user) return
        setLoading(true)
        try {
            const res = await tenantsApi.getSettings()
            setSettings(res.data)
            applyBranding(res.data)
        } catch (error) {
            console.error('Failed to fetch branding settings:', error)
        } finally {
            setLoading(false)
        }
    }

    const applyBranding = (data) => {
        if (!data) return
        const root = document.documentElement
        if (data.primary_color) {
            root.style.setProperty('--brand-500', data.primary_color)
            // Optionally generate shades if needed, but for now just primary
        }
    }

    useEffect(() => {
        fetchSettings()
    }, [user])

    return (
        <BrandingContext.Provider value={{ settings, loading, refreshBranding: fetchSettings }}>
            {children}
        </BrandingContext.Provider>
    )
}

export const useBranding = () => useContext(BrandingContext)
