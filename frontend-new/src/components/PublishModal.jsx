import { useState } from 'react'
import { X, Upload, AlertCircle, CheckCircle2, Loader2, Tag, DollarSign, TrendingUp } from 'lucide-react'
import axios from 'axios'
import { useAuth } from '../contexts/AuthContext'

const API_BASE = 'http://localhost:8001'

export default function PublishModal({ strategyCode, strategyName, backtestResults, onClose, onPublished }) {
  const { getAuthHeader } = useAuth()
  const [formData, setFormData] = useState({
    name: strategyName || '',
    description: '',
    tags: '',
    price: 0,
    strategy_type: 'momentum'
  })
  const [publishing, setPublishing] = useState(false)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (!formData.name || !formData.description) {
      setError('Please fill in all required fields')
      return
    }

    setPublishing(true)
    setError(null)

    try {
      // Parse tags
      const tagsArray = formData.tags
        .split(',')
        .map(tag => tag.trim())
        .filter(tag => tag.length > 0)

      // Extract metrics from backtest results
      const metrics = backtestResults || {}
      
      const publishData = {
        name: formData.name,
        description: formData.description,
        code: strategyCode,
        author: 'Current User', // Will be set by backend
        strategy_type: formData.strategy_type,
        tags: tagsArray,
        price: parseFloat(formData.price) || 0,
        // Performance metrics from backtest
        total_return: metrics.total_return || 0,
        sharpe_ratio: metrics.sharpe_ratio || 0,
        max_drawdown: metrics.max_drawdown || 0,
        win_rate: metrics.win_rate || 0,
        total_trades: metrics.total_trades || 0
      }

      const response = await axios.post(
        `${API_BASE}/marketplace/strategies/publish`,
        publishData,
        { headers: getAuthHeader() }
      )

      setSuccess(true)
      setTimeout(() => {
        onPublished && onPublished(response.data)
        onClose()
      }, 1500)
    } catch (err) {
      const errorDetail = err.response?.data?.detail
      if (typeof errorDetail === 'object' && errorDetail.upgrade_required) {
        setError(`${errorDetail.message} Upgrade to PRO for unlimited publishes!`)
      } else {
        setError(errorDetail || 'Failed to publish strategy')
      }
    } finally {
      setPublishing(false)
    }
  }

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-2xl shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="bg-gradient-to-r from-emerald-600 to-teal-600 px-6 py-4 flex items-center justify-between rounded-t-2xl">
          <div className="flex items-center space-x-3">
            <Upload className="w-6 h-6 text-white" />
            <h2 className="text-xl font-bold text-white">Publish to Marketplace</h2>
          </div>
          <button
            onClick={onClose}
            className="p-2 hover:bg-white/20 rounded-lg transition-colors"
          >
            <X className="w-5 h-5 text-white" />
          </button>
        </div>

        {/* Content */}
        <form onSubmit={handleSubmit} className="p-6 space-y-6">
          {/* Success Message */}
          {success && (
            <div className="flex items-center space-x-3 p-4 bg-green-50 border border-green-200 rounded-lg">
              <CheckCircle2 className="w-6 h-6 text-green-600 flex-shrink-0" />
              <div>
                <p className="font-semibold text-green-900">Published Successfully!</p>
                <p className="text-sm text-green-700">Your strategy is now live in the marketplace.</p>
              </div>
            </div>
          )}

          {/* Error Message */}
          {error && (
            <div className="flex items-center space-x-3 p-4 bg-red-50 border border-red-200 rounded-lg">
              <AlertCircle className="w-6 h-6 text-red-600 flex-shrink-0" />
              <p className="text-sm text-red-800">{error}</p>
            </div>
          )}

          {/* Strategy Name */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">
              Strategy Name *
            </label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-transparent outline-none"
              placeholder="e.g., Moving Average Crossover"
              required
            />
          </div>

          {/* Description */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">
              Description *
            </label>
            <textarea
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              rows={4}
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-transparent outline-none resize-none"
              placeholder="Describe your strategy, how it works, and what makes it unique..."
              required
            />
          </div>

          {/* Strategy Type */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">
              Strategy Type
            </label>
            <select
              value={formData.strategy_type}
              onChange={(e) => setFormData({ ...formData, strategy_type: e.target.value })}
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-transparent outline-none"
            >
              <option value="momentum">Momentum</option>
              <option value="mean_reversion">Mean Reversion</option>
              <option value="breakout">Breakout</option>
              <option value="trend_following">Trend Following</option>
              <option value="arbitrage">Arbitrage</option>
              <option value="other">Other</option>
            </select>
          </div>

          {/* Tags */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">
              Tags (comma-separated)
            </label>
            <div className="relative">
              <Tag className="absolute left-3 top-3.5 w-5 h-5 text-slate-400" />
              <input
                type="text"
                value={formData.tags}
                onChange={(e) => setFormData({ ...formData, tags: e.target.value })}
                className="w-full pl-10 pr-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-transparent outline-none"
                placeholder="e.g., moving average, technical, intraday"
              />
            </div>
            <p className="text-xs text-slate-500 mt-1">Separate tags with commas</p>
          </div>

          {/* Price */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">
              Price (₹)
            </label>
            <div className="relative">
              <DollarSign className="absolute left-3 top-3.5 w-5 h-5 text-slate-400" />
              <input
                type="number"
                value={formData.price}
                onChange={(e) => setFormData({ ...formData, price: e.target.value })}
                min="0"
                step="0.01"
                className="w-full pl-10 pr-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-transparent outline-none"
                placeholder="0.00"
              />
            </div>
            <p className="text-xs text-slate-500 mt-1">Set to 0 for free strategy</p>
          </div>

          {/* Performance Preview */}
          {backtestResults && (
            <div className="bg-gradient-to-r from-emerald-50 to-teal-50 rounded-lg p-4 border border-emerald-200">
              <div className="flex items-center space-x-2 mb-3">
                <TrendingUp className="w-5 h-5 text-emerald-600" />
                <h3 className="font-semibold text-slate-900">Performance Metrics</h3>
              </div>
              <div className="grid grid-cols-2 gap-3 text-sm">
                <div>
                  <p className="text-slate-600">Total Return</p>
                  <p className="font-semibold text-emerald-600">
                    {typeof backtestResults.total_return === 'number' 
                      ? backtestResults.total_return.toFixed(2) 
                      : parseFloat(backtestResults.total_return || 0).toFixed(2)}%
                  </p>
                </div>
                <div>
                  <p className="text-slate-600">Sharpe Ratio</p>
                  <p className="font-semibold text-slate-900">
                    {typeof backtestResults.sharpe_ratio === 'number' 
                      ? backtestResults.sharpe_ratio.toFixed(2) 
                      : parseFloat(backtestResults.sharpe_ratio || 0).toFixed(2)}
                  </p>
                </div>
                <div>
                  <p className="text-slate-600">Max Drawdown</p>
                  <p className="font-semibold text-red-600">
                    {typeof backtestResults.max_drawdown === 'number' 
                      ? backtestResults.max_drawdown.toFixed(2) 
                      : parseFloat(backtestResults.max_drawdown || 0).toFixed(2)}%
                  </p>
                </div>
                <div>
                  <p className="text-slate-600">Win Rate</p>
                  <p className="font-semibold text-slate-900">
                    {typeof backtestResults.win_rate === 'number' 
                      ? backtestResults.win_rate.toFixed(2) 
                      : parseFloat(backtestResults.win_rate || 0).toFixed(2)}%
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* Actions */}
          <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-200">
            <button
              type="button"
              onClick={onClose}
              className="px-6 py-2.5 text-slate-600 hover:bg-slate-100 rounded-lg font-medium transition-colors"
              disabled={publishing}
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={publishing || success}
              className="px-6 py-2.5 bg-gradient-to-r from-emerald-600 to-teal-600 text-white rounded-lg font-semibold hover:from-emerald-700 hover:to-teal-700 transition-all shadow-lg disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2"
            >
              {publishing ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  <span>Publishing...</span>
                </>
              ) : success ? (
                <>
                  <CheckCircle2 className="w-5 h-5" />
                  <span>Published!</span>
                </>
              ) : (
                <>
                  <Upload className="w-5 h-5" />
                  <span>Publish Strategy</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
