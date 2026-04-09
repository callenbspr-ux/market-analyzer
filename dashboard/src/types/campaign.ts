export interface CampaignCreate {
  name: string
  product_name: string
  company_name: string
  product_category?: string
  campaign_type?: string
  campaign_description?: string
  target_audience?: string
  key_messages?: string[]
  channels?: string[]
  budget_tier?: string
  audience_type?: string
  market_context?: string
  max_rounds?: number
}

export interface Campaign {
  id: string
  name: string
  product_name: string
  company_name: string
  campaign_type: string
  status: string
  progress: number
  error_message: string | null
  created_at: string
  updated_at: string
}

export interface CampaignDetail extends Campaign {
  product_category: string
  campaign_description: string
  target_audience: string
  key_messages: string[]
  channels: string[]
  budget_tier: string
  audience_type: string
  market_context: string
  mirofish_project_id: string | null
  mirofish_simulation_id: string | null
  mirofish_report_id: string | null
  results: CampaignResults | null
}

export interface CampaignResults {
  metrics: {
    total_posts: number
    total_actions: number
    unique_agents_engaged: number
    engagement_rate: number
    sentiment: { positive: number; negative: number; neutral: number }
    action_breakdown: Record<string, number>
    virality_score: number
    rounds_completed: number
  }
  posts_count: number
  sample_posts: Array<Record<string, unknown>>
  agent_stats: Record<string, unknown>
  timeline: Array<Record<string, unknown>>
  report: string
  report_sections: Array<Record<string, unknown>>
}
