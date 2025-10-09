import { useState } from 'react'
import { Upload, FileCode, DollarSign, AlertCircle, CheckCircle2, Loader2 } from 'lucide-react'
import axios from 'axios'
import { useAuth } from '../contexts/AuthContext'

const API_BASE = 'http://localhost:8001'

export default function StrategyUpload({ onStrategyUploaded }) {
  const { getAuthHeader } = useAuth()
  const [file, setFile] = useState(null)
  const [strategyName, setStrategyName] = useState('sample-strategy')
  const [cash, setCash] = useState(100000)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState(null)
  const [dragActive, setDragActive] = useState(false)

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0])
      setError(null)
    }
  }

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0])
      setError(null)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (!file) {
      setError('Please select a strategy file')
      return
    }

    setUploading(true)
    setError(null)

    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('name', strategyName)
      formData.append('cash', cash)

      const response = await axios.post(`${API_BASE}/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
          ...getAuthHeader()
        }
      })

      if (response.data.strategy_id) {
        onStrategyUploaded(response.data.strategy_id)
      }
    } catch (err) {
      const errorDetail = err.response?.data?.detail
      if (typeof errorDetail === 'object' && errorDetail.upgrade_required) {
        setError(`${errorDetail.message} Upgrade to PRO for unlimited access!`)
      } else {
        setError(errorDetail || 'Failed to upload strategy')
      }
      setUploading(false)
    }
  }

  return (
    <div className="max-w-3xl mx-auto">
      <div className="bg-white rounded-2xl shadow-xl border border-slate-200 overflow-hidden">
        {/* Header */}
        <div className="bg-gradient-to-r from-blue-600 to-indigo-600 px-8 py-6">
          <h2 className="text-2xl font-bold text-white mb-2">Upload Trading Strategy</h2>
          <p className="text-blue-100">
            Upload your Python strategy file to run backtesting and generate compliance reports
          </p>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="p-8 space-y-6">
          {/* File Upload Area */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">
              Strategy File *
            </label>
            <div
              className={`relative border-2 border-dashed rounded-xl p-8 text-center transition-all ${
                dragActive
                  ? 'border-blue-500 bg-blue-50'
                  : file
                  ? 'border-green-500 bg-green-50'
                  : 'border-slate-300 hover:border-slate-400'
              }`}
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
            >
              <input
                type="file"
                onChange={handleFileChange}
                accept=".py,.txt,.json"
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
              />
              
              {file ? (
                <div className="flex items-center justify-center space-x-3">
                  <CheckCircle2 className="w-8 h-8 text-green-600" />
                  <div className="text-left">
                    <p className="font-semibold text-slate-900">{file.name}</p>
                    <p className="text-sm text-slate-600">{(file.size / 1024).toFixed(2)} KB</p>
                  </div>
                </div>
              ) : (
                <div>
                  <Upload className="w-12 h-12 text-slate-400 mx-auto mb-3" />
                  <p className="text-slate-700 font-medium mb-1">
                    Drop your strategy file here or click to browse
                  </p>
                  <p className="text-sm text-slate-500">
                    Supports .py, .txt, .json files
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* Strategy Name */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">
              <FileCode className="w-4 h-4 inline mr-1" />
              Strategy Name
            </label>
            <input
              type="text"
              value={strategyName}
              onChange={(e) => setStrategyName(e.target.value)}
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition-all"
              placeholder="e.g., MA Crossover Strategy"
            />
          </div>

          {/* Initial Cash */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">
              <DollarSign className="w-4 h-4 inline mr-1" />
              Initial Cash (₹)
            </label>
            <input
              type="number"
              value={cash}
              onChange={(e) => setCash(Number(e.target.value))}
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition-all"
              placeholder="100000"
              min="1000"
            />
          </div>

          {/* Error Message */}
          {error && (
            <div className="flex items-center space-x-2 p-4 bg-red-50 border border-red-200 rounded-lg">
              <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0" />
              <p className="text-sm text-red-800">{error}</p>
            </div>
          )}

          {/* Submit Button */}
          <button
            type="submit"
            disabled={uploading || !file}
            className={`w-full py-4 rounded-lg font-semibold text-white transition-all shadow-lg ${
              uploading || !file
                ? 'bg-slate-400 cursor-not-allowed'
                : 'bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 hover:shadow-xl transform hover:-translate-y-0.5'
            }`}
          >
            {uploading ? (
              <span className="flex items-center justify-center space-x-2">
                <Loader2 className="w-5 h-5 animate-spin" />
                <span>Processing Strategy...</span>
              </span>
            ) : (
              'Upload & Run Backtest'
            )}
          </button>

          {/* Info Box */}
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <p className="text-sm text-blue-900">
              <strong>What happens next?</strong> Your strategy will be backtested on historical data, 
              analyzed by AI for compliance, and a detailed PDF report will be generated with trade visualization.
            </p>
          </div>
        </form>
      </div>
    </div>
  )
}
