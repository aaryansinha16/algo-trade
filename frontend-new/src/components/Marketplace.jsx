import { useState, useEffect } from 'react'
import { Store, TrendingUp, Heart, Download, Copy, Search, Filter, Star, Award } from 'lucide-react'
import axios from 'axios'

const API_BASE = 'http://localhost:8001'

export default function Marketplace({ onStrategySelected }) {
  const [strategies, setStrategies] = useState([])
  const [loading, setLoading] = useState(true)
  const [searchQuery, setSearchQuery] = useState('')
  const [sortBy, setSortBy] = useState('likes')
  const [filterType, setFilterType] = useState('all')
  const [selectedStrategy, setSelectedStrategy] = useState(null)
  const [stats, setStats] = useState(null)

  useEffect(() => {
    loadStrategies()
    loadStats()
  }, [sortBy, filterType, searchQuery])

  const loadStrategies = async () => {
    setLoading(true)
    try {
      const params = {
        sort_by: sortBy,
        limit: 20
      }
      
      if (filterType !== 'all') {
        params.strategy_type = filterType
      }
      
      if (searchQuery) {
        params.search = searchQuery
      }

      const response = await axios.get(`${API_BASE}/marketplace/strategies`, { params })
      setStrategies(response.data)
    } catch (err) {
      console.error('Error loading strategies:', err)
    } finally {
      setLoading(false)
    }
  }

  const loadStats = async () => {
    try {
      const response = await axios.get(`${API_BASE}/marketplace/stats`)
      setStats(response.data)
    } catch (err) {
      console.error('Error loading stats:', err)
    }
  }

  const handleLike = async (strategyId) => {
    try {
      await axios.post(`${API_BASE}/marketplace/strategies/${strategyId}/like`)
      loadStrategies() // Reload to update counts
    } catch (err) {
      console.error('Error liking strategy:', err)
    }
  }

  const handleClone = async (strategy) => {
    try {
      const response = await axios.post(`${API_BASE}/marketplace/strategies/${strategy.id}/clone`)
      
      // Create a file from the cloned code
      const blob = new Blob([response.data.code], { type: 'text/plain' })
      const file = new File([blob], `${response.data.name}.py`, { type: 'text/plain' })
      
      if (onStrategySelected) {
        onStrategySelected(file)
      }
    } catch (err) {
      console.error('Error cloning strategy:', err)
    }
  }

  const handleDownload = async (strategy) => {
    try {
      const response = await axios.post(`${API_BASE}/marketplace/strategies/${strategy.id}/download`)
      
      const blob = new Blob([response.data.code], { type: 'text/plain' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `${strategy.name.toLowerCase().replace(/\s+/g, '_')}.py`
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } catch (err) {
      console.error('Error downloading strategy:', err)
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-green-600 to-emerald-600 rounded-2xl shadow-xl p-8 text-white">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <Store className="w-10 h-10" />
            <div>
              <h2 className="text-3xl font-bold">Strategy Marketplace</h2>
              <p className="text-green-100">Browse, clone, and share trading strategies</p>
            </div>
          </div>
          {stats && (
            <div className="grid grid-cols-3 gap-6 text-center">
              <div>
                <p className="text-3xl font-bold">{stats.total_strategies}</p>
                <p className="text-sm text-green-100">Strategies</p>
              </div>
              <div>
                <p className="text-3xl font-bold">{stats.total_downloads}</p>
                <p className="text-sm text-green-100">Downloads</p>
              </div>
              <div>
                <p className="text-3xl font-bold">{stats.total_likes}</p>
                <p className="text-sm text-green-100">Likes</p>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {/* Search */}
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-slate-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search strategies..."
              className="w-full pl-10 pr-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-green-500 outline-none"
            />
          </div>

          {/* Filter by Type */}
          <select
            value={filterType}
            onChange={(e) => setFilterType(e.target.value)}
            className="px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-green-500 outline-none"
          >
            <option value="all">All Types</option>
            <option value="momentum">Momentum</option>
            <option value="mean-reversion">Mean Reversion</option>
            <option value="breakout">Breakout</option>
            <option value="trend-following">Trend Following</option>
          </select>

          {/* Sort */}
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            className="px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-green-500 outline-none"
          >
            <option value="likes">Most Liked</option>
            <option value="downloads">Most Downloaded</option>
            <option value="return">Best Return</option>
            <option value="sharpe">Best Sharpe</option>
            <option value="recent">Most Recent</option>
          </select>
        </div>
      </div>

      {/* Strategy Grid */}
      {loading ? (
        <div className="text-center py-12">
          <p className="text-slate-600">Loading strategies...</p>
        </div>
      ) : strategies.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-xl shadow-md">
          <Store className="w-16 h-16 text-slate-300 mx-auto mb-4" />
          <p className="text-slate-600">No strategies found</p>
          <p className="text-sm text-slate-500 mt-2">Try adjusting your filters</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {strategies.map((strategy) => (
            <div
              key={strategy.id}
              className="bg-white rounded-xl shadow-md border border-slate-200 hover:shadow-lg transition-shadow overflow-hidden"
            >
              {/* Header */}
              <div className="p-6">
                <div className="flex items-start justify-between mb-3">
                  <div className="flex-1">
                    <h3 className="font-bold text-lg text-slate-900 mb-1">{strategy.name}</h3>
                    <p className="text-sm text-slate-600">{strategy.author}</p>
                  </div>
                  {strategy.total_return > 0 && (
                    <div className="bg-green-100 text-green-800 px-2 py-1 rounded-lg text-sm font-semibold">
                      +{strategy.total_return.toFixed(1)}%
                    </div>
                  )}
                </div>

                <p className="text-sm text-slate-700 mb-4 line-clamp-2">{strategy.description}</p>

                {/* Metrics */}
                <div className="grid grid-cols-2 gap-2 mb-4 text-sm">
                  <div className="bg-slate-50 p-2 rounded">
                    <p className="text-slate-600 text-xs">Sharpe Ratio</p>
                    <p className="font-semibold text-slate-900">{strategy.sharpe_ratio.toFixed(2)}</p>
                  </div>
                  <div className="bg-slate-50 p-2 rounded">
                    <p className="text-slate-600 text-xs">Win Rate</p>
                    <p className="font-semibold text-slate-900">{strategy.win_rate.toFixed(0)}%</p>
                  </div>
                </div>

                {/* Tags */}
                <div className="flex flex-wrap gap-2 mb-4">
                  <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
                    {strategy.strategy_type}
                  </span>
                  <span className="px-2 py-1 bg-purple-100 text-purple-800 text-xs rounded-full">
                    {strategy.timeframe}
                  </span>
                </div>

                {/* Stats */}
                <div className="flex items-center justify-between text-sm text-slate-600 mb-4">
                  <div className="flex items-center space-x-1">
                    <Heart className="w-4 h-4" />
                    <span>{strategy.likes}</span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <Download className="w-4 h-4" />
                    <span>{strategy.downloads}</span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <Copy className="w-4 h-4" />
                    <span>{strategy.clones}</span>
                  </div>
                </div>

                {/* Actions */}
                <div className="grid grid-cols-3 gap-2">
                  <button
                    onClick={() => handleLike(strategy.id)}
                    className="px-3 py-2 bg-slate-100 hover:bg-red-50 text-slate-700 hover:text-red-600 rounded-lg text-sm font-medium transition-colors flex items-center justify-center space-x-1"
                  >
                    <Heart className="w-4 h-4" />
                    <span>Like</span>
                  </button>
                  
                  <button
                    onClick={() => handleDownload(strategy)}
                    className="px-3 py-2 bg-slate-100 hover:bg-blue-50 text-slate-700 hover:text-blue-600 rounded-lg text-sm font-medium transition-colors flex items-center justify-center space-x-1"
                  >
                    <Download className="w-4 h-4" />
                  </button>
                  
                  <button
                    onClick={() => handleClone(strategy)}
                    className="px-3 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg text-sm font-medium transition-colors flex items-center justify-center space-x-1"
                  >
                    <Copy className="w-4 h-4" />
                    <span>Clone</span>
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
