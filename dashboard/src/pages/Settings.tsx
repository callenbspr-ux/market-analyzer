import { useState, useEffect } from 'react'
import Header from '../components/layout/Header'
import api from '../api/client'

export default function Settings() {
  const [health, setHealth] = useState<Record<string, string> | null>(null)

  useEffect(() => {
    api.get('/health').then(r => setHealth(r.data)).catch(() => setHealth({ status: 'error', middleware: 'unreachable', mirofish: 'unknown' }))
  }, [])

  return (
    <>
      <Header title="Settings" subtitle="System configuration and health" />
      <div className="p-8 space-y-6">
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-semibold mb-4">System Health</h2>
          {health ? (
            <div className="space-y-3">
              <HealthRow label="Middleware" status={health.middleware === 'ok' ? 'healthy' : 'error'} />
              <HealthRow label="MiroFish" status={health.mirofish === 'connected' ? 'healthy' : 'error'} />
              <HealthRow label="Overall" status={health.status === 'healthy' ? 'healthy' : 'degraded'} />
            </div>
          ) : (
            <p className="text-gray-500">Checking...</p>
          )}
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-semibold mb-4">Configuration</h2>
          <p className="text-sm text-gray-500">
            Configure your environment variables in the <code className="bg-gray-100 px-1 rounded">.env</code> file.
            Requires: LLM API key, Zep Cloud API key.
          </p>
          <div className="mt-4">
            <p className="text-sm text-gray-500">API Base URL: <code className="bg-gray-100 px-1 rounded">{api.defaults.baseURL}</code></p>
          </div>
        </div>
      </div>
    </>
  )
}

function HealthRow({ label, status }: { label: string; status: string }) {
  return (
    <div className="flex items-center justify-between py-2">
      <span className="text-sm font-medium text-gray-700">{label}</span>
      <span className={`inline-flex items-center gap-1.5 text-sm font-medium ${status === 'healthy' ? 'text-green-600' : 'text-red-600'}`}>
        <span className={`w-2 h-2 rounded-full ${status === 'healthy' ? 'bg-green-500' : 'bg-red-500'}`} />
        {status}
      </span>
    </div>
  )
}
