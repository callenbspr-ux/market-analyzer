import { useState, useEffect, useRef, useCallback } from 'react'
import type { SimulationStatus } from '../types/simulation'

type StatusFetcher = (id: string) => Promise<SimulationStatus>

export function useSimulationPolling(
  id: string | null,
  fetchStatus: StatusFetcher,
  intervalMs = 2000,
) {
  const [status, setStatus] = useState<SimulationStatus | null>(null)
  const [isPolling, setIsPolling] = useState(false)
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null)

  const stopPolling = useCallback(() => {
    if (timerRef.current) {
      clearInterval(timerRef.current)
      timerRef.current = null
    }
    setIsPolling(false)
  }, [])

  const startPolling = useCallback(() => {
    if (!id) return
    setIsPolling(true)

    const poll = async () => {
      try {
        const data = await fetchStatus(id)
        setStatus(data)
        if (['completed', 'failed'].includes(data.status)) {
          stopPolling()
        }
      } catch {
        // Keep polling on transient errors
      }
    }

    poll() // Immediate first poll
    timerRef.current = setInterval(poll, intervalMs)
  }, [id, fetchStatus, intervalMs, stopPolling])

  useEffect(() => {
    return () => {
      if (timerRef.current) clearInterval(timerRef.current)
    }
  }, [])

  return { status, isPolling, startPolling, stopPolling }
}
