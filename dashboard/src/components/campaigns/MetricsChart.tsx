import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'

interface Props {
  metrics: {
    sentiment: { positive: number; negative: number; neutral: number }
    action_breakdown: Record<string, number>
    total_posts: number
    total_actions: number
    virality_score: number
    rounds_completed: number
  }
}

const SENTIMENT_COLORS = ['#10b981', '#ef4444', '#6b7280']

export default function MetricsChart({ metrics }: Props) {
  const sentimentData = [
    { name: 'Positive', value: metrics.sentiment.positive },
    { name: 'Negative', value: metrics.sentiment.negative },
    { name: 'Neutral', value: metrics.sentiment.neutral },
  ]

  const actionData = Object.entries(metrics.action_breakdown).map(([name, value]) => ({
    name: name.replace(/_/g, ' '),
    count: value,
  }))

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
      {/* Sentiment Pie */}
      <div>
        <h3 className="text-sm font-semibold text-gray-700 mb-4">Sentiment Distribution</h3>
        <ResponsiveContainer width="100%" height={250}>
          <PieChart>
            <Pie data={sentimentData} cx="50%" cy="50%" innerRadius={60} outerRadius={90} dataKey="value" label={({ name, value }) => `${name}: ${value}%`}>
              {sentimentData.map((_, i) => (
                <Cell key={i} fill={SENTIMENT_COLORS[i]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      </div>

      {/* Action Breakdown Bar */}
      <div>
        <h3 className="text-sm font-semibold text-gray-700 mb-4">Action Breakdown</h3>
        {actionData.length > 0 ? (
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={actionData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#6366f1" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <p className="text-gray-500 text-sm">No action data available.</p>
        )}
      </div>
    </div>
  )
}
