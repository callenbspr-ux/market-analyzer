import { useState } from 'react'
import type { CampaignCreate } from '../../types/campaign'

interface Props {
  onSubmit: (data: CampaignCreate) => void
}

export default function CampaignForm({ onSubmit }: Props) {
  const [form, setForm] = useState<CampaignCreate>({
    name: '',
    product_name: '',
    company_name: '',
    product_category: '',
    campaign_type: 'social_media',
    campaign_description: '',
    target_audience: '',
    key_messages: [''],
    channels: ['Twitter', 'Reddit'],
    budget_tier: 'medium',
    audience_type: 'general',
    market_context: '',
    max_rounds: 10,
  })

  const update = (field: string, value: unknown) =>
    setForm((prev) => ({ ...prev, [field]: value }))

  const updateMessage = (index: number, value: string) => {
    const msgs = [...(form.key_messages || [''])]
    msgs[index] = value
    update('key_messages', msgs)
  }

  const addMessage = () => update('key_messages', [...(form.key_messages || []), ''])
  const removeMessage = (i: number) => {
    const msgs = (form.key_messages || []).filter((_, idx) => idx !== i)
    update('key_messages', msgs.length ? msgs : [''])
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onSubmit({
      ...form,
      key_messages: (form.key_messages || []).filter(Boolean),
    })
  }

  return (
    <form onSubmit={handleSubmit} className="max-w-3xl space-y-6">
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 space-y-4">
        <h2 className="text-lg font-semibold">Campaign Details</h2>

        <div className="grid grid-cols-2 gap-4">
          <Input label="Campaign Name" value={form.name} onChange={(v) => update('name', v)} required />
          <Input label="Product Name" value={form.product_name} onChange={(v) => update('product_name', v)} required />
          <Input label="Company Name" value={form.company_name} onChange={(v) => update('company_name', v)} required />
          <Input label="Product Category" value={form.product_category || ''} onChange={(v) => update('product_category', v)} />
        </div>

        <Select
          label="Campaign Type"
          value={form.campaign_type || 'social_media'}
          options={['social_media', 'product_launch', 'rebrand', 'promotion', 'influencer']}
          onChange={(v) => update('campaign_type', v)}
        />

        <Textarea label="Campaign Description" value={form.campaign_description || ''} onChange={(v) => update('campaign_description', v)} />
        <Input label="Target Audience" value={form.target_audience || ''} onChange={(v) => update('target_audience', v)} />
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 space-y-4">
        <h2 className="text-lg font-semibold">Key Messages</h2>
        {(form.key_messages || ['']).map((msg, i) => (
          <div key={i} className="flex gap-2">
            <input
              className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm"
              value={msg}
              onChange={(e) => updateMessage(i, e.target.value)}
              placeholder={`Message ${i + 1}`}
            />
            {(form.key_messages || []).length > 1 && (
              <button type="button" onClick={() => removeMessage(i)} className="text-red-500 text-sm px-2">Remove</button>
            )}
          </div>
        ))}
        <button type="button" onClick={addMessage} className="text-indigo-600 text-sm font-medium">+ Add Message</button>
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 space-y-4">
        <h2 className="text-lg font-semibold">Simulation Settings</h2>
        <div className="grid grid-cols-3 gap-4">
          <Select label="Budget Tier" value={form.budget_tier || 'medium'} options={['low', 'medium', 'high']} onChange={(v) => update('budget_tier', v)} />
          <Select label="Audience Type" value={form.audience_type || 'general'} options={['general', 'consumer', 'b2b', 'social_media', 'premium', 'budget']} onChange={(v) => update('audience_type', v)} />
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Simulation Rounds</label>
            <input
              type="number"
              min={2}
              max={30}
              value={form.max_rounds || 10}
              onChange={(e) => update('max_rounds', parseInt(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
            />
          </div>
        </div>
        <Textarea label="Market Context (optional)" value={form.market_context || ''} onChange={(v) => update('market_context', v)} />
      </div>

      <button
        type="submit"
        className="w-full py-3 bg-indigo-600 text-white rounded-xl font-semibold hover:bg-indigo-700 transition-colors"
      >
        Launch Campaign Simulation
      </button>
    </form>
  )
}

function Input({ label, value, onChange, required }: { label: string; value: string; onChange: (v: string) => void; required?: boolean }) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
      <input
        className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        required={required}
      />
    </div>
  )
}

function Textarea({ label, value, onChange }: { label: string; value: string; onChange: (v: string) => void }) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
      <textarea
        className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
        rows={3}
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
    </div>
  )
}

function Select({ label, value, options, onChange }: { label: string; value: string; options: string[]; onChange: (v: string) => void }) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
      <select
        className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      >
        {options.map((o) => <option key={o} value={o}>{o.replace(/_/g, ' ')}</option>)}
      </select>
    </div>
  )
}
