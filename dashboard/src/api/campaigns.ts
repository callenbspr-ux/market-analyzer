import api from './client'
import type { CampaignCreate, Campaign, CampaignDetail } from '../types/campaign'

export const createCampaign = (data: CampaignCreate) =>
  api.post<Campaign>('/campaigns', data).then(r => r.data)

export const listCampaigns = () =>
  api.get<Campaign[]>('/campaigns').then(r => r.data)

export const getCampaign = (id: string) =>
  api.get<CampaignDetail>(`/campaigns/${id}`).then(r => r.data)

export const getCampaignStatus = (id: string) =>
  api.get<{ id: string; status: string; progress: number; error_message: string | null }>(`/campaigns/${id}/status`).then(r => r.data)

export const getCampaignResults = (id: string) =>
  api.get(`/campaigns/${id}/results`).then(r => r.data)
