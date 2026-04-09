import api from './client'

export const createSentimentAnalysis = (data: Record<string, unknown>) =>
  api.post('/sentiment', data).then(r => r.data)

export const listSentimentAnalyses = () =>
  api.get('/sentiment').then(r => r.data)

export const getSentimentAnalysis = (id: string) =>
  api.get(`/sentiment/${id}`).then(r => r.data)

export const getSentimentStatus = (id: string) =>
  api.get(`/sentiment/${id}/status`).then(r => r.data)

export const getSentimentResults = (id: string) =>
  api.get(`/sentiment/${id}/results`).then(r => r.data)
