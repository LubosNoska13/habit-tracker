export interface HabitType {
  id: number
  name: string
  color: string
  icon: string
  google_calendar_id: string | null
  created_at: string
  is_active: boolean
}

export type LogSource = 'manual' | 'google_calendar'

export interface HabitLog {
  id: number
  habit_type: number
  date: string
  note: string
  source: LogSource
  google_event_id: string | null
  created_at: string
}

export interface HabitStats {
  habit_id: number
  habit_name: string
  color: string
  current_streak: number
  longest_streak: number
  month_count: number
  total_count: number
  today_done: boolean
}

export interface User {
  email: string
  name: string
}
