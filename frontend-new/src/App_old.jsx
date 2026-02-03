import { useState } from 'react'
import { AuthProvider, useAuth } from './contexts/AuthContext'
import Auth from './components/Auth'
import StrategyUpload from './components/StrategyUpload'
import TraderVisualization from './components/TraderVisualization'
import Dashboard from './components/Dashboard'
import AIStrategyGenerator from './components/AIStrategyGenerator'
import Marketplace from './components/Marketplace'
import PaperTrading from './components/PaperTrading'
import UsageDashboard from './components/UsageDashboard'
import { LogOut, User, TrendingUp, Menu, X } from 'lucide-react'

function AppContent() {
  const { user, loading, logout, isAuthenticated } = useAuth()
  const [currentView, setCurrentView] = useState('dashboard')
  const [strategyId, setStrategyId] = useState(null)
  const [generatedFile, setGeneratedFile] = useState(null)
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-slate-600">Loading...</p>
        </div>
      </div>
    )
  }

  if (!isAuthenticated) {
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-50 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            {/* Logo */}
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-br from-emerald-500 to-teal-600 rounded-xl flex items-center justify-center shadow-lg">
                <TrendingUp className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold bg-gradient-to-r from-emerald-600 to-teal-600 bg-clip-text text-transparent">ClearTrade</h1>
                <p className="text-xs text-slate-600">Algo Trading Platform</p>
              </div>
            </div>
            {/* Mobile menu button */}
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="md:hidden p-2 rounded-lg text-slate-600 hover:bg-slate-100"
            >
              {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
            {/* Desktop Navigation */}
            <nav className="hidden md:flex items-center space-x-2">
              <button
                onClick={() => setCurrentView('dashboard')}
                className={`px-4 py-2 rounded-lg font-medium transition-all ${
                  currentView === 'dashboard'
                    ? 'bg-blue-600 text-white shadow-md'
                    : 'text-slate-600 hover:bg-slate-100'
                }`}
              >
                Dashboard
              </button>
              <button
                onClick={() => setCurrentView('marketplace')}
                className={`px-4 py-2 rounded-lg font-medium transition-all ${
                  currentView === 'marketplace'
                    ? 'bg-green-600 text-white shadow-md'
                    : 'text-slate-600 hover:bg-slate-100'
                }`}
              >
                Marketplace
              </button>
              <button
                onClick={() => setCurrentView('ai-generator')}
                className={`px-4 py-2 rounded-lg font-medium transition-all ${
                  currentView === 'ai-generator'
                    ? 'bg-purple-600 text-white shadow-md'
                    : 'text-slate-600 hover:bg-slate-100'
                }`}
              >
                AI Generator
              </button>
              <button
                onClick={() => setCurrentView('paper-trading')}
                className={`px-4 py-2 rounded-lg font-medium transition-all ${
                  currentView === 'paper-trading'
                    ? 'bg-orange-600 text-white shadow-md'
                    : 'text-slate-600 hover:bg-slate-100'
                }`}
              >
                Paper Trading
              </button>
              <button
                onClick={() => setCurrentView('upload')}
                className={`px-4 py-2 rounded-lg font-medium transition-all ${
                  currentView === 'upload'
                    ? 'bg-blue-600 text-white shadow-md'
                    : 'text-slate-600 hover:bg-slate-100'
                }`}
              >
                Upload Strategy
              </button>
              {strategyId && (
                <button
                  onClick={() => setCurrentView('visualization')}
                  className={`px-4 py-2 rounded-lg font-medium transition-all ${
                    currentView === 'visualization'
                      ? 'bg-blue-600 text-white shadow-md'
                      : 'text-slate-600 hover:bg-slate-100'
                  }`}
                >
                  Visualization
                </button>
              )}
              <button
                onClick={() => setCurrentView('usage')}
                className={`px-4 py-2 rounded-lg font-medium transition-all ${
                  currentView === 'usage'
                    ? 'bg-emerald-600 text-white shadow-md'
                    : 'text-slate-600 hover:bg-slate-100'
                }`}
              >
                Usage
              </button>
            </nav>
              <button
                onClick={logout}
                className="px-4 py-2 text-slate-600 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors flex items-center space-x-2"
              >
                <LogOut className="w-4 h-4" />
                <span className="text-sm font-medium">Logout</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {currentView === 'dashboard' && (
          <Dashboard onNavigateToUpload={() => setCurrentView('upload')} />
        )}
        {currentView === 'marketplace' && (
          <Marketplace 
            onStrategySelected={(file) => {
              setGeneratedFile(file)
              setCurrentView('upload')
            }}
          />
        )}
        {currentView === 'ai-generator' && (
          <AIStrategyGenerator 
            onStrategyGenerated={(file) => {
              setGeneratedFile(file)
              setCurrentView('upload')
            }}
          />
        )}
        {currentView === 'paper-trading' && (
          <PaperTrading />
        )}
        {currentView === 'usage' && (
          <UsageDashboard />
        )}
        {currentView === 'upload' && (
          <StrategyUpload 
            preloadedFile={generatedFile}
            onStrategyUploaded={(sid) => {
              setStrategyId(sid)
              setGeneratedFile(null)
              setCurrentView('visualization')
            }}
          />
        )}
        {currentView === 'visualization' && strategyId && (
          <TraderVisualization strategyId={strategyId} />
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-slate-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <p className="text-center text-sm text-slate-600">
            © 2025 RetAlgo Compliance. For demonstration purposes only. Not investment advice.
          </p>
        </div>
      </footer>
    </div>
  )
}

function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  )
}

export default App
