import { api } from './client'
import type { HabitStats } from '../types'

export const getStatsSummary = () =>
  api.get<HabitStats[]>('/stats/summary/').then((r) => r.data)
