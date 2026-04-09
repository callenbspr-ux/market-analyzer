import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import Header from '../components/layout/Header'
import StatusBadge from '../components/shared/StatusBadge'
import { listCampaigns } from '../api/campaigns'
import { listSentimentAnalyses } from '../api/sentiment'
import { listCompetitorAnalyses } from '../api/competitors'

interface RecentItem {
  id: string
  name: string
  type: string
  status: string
  created_at: string
  link: string
}

export default function DashboardHome() {
  const [recent, setRecent] = useState<RecentItem[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    async function load() {
      try {
        const [campaigns, sentiments, competitors] = await Promise.allSettled([
          listCampaigns(),
          listSentimentAnalyses(),
          listCompetitorAnalyses(),
        ])

        const items: RecentItem[] = []
        if (campaigns.status === 'fulfilled') {
          (campaigns.value as unknown as Array<Record<string, string>>).forEach((c) =>
            items.push({ id: c.id, name: c.name, type: 'Campaign', status: c.status, created_at: c.created_at, link: `/campaigns/${c.id}` })
          )
        }
        if (sentiments.status === 'fulfilled') {
          (sentiments.value as unknown as Array<Record<string, string>>).forEach((s) =>
            items.push({ id: s.id, name: s.name, type: 'Sentiment', status: s.status, created_at: s.created_at, link: `/sentiment/${s.id}` })
          )
        }
        if (competitors.status === 'fulfilled') {
          (competitors.value as unknown as Array<Record<string, string>>).forEach((c) =>
            items.push({ id: c.id, name: c.name, type: 'Competitor', status: c.status, created_at: c.created_at, link: `/competitors/${c.id}` })
          )
        }

        items.sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
        setRecent(items.slice(0, 10))
      } catch {
        // API not available yet
      }
      setLoading(false)
    }
    load()
  }, [])

  const cards = [
    { title: 'Campaign Simulator', desc: 'Test marketing campaigns with AI-simulated consumer reactions', link: '/campaigns', color: 'bg-indigo-500' },
    { title: 'Sentiment Analyzer', desc: 'Predict how consumers feel about your brand or product', link: '/sentiment', color: 'bg-emerald-500' },
    { title: 'Competitor War Room', desc: 'Simulate competitive dynamics and find optimal strategies', link: '/competitors', color: 'bg-amber-500' },
    { title: 'Report Center', desc: 'View and chat with AI-generated marketing intelligence reports', link: '/reports', color: 'bg-purple-500' },
  ]

  return (
    <>
      <Header title="Dashboard" subtitle="Marketing Intelligence powered by MiroFish Multi-Agent Simulation" />
      <div className="p-8 space-y-8 overflow-y-auto">
        {/* Feature Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-6">
          {cards.map((card) => (
            <Link
              key={card.link}
              to={card.link}
              className="block p-6 bg-white rounded-xl shadow-sm border border-gray-200 hover:shadow-md transition-shadow"
            >
              <div className={`w-10 h-10 rounded-lg ${card.color} mb-4`} />
              <h3 className="font-semibold text-gray-900">{card.title}</h3>
              <p className="text-sm text-gray-500 mt-1">{card.desc}</p>
            </Link>
          ))}
        </div>

        {/* Recent Activity */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Simulations</h2>
          {loading ? (
            <p className="text-gray-500">Loading...</p>
          ) : recent.length === 0 ? (
            <p className="text-gray-500">No simulations yet. Start by creating a campaign, sentiment analysis, or competitor analysis.</p>
          ) : (
            <div className="space-y-3">
              {recent.map((item) => (
                <Link
                  key={item.id}
                  to={item.link}
                  className="flex items-center justify-between p-3 rounded-lg hover:bg-gray-50 transition-colors"
                >
                  <div>
                    <span className="font-medium text-gray-900">{item.name}</span>
                    <span className="text-xs text-gray-400 ml-2">{item.type}</span>
                  </div>
                  <StatusBadge status={item.status} />
                </Link>
              ))}
            </div>
          )}
        </div>
      </div>
    </>
  )
}
