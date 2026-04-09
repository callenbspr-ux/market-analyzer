import { Routes, Route } from 'react-router-dom'
import MainLayout from './components/layout/MainLayout'
import DashboardHome from './pages/DashboardHome'
import CampaignSimulator from './pages/CampaignSimulator'
import SentimentAnalyzer from './pages/SentimentAnalyzer'
import CompetitorWarRoom from './pages/CompetitorWarRoom'
import ReportCenter from './pages/ReportCenter'
import Settings from './pages/Settings'

export default function App() {
  return (
    <Routes>
      <Route element={<MainLayout />}>
        <Route index element={<DashboardHome />} />
        <Route path="/campaigns" element={<CampaignSimulator />} />
        <Route path="/campaigns/:id" element={<CampaignSimulator />} />
        <Route path="/sentiment" element={<SentimentAnalyzer />} />
        <Route path="/sentiment/:id" element={<SentimentAnalyzer />} />
        <Route path="/competitors" element={<CompetitorWarRoom />} />
        <Route path="/competitors/:id" element={<CompetitorWarRoom />} />
        <Route path="/reports" element={<ReportCenter />} />
        <Route path="/settings" element={<Settings />} />
      </Route>
    </Routes>
  )
}
