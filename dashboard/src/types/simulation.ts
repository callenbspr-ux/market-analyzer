export interface SimulationStatus {
  id: string
  status: string
  progress: number
  error_message: string | null
}

export type SimulationType = 'campaign' | 'sentiment' | 'competitor'
