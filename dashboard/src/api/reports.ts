import api from './client'

export const listReports = () =>
  api.get('/reports').then(r => r.data)

export const getReport = (id: string) =>
  api.get(`/reports/${id}`).then(r => r.data)

export const chatWithReport = (reportId: string, message: string) =>
  api.post(`/reports/${reportId}/chat`, { message }).then(r => r.data)
