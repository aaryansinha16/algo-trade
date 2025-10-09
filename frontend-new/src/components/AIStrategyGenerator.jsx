import { useState } from 'react'
import { Sparkles, Loader2, Download, Play, AlertCircle, CheckCircle2, Code } from 'lucide-react'
import axios from 'axios'
import { useAuth } from '../contexts/AuthContext'

const API_BASE = 'http://localhost:8001'

export default function AIStrategyGenerator({ onStrategyGenerated }) {
  const { getAuthHeader } = useAuth()
  const [description, setDescription] = useState('')
  const [instrument, setInstrument] = useState('NIFTY50')
  const [timeframe, setTimeframe] = useState('daily')
  const [riskLevel, setRiskLevel] = useState('medium')
  const [generating, setGenerating] = useState(false)
  const [generatedStrategy, setGeneratedStrategy] = useState(null)
  const [error, setError] = useState(null)
  const [showCode, setShowCode] = useState(false)

  const examples = [
    "Create a mean reversion strategy using Bollinger Bands with 20-period window",
    "Build a momentum strategy with RSI indicator, buy when RSI crosses above 30",
    "Make a breakout strategy that buys when price breaks above 20-day high",
    "Design a moving average crossover strategy with 5 and 20 period MAs"
  ]

  const handleGenerate = async () => {
    if (!description.trim()) {
      setError('Please describe your strategy')
      return
    }

    setGenerating(true)
    setError(null)
    setGeneratedStrategy(null)

    try {
      const response = await axios.post(`${API_BASE}/ai/generate`, {
        description,
        instrument,
        timeframe,
        risk_level: riskLevel
      }, {
        headers: getAuthHeader()
      })

      setGeneratedStrategy(response.data)
    } catch (err) {
      const errorDetail = err.response?.data?.detail
      if (typeof errorDetail === 'object' && errorDetail.upgrade_required) {
        setError(`${errorDetail.message} Upgrade to PRO for unlimited access!`)
      } else {
        setError(errorDetail || 'Failed to generate strategy')
      }
    } finally {
      setGenerating(false)
    }
  }

  const handleDownload = () => {
    if (!generatedStrategy) return

    const blob = new Blob([generatedStrategy.code], { type: 'text/plain' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${generatedStrategy.strategy_name.toLowerCase().replace(/\s+/g, '_')}.py`
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  }

  const handleUseStrategy = () => {
    if (!generatedStrategy) return
    
    // Create a file from the generated code
    const blob = new Blob([generatedStrategy.code], { type: 'text/plain' })
    const file = new File([blob], `${generatedStrategy.strategy_name}.py`, { type: 'text/plain' })
    
    // Pass to parent component
    if (onStrategyGenerated) {
      onStrategyGenerated(file)
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-purple-600 to-indigo-600 rounded-2xl shadow-xl p-8 text-white">
        <div className="flex items-center space-x-3 mb-4">
          <Sparkles className="w-10 h-10" />
          <div>
            <h2 className="text-3xl font-bold">AI Strategy Generator</h2>
            <p className="text-purple-100">Describe your strategy in plain English, get working Python code</p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Input Section */}
        <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
          <h3 className="text-xl font-bold text-slate-900 mb-4">Describe Your Strategy</h3>
          
          {/* Strategy Description */}
          <div className="mb-4">
            <label className="block text-sm font-semibold text-slate-700 mb-2">
              Strategy Description *
            </label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none transition-all resize-none"
              rows="4"
              placeholder="e.g., Create a mean reversion strategy using Bollinger Bands..."
            />
          </div>

          {/* Examples */}
          <div className="mb-4">
            <p className="text-sm font-semibold text-slate-700 mb-2">Examples:</p>
            <div className="space-y-2">
              {examples.map((example, idx) => (
                <button
                  key={idx}
                  onClick={() => setDescription(example)}
                  className="w-full text-left px-3 py-2 text-sm bg-slate-50 hover:bg-purple-50 border border-slate-200 rounded-lg transition-colors"
                >
                  {example}
                </button>
              ))}
            </div>
          </div>

          {/* Parameters */}
          <div className="grid grid-cols-3 gap-4 mb-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-2">Instrument</label>
              <select
                value={instrument}
                onChange={(e) => setInstrument(e.target.value)}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-purple-500 outline-none"
              >
                <option value="NIFTY50">NIFTY 50</option>
                <option value="BANKNIFTY">BANK NIFTY</option>
                <option value="RELIANCE">Reliance</option>
                <option value="TCS">TCS</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-2">Timeframe</label>
              <select
                value={timeframe}
                onChange={(e) => setTimeframe(e.target.value)}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-purple-500 outline-none"
              >
                <option value="daily">Daily</option>
                <option value="1hour">1 Hour</option>
                <option value="15min">15 Min</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-2">Risk Level</label>
              <select
                value={riskLevel}
                onChange={(e) => setRiskLevel(e.target.value)}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-purple-500 outline-none"
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
              </select>
            </div>
          </div>

          {/* Generate Button */}
          <button
            onClick={handleGenerate}
            disabled={generating || !description.trim()}
            className={`w-full py-4 rounded-lg font-semibold text-white transition-all shadow-lg flex items-center justify-center space-x-2 ${
              generating || !description.trim()
                ? 'bg-slate-400 cursor-not-allowed'
                : 'bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 hover:shadow-xl transform hover:-translate-y-0.5'
            }`}
          >
            {generating ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                <span>Generating Strategy...</span>
              </>
            ) : (
              <>
                <Sparkles className="w-5 h-5" />
                <span>Generate Strategy with AI</span>
              </>
            )}
          </button>

          {/* Error */}
          {error && (
            <div className="mt-4 flex items-center space-x-2 p-4 bg-red-50 border border-red-200 rounded-lg">
              <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0" />
              <p className="text-sm text-red-800">{error}</p>
            </div>
          )}
        </div>

        {/* Output Section */}
        <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
          {!generatedStrategy && !generating && (
            <div className="h-full flex items-center justify-center text-center">
              <div>
                <Sparkles className="w-16 h-16 text-slate-300 mx-auto mb-4" />
                <p className="text-slate-600">Your generated strategy will appear here</p>
              </div>
            </div>
          )}

          {generating && (
            <div className="h-full flex items-center justify-center">
              <div className="text-center">
                <Loader2 className="w-16 h-16 text-purple-600 animate-spin mx-auto mb-4" />
                <p className="text-slate-700 font-medium">AI is crafting your strategy...</p>
                <p className="text-sm text-slate-500 mt-2">This may take 10-20 seconds</p>
              </div>
            </div>
          )}

          {generatedStrategy && (
            <div className="space-y-4">
              {/* Success Header */}
              <div className="flex items-center space-x-2 p-4 bg-green-50 border border-green-200 rounded-lg">
                <CheckCircle2 className="w-6 h-6 text-green-600" />
                <div>
                  <p className="font-semibold text-green-900">{generatedStrategy.strategy_name}</p>
                  <p className="text-sm text-green-700">Complexity: {generatedStrategy.estimated_complexity}</p>
                </div>
              </div>

              {/* Explanation */}
              <div>
                <h4 className="font-semibold text-slate-900 mb-2">How It Works:</h4>
                <p className="text-sm text-slate-700 whitespace-pre-line">{generatedStrategy.explanation}</p>
              </div>

              {/* Code Preview */}
              <div>
                <button
                  onClick={() => setShowCode(!showCode)}
                  className="flex items-center space-x-2 text-purple-600 hover:text-purple-700 font-medium mb-2"
                >
                  <Code className="w-4 h-4" />
                  <span>{showCode ? 'Hide' : 'Show'} Code</span>
                </button>
                
                {showCode && (
                  <pre className="bg-slate-900 text-green-400 p-4 rounded-lg overflow-x-auto text-xs max-h-96 overflow-y-auto">
                    {generatedStrategy.code}
                  </pre>
                )}
              </div>

              {/* Actions */}
              <div className="grid grid-cols-2 gap-3">
                <button
                  onClick={handleDownload}
                  className="px-4 py-3 bg-slate-100 hover:bg-slate-200 text-slate-900 rounded-lg font-medium flex items-center justify-center space-x-2 transition-colors"
                >
                  <Download className="w-4 h-4" />
                  <span>Download</span>
                </button>
                
                <button
                  onClick={handleUseStrategy}
                  className="px-4 py-3 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 text-white rounded-lg font-medium flex items-center justify-center space-x-2 transition-colors"
                >
                  <Play className="w-4 h-4" />
                  <span>Test Strategy</span>
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
