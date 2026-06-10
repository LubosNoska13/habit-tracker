import { api } from './client'
import type { HabitType } from '../types'

export interface HabitInput {
  name: string
  color: string
  icon: string
  google_calendar_id: string | null
}

export const listHabits = () => api.get<HabitType[]>('/habits/').then((r) => r.data)

export const createHabit = (data: HabitInput) =>
  api.post<HabitType>('/habits/', data).then((r) => r.data)

export const updateHabit = (id: number, data: Partial<HabitInput>) =>
  api.patch<HabitType>(`/habits/${id}/`, data).then((r) => r.data)

export const deleteHabit = (id: number) => api.delete(`/habits/${id}/`)
