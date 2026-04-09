import { useEffect, useState } from 'react'
import Header from '../components/layout/Header'
import { listReports, getReport, chatWithReport } from '../api/reports'

interface Report {
  id: string
  simulation_type: string
  source_id: string
  title: string
  status: string
  created_at: string
  content_markdown?: string
}

export default function ReportCenter() {
  const [reports, setReports] = useState<Report[]>([])
  const [selected, setSelected] = useState<Report | null>(null)
  const [chatMsg, setChatMsg] = useState('')
  const [chatHistory, setChatHistory] = useState<Array<{ role: string; content: string }>>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    listReports().then(setReports).catch(() => {}).finally(() => setLoading(false))
  }, [])

  const selectReport = async (id: string) => {
    const detail = await getReport(id)
    setSelected(detail)
    setChatHistory([])
  }

  const sendChat = async () => {
    if (!chatMsg.trim() || !selected) return
    const msg = chatMsg
    setChatMsg('')
    setChatHistory((h) => [...h, { role: 'user', content: msg }])
    try {
      const resp = await chatWithReport(selected.id, msg)
      setChatHistory((h) => [...h, { role: 'assistant', content: resp.response }])
    } catch {
      setChatHistory((h) => [...h, { role: 'assistant', content: 'Failed to get response.' }])
    }
  }

  return (
    <>
      <Header title="Report Center" subtitle="View and chat with AI-generated marketing intelligence reports" />
      <div className="p-8 flex gap-6 overflow-hidden" style={{ height: 'calc(100vh - 100px)' }}>
        {/* Report List */}
        <div className="w-80 bg-white rounded-xl shadow-sm border border-gray-200 overflow-y-auto">
          <div className="p-4 border-b border-gray-200">
            <h2 className="font-semibold text-gray-900">Reports</h2>
          </div>
          {loading ? (
            <p className="p-4 text-gray-500">Loading...</p>
          ) : reports.length === 0 ? (
            <p className="p-4 text-gray-500 text-sm">No reports yet. Run a simulation to generate reports.</p>
          ) : (
            <div className="divide-y divide-gray-100">
              {reports.map((r) => (
                <button
                  key={r.id}
                  onClick={() => selectReport(r.id)}
                  className={`w-full text-left p-4 hover:bg-gray-50 transition-colors ${selected?.id === r.id ? 'bg-indigo-50' : ''}`}
                >
                  <p className="text-sm font-medium text-gray-900">{r.title}</p>
                  <p className="text-xs text-gray-500 mt-1">{r.simulation_type} &middot; {new Date(r.created_at).toLocaleDateString()}</p>
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Report Detail + Chat */}
        <div className="flex-1 flex flex-col gap-6">
          {selected ? (
            <>
              <div className="flex-1 bg-white rounded-xl shadow-sm border border-gray-200 p-6 overflow-y-auto">
                <h2 className="text-xl font-bold mb-4">{selected.title}</h2>
                <div className="prose prose-sm max-w-none">
                  <pre className="whitespace-pre-wrap text-sm text-gray-700">{selected.content_markdown || 'No content available.'}</pre>
                </div>
              </div>

              {/* Chat */}
              <div className="h-64 bg-white rounded-xl shadow-sm border border-gray-200 flex flex-col">
                <div className="p-3 border-b border-gray-200">
                  <h3 className="text-sm font-semibold text-gray-700">Chat with Report Agent</h3>
                </div>
                <div className="flex-1 overflow-y-auto p-3 space-y-2">
                  {chatHistory.map((msg, i) => (
                    <div key={i} className={`text-sm p-2 rounded-lg ${msg.role === 'user' ? 'bg-indigo-50 text-indigo-900 ml-12' : 'bg-gray-50 text-gray-700 mr-12'}`}>
                      {msg.content}
                    </div>
                  ))}
                </div>
                <div className="p-3 border-t border-gray-200 flex gap-2">
                  <input
                    className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm"
                    placeholder="Ask a follow-up question..."
                    value={chatMsg}
                    onChange={(e) => setChatMsg(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && sendChat()}
                  />
                  <button onClick={sendChat} className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700">Send</button>
                </div>
              </div>
            </>
          ) : (
            <div className="flex-1 flex items-center justify-center bg-white rounded-xl shadow-sm border border-gray-200">
              <p className="text-gray-400">Select a report to view</p>
            </div>
          )}
        </div>
      </div>
    </>
  )
}
