import ProgressTracker from '../shared/ProgressTracker'

interface Props {
  status: string
  progress: number
  error?: string | null
}

export default function SimulationProgress({ status, progress, error }: Props) {
  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-8">
        <h2 className="text-lg font-semibold text-gray-900 mb-6">Simulation in Progress</h2>
        <ProgressTracker status={status} progress={progress} error={error} />
        <p className="text-sm text-gray-500 mt-6">
          MiroFish is simulating thousands of consumer agents reacting to your campaign.
          This typically takes 2-5 minutes depending on simulation complexity.
        </p>
      </div>
    </div>
  )
}
