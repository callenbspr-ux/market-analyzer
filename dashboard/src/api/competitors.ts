import api from './client'

export const createCompetitorAnalysis = (data: Record<string, unknown>) =>
  api.post('/competitors', data).then(r => r.data)

export const listCompetitorAnalyses = () =>
  api.get('/competitors').then(r => r.data)

export const getCompetitorAnalysis = (id: string) =>
  api.get(`/competitors/${id}`).then(r => r.data)

export const getCompetitorStatus = (id: string) =>
  api.get(`/competitors/${id}/status`).then(r => r.data)

export const getCompetitorResults = (id: string) =>
  api.get(`/competitors/${id}/results`).then(r => r.data)
