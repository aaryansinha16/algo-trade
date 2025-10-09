import { useState, useEffect } from 'react'
import { Play, Pause, Square, TrendingUp, TrendingDown, Activity, DollarSign, Target, AlertCircle } from 'lucide-react'
import axios from 'axios'

const API_BASE = 'http://localhost:8001'

export default function PaperTrading() {
  const [sessions, setSessions] = useState([])
  const [activeSession, setActiveSession] = useState(null)
  const [loading, setLoading] = useState(false)
  const [showStartModal, setShowStartModal] = useState(false)
  const [currentPrice, setCurrentPrice] = useState(null)
  const [tradeQuantity, setTradeQuantity] = useState(1)
  
  // Start session form
  const [strategyName, setStrategyName] = useState('Test Strategy')
  const [symbol, setSymbol] = useState('NIFTY50')
  const [initialCapital, setInitialCapital] = useState(100000)

  useEffect(() => {
    loadSessions()
    
    // Auto-refresh active session every 2 seconds
    const interval = setInterval(() => {
      if (activeSession && activeSession.status === 'running') {
        refreshSession(activeSession.id)
        loadCurrentPrice(activeSession.symbol)
      }
    }, 2000)
    
    return () => clearInterval(interval)
  }, [activeSession])

  const loadCurrentPrice = async (symbol) => {
    try {
      const response = await axios.get(`${API_BASE}/paper-trading/market/price/${symbol}`)
      setCurrentPrice(response.data.price)
    } catch (err) {
      console.error('Error loading price:', err)
    }
  }

  const loadSessions = async () => {
    try {
      const response = await axios.get(`${API_BASE}/paper-trading/sessions`)
      setSessions(response.data)
    } catch (err) {
      console.error('Error loading sessions:', err)
    }
  }

  const refreshSession = async (sessionId) => {
    try {
      const response = await axios.get(`${API_BASE}/paper-trading/sessions/${sessionId}`)
      setActiveSession(response.data)
      
      // Update in sessions list
      setSessions(prev => prev.map(s => s.id === sessionId ? response.data : s))
    } catch (err) {
      console.error('Error refreshing session:', err)
    }
  }

  const startSession = async () => {
    setLoading(true)
    try {
      const response = await axios.post(`${API_BASE}/paper-trading/sessions/start`, {
        strategy_id: `strat_${Date.now()}`,
        strategy_name: strategyName,
        symbol,
        initial_capital: initialCapital
      })
      
      setActiveSession(response.data)
      setSessions(prev => [response.data, ...prev])
      setShowStartModal(false)
      
      // Load initial price for the selected symbol
      loadCurrentPrice(symbol)
    } catch (err) {
      console.error('Error starting session:', err)
    } finally {
      setLoading(false)
    }
  }

  const stopSession = async (sessionId) => {
    try {
      const response = await axios.post(`${API_BASE}/paper-trading/sessions/${sessionId}/stop`)
      setActiveSession(response.data)
      loadSessions()
    } catch (err) {
      console.error('Error stopping session:', err)
    }
  }

  const pauseSession = async (sessionId) => {
    try {
      const response = await axios.post(`${API_BASE}/paper-trading/sessions/${sessionId}/pause`)
      setActiveSession(response.data)
    } catch (err) {
      console.error('Error pausing session:', err)
    }
  }

  const resumeSession = async (sessionId) => {
    try {
      const response = await axios.post(`${API_BASE}/paper-trading/sessions/${sessionId}/resume`)
      setActiveSession(response.data)
    } catch (err) {
      console.error('Error resuming session:', err)
    }
  }

  const executeTrade = async (side) => {
    if (!activeSession || !currentPrice) return
    
    try {
      await axios.post(`${API_BASE}/paper-trading/orders/place`, {
        session_id: activeSession.id,
        symbol: activeSession.symbol,
        side: side,
        order_type: 'market',
        quantity: tradeQuantity
      })
      refreshSession(activeSession.id)
      setTradeQuantity(1) // Reset quantity
    } catch (err) {
      console.error('Error executing trade:', err)
      alert(err.response?.data?.detail || 'Trade failed')
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-orange-600 to-red-600 rounded-2xl shadow-xl p-8 text-white">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <Activity className="w-10 h-10" />
            <div>
              <h2 className="text-3xl font-bold">Paper Trading</h2>
              <p className="text-orange-100">Test strategies live with paper money - zero risk!</p>
            </div>
          </div>
          <button
            onClick={() => setShowStartModal(true)}
            className="bg-white text-orange-600 px-6 py-3 rounded-lg font-semibold hover:bg-orange-50 transition-all shadow-lg flex items-center space-x-2"
          >
            <Play className="w-5 h-5" />
            <span>Start Trading</span>
          </button>
        </div>
      </div>

      {/* Active Session Dashboard */}
      {activeSession ? (
        <div className="space-y-6">
          {/* Session Info & Controls */}
          <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h3 className="text-xl font-bold text-slate-900">{activeSession.strategy_name}</h3>
                <p className="text-sm text-slate-600">{activeSession.symbol} • Session ID: {activeSession.id.slice(0, 12)}</p>
              </div>
              
              <div className="flex items-center space-x-2">
                {activeSession.status === 'running' ? (
                  <>
                    <button
                      onClick={() => pauseSession(activeSession.id)}
                      className="px-4 py-2 bg-yellow-100 text-yellow-700 rounded-lg hover:bg-yellow-200 transition-colors flex items-center space-x-2"
                    >
                      <Pause className="w-4 h-4" />
                      <span>Pause</span>
                    </button>
                    <button
                      onClick={() => stopSession(activeSession.id)}
                      className="px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 transition-colors flex items-center space-x-2"
                    >
                      <Square className="w-4 h-4" />
                      <span>Stop</span>
                    </button>
                  </>
                ) : activeSession.status === 'paused' ? (
                  <>
                    <button
                      onClick={() => resumeSession(activeSession.id)}
                      className="px-4 py-2 bg-green-100 text-green-700 rounded-lg hover:bg-green-200 transition-colors flex items-center space-x-2"
                    >
                      <Play className="w-4 h-4" />
                      <span>Resume</span>
                    </button>
                    <button
                      onClick={() => stopSession(activeSession.id)}
                      className="px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 transition-colors flex items-center space-x-2"
                    >
                      <Square className="w-4 h-4" />
                      <span>Stop</span>
                    </button>
                  </>
                ) : (
                  <span className="px-4 py-2 bg-slate-100 text-slate-700 rounded-lg">Stopped</span>
                )}
              </div>
            </div>

            {/* Live Price Ticker */}
            {currentPrice && (
              <div className="mb-4 p-3 bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-lg">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-slate-600">Live Market Price</p>
                    <p className="text-2xl font-bold text-blue-600">{activeSession.symbol}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-3xl font-bold text-slate-900">₹{currentPrice.toLocaleString()}</p>
                    <p className="text-xs text-slate-500">Updates every 2 seconds</p>
                  </div>
                </div>
              </div>
            )}

            {/* Metrics */}
            <div className="grid grid-cols-4 gap-4">
              <div className="bg-slate-50 p-4 rounded-lg">
                <p className="text-sm text-slate-600 mb-1">Capital</p>
                <p className="text-2xl font-bold text-slate-900">₹{activeSession.current_capital.toLocaleString()}</p>
                <p className="text-xs text-slate-500">Initial: ₹{activeSession.initial_capital.toLocaleString()}</p>
              </div>
              
              <div className={`p-4 rounded-lg ${activeSession.total_pnl >= 0 ? 'bg-green-50' : 'bg-red-50'}`}>
                <p className="text-sm text-slate-600 mb-1">P&L</p>
                <p className={`text-2xl font-bold ${activeSession.total_pnl >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                  {activeSession.total_pnl >= 0 ? '+' : ''}₹{activeSession.total_pnl.toLocaleString()}
                </p>
                <p className={`text-xs ${activeSession.total_pnl >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                  {activeSession.total_pnl_percent >= 0 ? '+' : ''}{activeSession.total_pnl_percent.toFixed(2)}%
                </p>
              </div>
              
              <div className="bg-slate-50 p-4 rounded-lg">
                <p className="text-sm text-slate-600 mb-1">Trades</p>
                <p className="text-2xl font-bold text-slate-900">{activeSession.total_trades}</p>
                <p className="text-xs text-green-600">{activeSession.winning_trades}W / {activeSession.losing_trades}L</p>
              </div>
              
              <div className="bg-slate-50 p-4 rounded-lg">
                <p className="text-sm text-slate-600 mb-1">Win Rate</p>
                <p className="text-2xl font-bold text-slate-900">
                  {activeSession.total_trades > 0 ? ((activeSession.winning_trades / activeSession.total_trades) * 100).toFixed(0) : 0}%
                </p>
              </div>
            </div>
          </div>

          {/* Manual Trading Controls */}
          {activeSession.status === 'running' && (
            <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
              <h4 className="font-semibold text-slate-900 mb-4">Manual Trading</h4>
              
              {/* Quantity Input */}
              <div className="mb-4">
                <label className="block text-sm font-semibold text-slate-700 mb-2">
                  Quantity
                </label>
                <input
                  type="number"
                  value={tradeQuantity}
                  onChange={(e) => setTradeQuantity(Math.max(1, parseInt(e.target.value) || 1))}
                  className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-orange-500 outline-none"
                  min="1"
                  step="1"
                />
                {currentPrice && (
                  <p className="text-sm text-slate-600 mt-2">
                    Total: ₹{(tradeQuantity * currentPrice).toLocaleString()} 
                    <span className="text-slate-400"> ({tradeQuantity} × ₹{currentPrice.toLocaleString()})</span>
                  </p>
                )}
              </div>

              {/* Buy/Sell Buttons */}
              <div className="grid grid-cols-2 gap-4">
                <button
                  onClick={() => executeTrade('buy')}
                  disabled={!currentPrice}
                  className="py-3 bg-green-600 hover:bg-green-700 text-white rounded-lg font-semibold transition-colors disabled:bg-slate-400 disabled:cursor-not-allowed"
                >
                  <div className="text-center">
                    <div className="text-lg">BUY</div>
                    {currentPrice && (
                      <div className="text-xs opacity-90">@ ₹{currentPrice.toLocaleString()}</div>
                    )}
                  </div>
                </button>
                <button
                  onClick={() => executeTrade('sell')}
                  disabled={!currentPrice}
                  className="py-3 bg-red-600 hover:bg-red-700 text-white rounded-lg font-semibold transition-colors disabled:bg-slate-400 disabled:cursor-not-allowed"
                >
                  <div className="text-center">
                    <div className="text-lg">SELL</div>
                    {currentPrice && (
                      <div className="text-xs opacity-90">@ ₹{currentPrice.toLocaleString()}</div>
                    )}
                  </div>
                </button>
              </div>
            </div>
          )}

          {/* Positions */}
          {activeSession.positions.length > 0 && (
            <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
              <h4 className="font-semibold text-slate-900 mb-4">Open Positions</h4>
              <div className="space-y-3">
                {activeSession.positions.map((position, idx) => (
                  <div key={idx} className="flex items-center justify-between p-4 bg-slate-50 rounded-lg">
                    <div>
                      <p className="font-semibold text-slate-900">{position.symbol}</p>
                      <p className="text-sm text-slate-600">Qty: {position.quantity} @ ₹{position.average_price.toFixed(2)}</p>
                    </div>
                    <div className="text-right">
                      <p className="font-semibold text-slate-900">₹{position.current_price.toFixed(2)}</p>
                      <p className={`text-sm font-semibold ${position.pnl >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                        {position.pnl >= 0 ? '+' : ''}₹{position.pnl.toFixed(2)} ({position.pnl_percent.toFixed(2)}%)
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Recent Orders */}
          {activeSession.orders.length > 0 && (
            <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
              <h4 className="font-semibold text-slate-900 mb-4">Recent Orders</h4>
              <div className="space-y-2">
                {activeSession.orders.slice(-5).reverse().map((order) => (
                  <div key={order.id} className="flex items-center justify-between p-3 bg-slate-50 rounded-lg text-sm">
                    <span className={`px-2 py-1 rounded ${order.side === 'buy' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                      {order.side.toUpperCase()}
                    </span>
                    <span className="text-slate-700">{order.quantity} @ ₹{order.filled_price?.toFixed(2)}</span>
                    <span className="text-slate-500">{new Date(order.created_at).toLocaleTimeString()}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="text-center py-12 bg-white rounded-xl shadow-md">
          <Activity className="w-16 h-16 text-slate-300 mx-auto mb-4" />
          <p className="text-slate-600 mb-4">No active trading session</p>
          <button
            onClick={() => setShowStartModal(true)}
            className="px-6 py-3 bg-orange-600 text-white rounded-lg font-semibold hover:bg-orange-700 transition-colors"
          >
            Start Paper Trading
          </button>
        </div>
      )}

      {/* Start Session Modal */}
      {showStartModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-2xl p-8 max-w-md w-full mx-4">
            <h3 className="text-2xl font-bold text-slate-900 mb-6">Start Paper Trading</h3>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-2">Strategy Name</label>
                <input
                  type="text"
                  value={strategyName}
                  onChange={(e) => setStrategyName(e.target.value)}
                  className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-orange-500 outline-none"
                />
              </div>
              
              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-2">Symbol</label>
                <select
                  value={symbol}
                  onChange={(e) => setSymbol(e.target.value)}
                  className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-orange-500 outline-none"
                >
                  <optgroup label="Indices">
                    <option value="NIFTY50">NIFTY 50</option>
                    <option value="BANKNIFTY">BANK NIFTY</option>
                  </optgroup>
                  <optgroup label="Top Stocks (Available)">
                    <option value="RELIANCE">Reliance Industries</option>
                    <option value="TCS">Tata Consultancy Services</option>
                    <option value="INFY">Infosys</option>
                    <option value="HDFCBANK">HDFC Bank</option>
                  </optgroup>
                  <optgroup label="More Stocks (Download to Enable)">
                    <option value="ICICIBANK" disabled>ICICI Bank</option>
                    <option value="HINDUNILVR" disabled>Hindustan Unilever</option>
                    <option value="ITC" disabled>ITC</option>
                    <option value="SBIN" disabled>State Bank of India</option>
                    <option value="BHARTIARTL" disabled>Bharti Airtel</option>
                    <option value="KOTAKBANK" disabled>Kotak Mahindra Bank</option>
                    <option value="LT" disabled>Larsen & Toubro</option>
                    <option value="AXISBANK" disabled>Axis Bank</option>
                    <option value="BAJFINANCE" disabled>Bajaj Finance</option>
                    <option value="ASIANPAINT" disabled>Asian Paints</option>
                    <option value="MARUTI" disabled>Maruti Suzuki</option>
                    <option value="TITAN" disabled>Titan Company</option>
                  </optgroup>
                </select>
              </div>
              
              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-2">Initial Capital (₹)</label>
                <input
                  type="number"
                  value={initialCapital}
                  onChange={(e) => setInitialCapital(Number(e.target.value))}
                  className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-orange-500 outline-none"
                  min="10000"
                  step="10000"
                />
              </div>
            </div>
            
            <div className="flex space-x-3 mt-6">
              <button
                onClick={() => setShowStartModal(false)}
                className="flex-1 px-4 py-3 bg-slate-100 text-slate-700 rounded-lg font-semibold hover:bg-slate-200 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={startSession}
                disabled={loading}
                className="flex-1 px-4 py-3 bg-orange-600 text-white rounded-lg font-semibold hover:bg-orange-700 transition-colors disabled:bg-slate-400"
              >
                {loading ? 'Starting...' : 'Start Trading'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
