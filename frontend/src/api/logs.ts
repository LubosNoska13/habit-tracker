import { api } from './client'
import type { HabitLog } from '../types'

export const listLogs = (habitId: number, month: string) =>
  api
    .get<HabitLog[]>('/logs/', { params: { habit: habitId, month } })
    .then((r) => r.data)

export const createLog = (habitId: number, date: string, note = '') =>
  api
    .post<HabitLog>('/logs/', { habit_type: habitId, date, note })
    .then((r) => r.data)

export const deleteLog = (id: number) => api.delete(`/logs/${id}/`)
