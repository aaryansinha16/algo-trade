import { useState, useEffect } from 'react'
import { TrendingUp, Zap, Store, Crown, AlertCircle } from 'lucide-react'
import axios from 'axios'
import { useAuth } from '../contexts/AuthContext'

const API_BASE = 'http://localhost:8001'

export default function UsageDashboard() {
  const { user, getAuthHeader } = useAuth()
  const [usage, setUsage] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadUsage()
  }, [])

  const loadUsage = async () => {
    try {
      const response = await axios.get(`${API_BASE}/auth/usage`, {
        headers: getAuthHeader()
      })
      setUsage(response.data)
    } catch (err) {
      console.error('Failed to load usage:', err)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full animate-spin"></div>
      </div>
    )
  }

  if (!usage) return null

  const isPro = user.role === 'pro' || user.role === 'enterprise'

  const getPercentage = (used, limit) => {
    if (limit === 'unlimited') return 0
    return (used / limit) * 100
  }

  const getProgressColor = (percentage) => {
    if (percentage >= 90) return 'bg-red-600'
    if (percentage >= 70) return 'bg-yellow-600'
    return 'bg-green-600'
  }

  const UsageBar = ({ label, used, limit, icon: Icon }) => {
    const percentage = getPercentage(used, limit)
    const isUnlimited = limit === 'unlimited'
    
    return (
      <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-sm hover:shadow-md transition-shadow">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-blue-100 rounded-lg">
              <Icon className="w-5 h-5 text-blue-600" />
            </div>
            <div>
              <h3 className="font-semibold text-slate-900">{label}</h3>
              <p className="text-sm text-slate-600">
                {isUnlimited ? (
                  <span className="text-green-600 font-semibold">Unlimited</span>
                ) : (
                  <span>
                    <span className="font-semibold text-slate-900">{used}</span> / {limit} used
                  </span>
                )}
              </p>
            </div>
          </div>
          {!isUnlimited && percentage >= 80 && (
            <AlertCircle className="w-5 h-5 text-yellow-600" />
          )}
        </div>
        
        {!isUnlimited && (
          <div className="w-full bg-slate-200 rounded-full h-2">
            <div
              className={`h-2 rounded-full transition-all ${getProgressColor(percentage)}`}
              style={{ width: `${Math.min(percentage, 100)}%` }}
            ></div>
          </div>
        )}
        
        {!isUnlimited && percentage >= 100 && (
          <p className="text-xs text-red-600 mt-2 font-medium">Limit reached!</p>
        )}
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-indigo-600 rounded-2xl shadow-xl p-8 text-white">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-3xl font-bold mb-2">Usage Dashboard</h2>
            <p className="text-blue-100">
              Track your usage and manage your plan
            </p>
          </div>
          <div className="flex items-center space-x-2 bg-white/20 px-4 py-2 rounded-lg backdrop-blur-sm">
            <Crown className="w-5 h-5" />
            <span className="font-semibold capitalize">{user.role} Plan</span>
          </div>
        </div>
      </div>

      {/* Usage Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <UsageBar
          label="Strategy Backtests"
          used={usage.usage.strategies.used}
          limit={usage.usage.strategies.limit}
          icon={TrendingUp}
        />
        <UsageBar
          label="AI Generations"
          used={usage.usage.ai_generations.used}
          limit={usage.usage.ai_generations.limit}
          icon={Zap}
        />
        <UsageBar
          label="Marketplace Publishes"
          used={usage.usage.marketplace_publishes.used}
          limit={usage.usage.marketplace_publishes.limit}
          icon={Store}
        />
      </div>

      {/* Upgrade CTA (only for free users) */}
      {!isPro && (
        <div className="bg-gradient-to-r from-purple-600 to-pink-600 rounded-2xl shadow-xl p-8 text-white">
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <div className="flex items-center space-x-2 mb-3">
                <Crown className="w-6 h-6" />
                <h3 className="text-2xl font-bold">Upgrade to Pro</h3>
              </div>
              <p className="text-purple-100 mb-6">
                Unlock unlimited access to all features and take your trading to the next level
              </p>
              
              <div className="grid grid-cols-2 gap-4 mb-6">
                <div className="bg-white/10 rounded-lg p-4 backdrop-blur-sm">
                  <p className="text-sm text-purple-100 mb-1">Current Plan</p>
                  <p className="text-2xl font-bold">FREE</p>
                  <p className="text-sm text-purple-100 mt-2">Limited features</p>
                </div>
                <div className="bg-white/20 rounded-lg p-4 backdrop-blur-sm border-2 border-white/30">
                  <p className="text-sm text-purple-100 mb-1">Pro Plan</p>
                  <p className="text-2xl font-bold">₹2,999<span className="text-sm font-normal">/mo</span></p>
                  <p className="text-sm text-purple-100 mt-2">Unlimited everything</p>
                </div>
              </div>

              <div className="space-y-2 mb-6">
                <div className="flex items-center space-x-2">
                  <div className="w-5 h-5 bg-white/20 rounded-full flex items-center justify-center">
                    <span className="text-xs">✓</span>
                  </div>
                  <span>Unlimited strategy backtests</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-5 h-5 bg-white/20 rounded-full flex items-center justify-center">
                    <span className="text-xs">✓</span>
                  </div>
                  <span>Unlimited AI strategy generations</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-5 h-5 bg-white/20 rounded-full flex items-center justify-center">
                    <span className="text-xs">✓</span>
                  </div>
                  <span>Unlimited marketplace publishes</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-5 h-5 bg-white/20 rounded-full flex items-center justify-center">
                    <span className="text-xs">✓</span>
                  </div>
                  <span>Priority support</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-5 h-5 bg-white/20 rounded-full flex items-center justify-center">
                    <span className="text-xs">✓</span>
                  </div>
                  <span>Advanced analytics</span>
                </div>
              </div>

              <button className="px-8 py-3 bg-white text-purple-600 rounded-lg font-semibold hover:bg-purple-50 transition-colors shadow-lg">
                Upgrade Now →
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Pro Benefits (for pro users) */}
      {isPro && (
        <div className="bg-gradient-to-r from-green-600 to-emerald-600 rounded-2xl shadow-xl p-8 text-white">
          <div className="flex items-center space-x-3 mb-4">
            <Crown className="w-8 h-8" />
            <h3 className="text-2xl font-bold">You're on the Pro Plan!</h3>
          </div>
          <p className="text-green-100 mb-4">
            Enjoy unlimited access to all features. Thank you for being a valued member!
          </p>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-white/10 rounded-lg p-4 backdrop-blur-sm">
              <p className="text-3xl font-bold">∞</p>
              <p className="text-sm text-green-100 mt-1">Strategies</p>
            </div>
            <div className="bg-white/10 rounded-lg p-4 backdrop-blur-sm">
              <p className="text-3xl font-bold">∞</p>
              <p className="text-sm text-green-100 mt-1">AI Generations</p>
            </div>
            <div className="bg-white/10 rounded-lg p-4 backdrop-blur-sm">
              <p className="text-3xl font-bold">∞</p>
              <p className="text-sm text-green-100 mt-1">Publishes</p>
            </div>
            <div className="bg-white/10 rounded-lg p-4 backdrop-blur-sm">
              <p className="text-3xl font-bold">24/7</p>
              <p className="text-sm text-green-100 mt-1">Support</p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
