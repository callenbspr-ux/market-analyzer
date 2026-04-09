import { useState } from 'react'
import MetricsChart from './MetricsChart'
import type { CampaignResults as CampaignResultsType } from '../../types/campaign'

interface Props {
  results: CampaignResultsType
}

export default function CampaignResults({ results }: Props) {
  const [tab, setTab] = useState<'metrics' | 'posts' | 'report'>('metrics')
  const { metrics } = results

  return (
    <div className="space-y-6">
      {/* Summary Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <MetricCard label="Total Posts" value={metrics.total_posts} />
        <MetricCard label="Engagement Rate" value={`${metrics.engagement_rate}%`} />
        <MetricCard label="Virality Score" value={`${metrics.virality_score}%`} />
        <MetricCard label="Agents Engaged" value={metrics.unique_agents_engaged} />
      </div>

      {/* Tabs */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200">
        <div className="border-b border-gray-200 px-6">
          <div className="flex gap-6">
            {(['metrics', 'posts', 'report'] as const).map((t) => (
              <button
                key={t}
                onClick={() => setTab(t)}
                className={`py-3 text-sm font-medium border-b-2 transition-colors ${
                  tab === t ? 'border-indigo-500 text-indigo-600' : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                {t === 'metrics' ? 'Metrics & Charts' : t === 'posts' ? 'Sample Posts' : 'Full Report'}
              </button>
            ))}
          </div>
        </div>

        <div className="p-6">
          {tab === 'metrics' && <MetricsChart metrics={metrics} />}
          {tab === 'posts' && (
            <div className="space-y-3 max-h-96 overflow-y-auto">
              {(results.sample_posts || []).length === 0 ? (
                <p className="text-gray-500">No posts collected.</p>
              ) : (
                results.sample_posts.map((post, i) => (
                  <div key={i} className="p-3 bg-gray-50 rounded-lg text-sm">
                    <p className="text-gray-700">{String((post as Record<string, unknown>).content || (post as Record<string, unknown>).text || JSON.stringify(post))}</p>
                    {(post as Record<string, unknown>).agent_id ? <p className="text-xs text-gray-400 mt-1">Agent: {String((post as Record<string, unknown>).agent_id)}</p> : null}
                  </div>
                ))
              )}
            </div>
          )}
          {tab === 'report' && (
            <div className="prose prose-sm max-w-none">
              {results.report ? (
                <pre className="whitespace-pre-wrap text-sm text-gray-700">{results.report}</pre>
              ) : (
                <p className="text-gray-500">No report generated.</p>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

function MetricCard({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-4">
      <p className="text-sm text-gray-500">{label}</p>
      <p className="text-2xl font-bold text-gray-900 mt-1">{value}</p>
    </div>
  )
}
