import { useState, useCallback } from 'react'
import Header from '../components/layout/Header'
import ProgressTracker from '../components/shared/ProgressTracker'
import { createCompetitorAnalysis, getCompetitorStatus, getCompetitorResults } from '../api/competitors'
import { useSimulationPolling } from '../hooks/useSimulationPolling'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'

interface Competitor { name: string; position: string; recent_moves: string[] }

export default function CompetitorWarRoom() {
  const [phase, setPhase] = useState<'form' | 'running' | 'results'>('form')
  const [analysisId, setAnalysisId] = useState<string | null>(null)
  const [results, setResults] = useState<Record<string, unknown> | null>(null)
  const [form, setForm] = useState({
    name: '', your_brand: '', your_position: '', market_context: '',
    audience_type: 'general', max_rounds: 10,
    competitors: [{ name: '', position: '', recent_moves: [''] }] as Competitor[],
  })

  const fetchStatus = useCallback((id: string) => getCompetitorStatus(id), [])
  const { status, startPolling } = useSimulationPolling(analysisId, fetchStatus)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    const data = {
      ...form,
      competitors: form.competitors.map(c => ({ ...c, recent_moves: c.recent_moves.filter(Boolean) })),
    }
    const analysis = await createCompetitorAnalysis(data)
    setAnalysisId(analysis.id)
    setPhase('running')
    startPolling()
  }

  if (status?.status === 'completed' && phase === 'running') {
    getCompetitorResults(analysisId!).then((r) => { setResults(r); setPhase('results') })
  }

  const updateCompetitor = (i: number, field: string, value: unknown) => {
    const comps = [...form.competitors]
    comps[i] = { ...comps[i], [field]: value }
    setForm({ ...form, competitors: comps })
  }

  return (
    <>
      <Header title="Competitor War Room" subtitle="Simulate competitive dynamics and find optimal strategies" />
      <div className="p-8 overflow-y-auto">
        {phase === 'form' && (
          <form onSubmit={handleSubmit} className="max-w-3xl space-y-6">
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 space-y-4">
              <h2 className="text-lg font-semibold">Your Brand</h2>
              <div className="grid grid-cols-2 gap-4">
                <div><label className="block text-sm font-medium text-gray-700 mb-1">Analysis Name</label><input className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required /></div>
                <div><label className="block text-sm font-medium text-gray-700 mb-1">Your Brand</label><input className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" value={form.your_brand} onChange={(e) => setForm({ ...form, your_brand: e.target.value })} required /></div>
              </div>
              <div><label className="block text-sm font-medium text-gray-700 mb-1">Your Market Position</label><input className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" value={form.your_position} onChange={(e) => setForm({ ...form, your_position: e.target.value })} /></div>
            </div>

            {form.competitors.map((comp, i) => (
              <div key={i} className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 space-y-4">
                <div className="flex justify-between items-center">
                  <h2 className="text-lg font-semibold">Competitor {i + 1}</h2>
                  {form.competitors.length > 1 && <button type="button" onClick={() => setForm({ ...form, competitors: form.competitors.filter((_, idx) => idx !== i) })} className="text-red-500 text-sm">Remove</button>}
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div><label className="block text-sm font-medium text-gray-700 mb-1">Name</label><input className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" value={comp.name} onChange={(e) => updateCompetitor(i, 'name', e.target.value)} required /></div>
                  <div><label className="block text-sm font-medium text-gray-700 mb-1">Position</label><input className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" value={comp.position} onChange={(e) => updateCompetitor(i, 'position', e.target.value)} /></div>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Recent Moves</label>
                  {comp.recent_moves.map((m, mi) => (
                    <div key={mi} className="flex gap-2 mb-2">
                      <input className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm" value={m} onChange={(e) => { const moves = [...comp.recent_moves]; moves[mi] = e.target.value; updateCompetitor(i, 'recent_moves', moves) }} placeholder={`Move ${mi + 1}`} />
                    </div>
                  ))}
                  <button type="button" onClick={() => updateCompetitor(i, 'recent_moves', [...comp.recent_moves, ''])} className="text-indigo-600 text-sm font-medium">+ Add Move</button>
                </div>
              </div>
            ))}

            {form.competitors.length < 5 && (
              <button type="button" onClick={() => setForm({ ...form, competitors: [...form.competitors, { name: '', position: '', recent_moves: [''] }] })} className="w-full py-2 border-2 border-dashed border-gray-300 rounded-xl text-gray-500 hover:border-gray-400">+ Add Competitor</button>
            )}

            <button type="submit" className="w-full py-3 bg-amber-600 text-white rounded-xl font-semibold hover:bg-amber-700">Launch Competitive Analysis</button>
          </form>
        )}

        {phase === 'running' && status && (
          <div className="max-w-2xl mx-auto bg-white rounded-xl shadow-sm border border-gray-200 p-8">
            <h2 className="text-lg font-semibold mb-6">Analyzing Competition...</h2>
            <ProgressTracker status={status.status} progress={status.progress} error={status.error_message} />
          </div>
        )}

        {phase === 'results' && results && (
          <div className="space-y-6">
            <div className="bg-white rounded-xl shadow-sm border p-6">
              <h3 className="font-semibold mb-4">Market Share Estimate (by brand mention)</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={Object.entries((results as Record<string, Record<string, number>>).market_share_estimate || {}).map(([name, share]) => ({ name, share }))}>
                  <CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="name" /><YAxis /><Tooltip /><Legend />
                  <Bar dataKey="share" fill="#f59e0b" radius={[4, 4, 0, 0]} name="Market Share %" />
                </BarChart>
              </ResponsiveContainer>
            </div>

            <div className="bg-white rounded-xl shadow-sm border p-6">
              <h3 className="font-semibold mb-4">Brand Sentiment Comparison</h3>
              <div className="space-y-3">
                {Object.entries((results as Record<string, Record<string, Record<string, number>>>).brand_sentiment || {}).map(([brand, sent]) => (
                  <div key={brand} className="flex items-center gap-4">
                    <span className="w-32 text-sm font-medium">{brand}</span>
                    <div className="flex gap-2 text-xs">
                      <span className="text-green-600">+{sent.positive}</span>
                      <span className="text-red-600">-{sent.negative}</span>
                      <span className={`font-bold ${sent.net >= 0 ? 'text-green-700' : 'text-red-700'}`}>Net: {sent.net}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <button onClick={() => { setPhase('form'); setResults(null); setAnalysisId(null) }} className="px-4 py-2 bg-amber-600 text-white rounded-lg hover:bg-amber-700">New Analysis</button>
          </div>
        )}
      </div>
    </>
  )
}
