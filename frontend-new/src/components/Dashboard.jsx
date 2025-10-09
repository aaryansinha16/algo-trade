import { TrendingUp, Shield, FileText, Zap } from 'lucide-react'

export default function Dashboard({ onNavigateToUpload }) {
  const features = [
    {
      icon: Shield,
      title: 'Compliance Ready',
      description: 'Generate SEBI-compliant reports with cryptographic signatures for audit trails',
      color: 'blue'
    },
    {
      icon: TrendingUp,
      title: 'Backtesting Engine',
      description: 'Deterministic backtesting with historical data replay and P&L tracking',
      color: 'green'
    },
    {
      icon: FileText,
      title: 'AI Explainability',
      description: 'GPT-powered strategy explanations with risk analysis and recommendations',
      color: 'purple'
    },
    {
      icon: Zap,
      title: 'Real-time Visualization',
      description: 'Interactive charts showing trades, signals, and account performance',
      color: 'orange'
    }
  ]

  const stats = [
    { label: 'Strategies Tested', value: '0', change: '+0%' },
    { label: 'Reports Generated', value: '0', change: '+0%' },
    { label: 'Avg Processing Time', value: '~10s', change: 'Fast' },
    { label: 'Compliance Score', value: '100%', change: 'Excellent' }
  ]

  return (
    <div className="space-y-8">
      {/* Hero Section */}
      <div className="bg-gradient-to-r from-blue-600 to-indigo-600 rounded-2xl shadow-xl p-8 text-white">
        <div className="max-w-3xl">
          <h2 className="text-3xl font-bold mb-4">
            Algorithmic Trading Compliance Made Simple
          </h2>
          <p className="text-blue-100 text-lg mb-6">
            Upload your trading strategy, get instant backtesting results, AI-powered explainability reports, 
            and compliance-ready documentation—all in one platform.
          </p>
          <button
            onClick={onNavigateToUpload}
            className="bg-white text-blue-600 px-6 py-3 rounded-lg font-semibold hover:bg-blue-50 transition-all shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
          >
            Upload Your First Strategy →
          </button>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        {stats.map((stat, idx) => (
          <div key={idx} className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
            <p className="text-sm text-slate-600 mb-1">{stat.label}</p>
            <p className="text-3xl font-bold text-slate-900 mb-2">{stat.value}</p>
            <p className="text-sm text-green-600 font-medium">{stat.change}</p>
          </div>
        ))}
      </div>

      {/* Features Grid */}
      <div>
        <h3 className="text-2xl font-bold text-slate-900 mb-6">Platform Features</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {features.map((feature, idx) => {
            const Icon = feature.icon
            const colorClasses = {
              blue: 'bg-blue-100 text-blue-600',
              green: 'bg-green-100 text-green-600',
              purple: 'bg-purple-100 text-purple-600',
              orange: 'bg-orange-100 text-orange-600'
            }
            
            return (
              <div key={idx} className="bg-white rounded-xl shadow-md p-6 border border-slate-200 hover:shadow-lg transition-shadow">
                <div className={`w-12 h-12 rounded-lg ${colorClasses[feature.color]} flex items-center justify-center mb-4`}>
                  <Icon className="w-6 h-6" />
                </div>
                <h4 className="text-lg font-semibold text-slate-900 mb-2">{feature.title}</h4>
                <p className="text-slate-600">{feature.description}</p>
              </div>
            )
          })}
        </div>
      </div>

      {/* How It Works */}
      <div className="bg-white rounded-xl shadow-md p-8 border border-slate-200">
        <h3 className="text-2xl font-bold text-slate-900 mb-6">How It Works</h3>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          {[
            { step: '1', title: 'Upload Strategy', desc: 'Upload your Python strategy file with metadata' },
            { step: '2', title: 'Run Backtest', desc: 'Automated backtesting on historical data' },
            { step: '3', title: 'AI Analysis', desc: 'GPT generates explainability report' },
            { step: '4', title: 'Download Report', desc: 'Get signed PDF with audit trail' }
          ].map((item, idx) => (
            <div key={idx} className="text-center">
              <div className="w-12 h-12 bg-blue-600 text-white rounded-full flex items-center justify-center text-xl font-bold mx-auto mb-3">
                {item.step}
              </div>
              <h5 className="font-semibold text-slate-900 mb-2">{item.title}</h5>
              <p className="text-sm text-slate-600">{item.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
