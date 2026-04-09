interface ProgressTrackerProps {
  status: string
  progress: number
  error?: string | null
}

const statusLabels: Record<string, string> = {
  created: 'Initializing...',
  building_seed: 'Building seed document...',
  generating_ontology: 'Generating ontology...',
  building_graph: 'Building knowledge graph...',
  preparing_simulation: 'Preparing simulation agents...',
  simulating: 'Running simulation...',
  interviewing_agents: 'Interviewing agents...',
  collecting_results: 'Collecting results...',
  generating_report: 'Generating report...',
  completed: 'Completed',
  failed: 'Failed',
}

export default function ProgressTracker({ status, progress, error }: ProgressTrackerProps) {
  const label = statusLabels[status] || status

  return (
    <div className="w-full">
      <div className="flex justify-between mb-2">
        <span className="text-sm font-medium text-gray-700">{label}</span>
        <span className="text-sm text-gray-500">{progress}%</span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-3">
        <div
          className={`h-3 rounded-full transition-all duration-500 ${
            status === 'failed' ? 'bg-red-500' : status === 'completed' ? 'bg-green-500' : 'bg-indigo-500'
          }`}
          style={{ width: `${progress}%` }}
        />
      </div>
      {error && (
        <p className="text-sm text-red-600 mt-2">{error}</p>
      )}
    </div>
  )
}
