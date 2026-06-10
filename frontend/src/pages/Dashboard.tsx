import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { listHabits } from '../api/habits'
import { createLog, listLogs } from '../api/logs'
import { getStatsSummary } from '../api/stats'
import HabitCard from '../components/HabitCard'
import { toISODate, toMonthParam } from '../lib/dates'
import type { HabitStats, HabitType } from '../types'

export default function Dashboard() {
  const [stats, setStats] = useState<HabitStats[]>([])
  const [habits, setHabits] = useState<HabitType[]>([])
  const [logged, setLogged] = useState<Record<number, Set<string>>>({})
  const [loading, setLoading] = useState(true)
  const [loggingId, setLoggingId] = useState<number | null>(null)

  const load = useCallback(async () => {
    const now = new Date()
    const month = toMonthParam(now.getFullYear(), now.getMonth() + 1)
    const [summary, habitList] = await Promise.all([
      getStatsSummary(),
      listHabits(),
    ])
    const logsPerHabit = await Promise.all(
      summary.map((s) => listLogs(s.habit_id, month)),
    )
    const byHabit: Record<number, Set<string>> = {}
    summary.forEach((s, i) => {
      byHabit[s.habit_id] = new Set(logsPerHabit[i].map((l) => l.date))
    })
    setStats(summary)
    setHabits(habitList)
    setLogged(byHabit)
    setLoading(false)
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const logToday = async (habitId: number) => {
    setLoggingId(habitId)
    try {
      await createLog(habitId, toISODate(new Date()))
      await load()
    } finally {
      setLoggingId(null)
    }
  }

  if (loading) return <p className="text-muted">Loading…</p>

  return (
    <div>
      <h1 className="mb-6 text-2xl font-semibold">Dashboard</h1>
      {stats.length === 0 ? (
        <div className="rounded-xl border border-border bg-surface p-8 text-center text-muted">
          No habits yet.{' '}
          <Link to="/habits" className="text-primary underline">
            Create your first habit
          </Link>
          .
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {stats.map((s) => (
            <HabitCard
              key={s.habit_id}
              stats={s}
              icon={habits.find((h) => h.id === s.habit_id)?.icon ?? '✅'}
              loggedDates={logged[s.habit_id] ?? new Set()}
              onLogToday={() => logToday(s.habit_id)}
              logging={loggingId === s.habit_id}
            />
          ))}
        </div>
      )}
    </div>
  )
}
