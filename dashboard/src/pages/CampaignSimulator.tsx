import { useState, useCallback } from 'react'
import Header from '../components/layout/Header'
import CampaignForm from '../components/campaigns/CampaignForm'
import SimulationProgress from '../components/campaigns/SimulationProgress'
import CampaignResults from '../components/campaigns/CampaignResults'
import { createCampaign, getCampaignStatus, getCampaign } from '../api/campaigns'
import { useSimulationPolling } from '../hooks/useSimulationPolling'
import type { CampaignCreate, CampaignDetail } from '../types/campaign'

export default function CampaignSimulator() {
  const [phase, setPhase] = useState<'form' | 'running' | 'results'>('form')
  const [campaignId, setCampaignId] = useState<string | null>(null)
  const [detail, setDetail] = useState<CampaignDetail | null>(null)

  const fetchStatus = useCallback((id: string) => getCampaignStatus(id), [])
  const { status, startPolling } = useSimulationPolling(campaignId, fetchStatus)

  const handleSubmit = async (data: CampaignCreate) => {
    const campaign = await createCampaign(data)
    setCampaignId(campaign.id)
    setPhase('running')
    startPolling()
  }

  // Watch for completion
  if (status?.status === 'completed' && phase === 'running') {
    getCampaign(campaignId!).then((d) => {
      setDetail(d)
      setPhase('results')
    })
  }

  return (
    <>
      <Header
        title="Campaign Simulator"
        subtitle="Test marketing campaigns with AI-simulated consumer reactions"
      />
      <div className="p-8 overflow-y-auto">
        {phase === 'form' && <CampaignForm onSubmit={handleSubmit} />}
        {phase === 'running' && status && (
          <SimulationProgress
            status={status.status}
            progress={status.progress}
            error={status.error_message}
          />
        )}
        {phase === 'results' && detail?.results && (
          <CampaignResults results={detail.results} />
        )}

        {(status?.status === 'failed') && (
          <div className="mt-6">
            <button
              onClick={() => { setPhase('form'); setCampaignId(null) }}
              className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
            >
              Try Again
            </button>
          </div>
        )}

        {phase === 'results' && (
          <div className="mt-6">
            <button
              onClick={() => { setPhase('form'); setCampaignId(null); setDetail(null) }}
              className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
            >
              New Campaign
            </button>
          </div>
        )}
      </div>
    </>
  )
}
