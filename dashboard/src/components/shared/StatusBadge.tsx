interface StatusBadgeProps {
  status: string
}

const colors: Record<string, string> = {
  completed: 'bg-green-100 text-green-800',
  failed: 'bg-red-100 text-red-800',
  created: 'bg-gray-100 text-gray-800',
}

export default function StatusBadge({ status }: StatusBadgeProps) {
  const colorClass = colors[status] || 'bg-indigo-100 text-indigo-800'
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${colorClass}`}>
      {status === 'completed' ? 'Completed' : status === 'failed' ? 'Failed' : 'Running'}
    </span>
  )
}
