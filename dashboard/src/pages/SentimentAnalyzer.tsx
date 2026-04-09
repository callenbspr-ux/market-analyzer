import { useState, useCallback } from 'react'
import Header from '../components/layout/Header'
import ProgressTracker from '../components/shared/ProgressTracker'
import { createSentimentAnalysis, getSentimentStatus, getSentimentResults } from '../api/sentiment'
import { useSimulationPolling } from '../hooks/useSimulationPolling'
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'

export default function SentimentAnalyzer() {
  const [phase, setPhase] = useState<'form' | 'running' | 'results'>('form')
  const [analysisId, setAnalysisId] = useState<string | null>(null)
  const [results, setResults] = useState<Record<string, unknown> | null>(null)
  const [form, setForm] = useState({
    name: '', brand_name: '', product_description: '',
    recent_news: [''], target_demographics: '', industry: '',
    audience_type: 'general', max_rounds: 10,
  })

  const fetchStatus = useCallback((id: string) => getSentimentStatus(id), [])
  const { status, startPolling } = useSimulationPolling(analysisId, fetchStatus)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    const data = { ...form, recent_news: form.recent_news.filter(Boolean) }
    const analysis = await createSentimentAnalysis(data)
    setAnalysisId(analysis.id)
    setPhase('running')
    startPolling()
  }

  if (status?.status === 'completed' && phase === 'running') {
    getSentimentResults(analysisId!).then((r) => { setResults(r); setPhase('results') })
  }

  const COLORS = ['#10b981', '#ef4444', '#6b7280', '#f59e0b']

  return (
    <>
      <Header title="Sentiment Analyzer" subtitle="Predict how consumers feel about your brand" />
      <div className="p-8 overflow-y-auto">
        {phase === 'form' && (
          <form onSubmit={handleSubmit} className="max-w-3xl space-y-6">
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 space-y-4">
              <h2 className="text-lg font-semibold">Brand Details</h2>
              <div className="grid grid-cols-2 gap-4">
                <div><label className="block text-sm font-medium text-gray-700 mb-1">Analysis Name</label><input className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required /></div>
                <div><label className="block text-sm font-medium text-gray-700 mb-1">Brand Name</label><input className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" value={form.brand_name} onChange={(e) => setForm({ ...form, brand_name: e.target.value })} required /></div>
              </div>
              <div><label className="block text-sm font-medium text-gray-700 mb-1">Product Description</label><textarea className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" rows={3} value={form.product_description} onChange={(e) => setForm({ ...form, product_description: e.target.value })} /></div>
              <div className="grid grid-cols-2 gap-4">
                <div><label className="block text-sm font-medium text-gray-700 mb-1">Industry</label><input className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" value={form.industry} onChange={(e) => setForm({ ...form, industry: e.target.value })} /></div>
                <div><label className="block text-sm font-medium text-gray-700 mb-1">Target Demographics</label><input className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" value={form.target_demographics} onChange={(e) => setForm({ ...form, target_demographics: e.target.value })} /></div>
              </div>
            </div>
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 space-y-4">
              <h2 className="text-lg font-semibold">Recent News</h2>
              {form.recent_news.map((n, i) => (
                <div key={i} className="flex gap-2">
                  <input className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm" value={n} onChange={(e) => { const news = [...form.recent_news]; news[i] = e.target.value; setForm({ ...form, recent_news: news }) }} placeholder={`News item ${i + 1}`} />
                  {form.recent_news.length > 1 && <button type="button" onClick={() => setForm({ ...form, recent_news: form.recent_news.filter((_, idx) => idx !== i) })} className="text-red-500 text-sm">Remove</button>}
                </div>
              ))}
              <button type="button" onClick={() => setForm({ ...form, recent_news: [...form.recent_news, ''] })} className="text-indigo-600 text-sm font-medium">+ Add News</button>
            </div>
            <button type="submit" className="w-full py-3 bg-emerald-600 text-white rounded-xl font-semibold hover:bg-emerald-700">Analyze Sentiment</button>
          </form>
        )}

        {phase === 'running' && status && (
          <div className="max-w-2xl mx-auto bg-white rounded-xl shadow-sm border border-gray-200 p-8">
            <h2 className="text-lg font-semibold mb-6">Analyzing Sentiment...</h2>
            <ProgressTracker status={status.status} progress={status.progress} error={status.error_message} />
          </div>
        )}

        {phase === 'results' && results && (
          <div className="space-y-6">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="bg-white rounded-xl shadow-sm border p-4"><p className="text-sm text-gray-500">Total Responses</p><p className="text-2xl font-bold">{(results as Record<string, number>).total_responses || 0}</p></div>
              <div className="bg-white rounded-xl shadow-sm border p-4"><p className="text-sm text-gray-500">Positive</p><p className="text-2xl font-bold text-green-600">{((results as Record<string, Record<string, number>>).sentiment_distribution?.positive || 0)}%</p></div>
              <div className="bg-white rounded-xl shadow-sm border p-4"><p className="text-sm text-gray-500">Negative</p><p className="text-2xl font-bold text-red-600">{((results as Record<string, Record<string, number>>).sentiment_distribution?.negative || 0)}%</p></div>
              <div className="bg-white rounded-xl shadow-sm border p-4"><p className="text-sm text-gray-500">Neutral</p><p className="text-2xl font-bold text-gray-600">{((results as Record<string, Record<string, number>>).sentiment_distribution?.neutral || 0)}%</p></div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="bg-white rounded-xl shadow-sm border p-6">
                <h3 className="font-semibold mb-4">Sentiment Distribution</h3>
                <ResponsiveContainer width="100%" height={250}>
                  <PieChart>
                    <Pie data={Object.entries((results as Record<string, Record<string, number>>).sentiment_distribution || {}).map(([name, value]) => ({ name, value }))} cx="50%" cy="50%" innerRadius={60} outerRadius={90} dataKey="value" label>
                      {Object.keys((results as Record<string, Record<string, number>>).sentiment_distribution || {}).map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                    </Pie>
                    <Tooltip /><Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <div className="bg-white rounded-xl shadow-sm border p-6">
                <h3 className="font-semibold mb-4">Key Drivers</h3>
                <ResponsiveContainer width="100%" height={250}>
                  <BarChart data={Object.entries((results as Record<string, Record<string, number>>).key_drivers || {}).map(([name, count]) => ({ name, count }))}>
                    <CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="name" tick={{ fontSize: 11 }} /><YAxis /><Tooltip />
                    <Bar dataKey="count" fill="#10b981" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <button onClick={() => { setPhase('form'); setResults(null); setAnalysisId(null) }} className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700">New Analysis</button>
          </div>
        )}
      </div>
    </>
  )
}
