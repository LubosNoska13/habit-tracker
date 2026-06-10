import { useCallback, useEffect, useState } from 'react'
import { listHabits } from '../api/habits'
import { createLog, deleteLog, listLogs } from '../api/logs'
import LogEntry from '../components/LogEntry'
import {
  monthGrid,
  monthLabel,
  toISODate,
  toMonthParam,
  WEEKDAYS,
} from '../lib/dates'
import type { HabitLog, HabitType } from '../types'

export default function Logs() {
  const now = new Date()
  const [habits, setHabits] = useState<HabitType[]>([])
  const [habitId, setHabitId] = useState<number | null>(null)
  const [year, setYear] = useState(now.getFullYear())
  const [month, setMonth] = useState(now.getMonth() + 1)
  const [logs, setLogs] = useState<HabitLog[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    listHabits().then((list) => {
      setHabits(list)
      if (list.length > 0) setHabitId((id) => id ?? list[0].id)
      else setLoading(false)
    })
  }, [])

  const load = useCallback(async () => {
    if (habitId === null) return
    setLogs(await listLogs(habitId, toMonthParam(year, month)))
    setLoading(false)
  }, [habitId, year, month])

  useEffect(() => {
    load()
  }, [load])

  const habit = habits.find((h) => h.id === habitId)
  const color = habit?.color ?? '#22c55e'
  const logsByDate = new Map(logs.map((l) => [l.date, l]))
  const todayISO = toISODate(new Date())

  const prevMonth = () => {
    if (month === 1) {
      setMonth(12)
      setYear((y) => y - 1)
    } else setMonth((m) => m - 1)
  }
  const nextMonth = () => {
    if (month === 12) {
      setMonth(1)
      setYear((y) => y + 1)
    } else setMonth((m) => m + 1)
  }

  const onCellClick = async (iso: string) => {
    if (habitId === null || iso > todayISO) return
    const existing = logsByDate.get(iso)
    if (!existing) {
      await createLog(habitId, iso)
    } else if (existing.source === 'manual') {
      if (!window.confirm(`Delete log for ${iso}?`)) return
      await deleteLog(existing.id)
    } else {
      return // Google Calendar logs are read-only
    }
    await load()
  }

  return (
    <div>
      <h1 className="mb-6 text-2xl font-semibold">Logs</h1>

      {habits.length === 0 && !loading ? (
        <div className="rounded-xl border border-border bg-surface p-8 text-center text-muted">
          Create a habit first to start logging.
        </div>
      ) : (
        <>
          <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <select
              value={habitId ?? ''}
              onChange={(e) => setHabitId(Number(e.target.value))}
              className="min-h-[44px] rounded-lg border border-border bg-surface px-3 text-sm outline-none focus:border-muted"
            >
              {habits.map((h) => (
                <option key={h.id} value={h.id}>
                  {h.icon} {h.name}
                </option>
              ))}
            </select>

            <div className="flex items-center justify-between gap-2 sm:justify-end">
              <button
                onClick={prevMonth}
                aria-label="Previous month"
                className="min-h-[44px] min-w-[44px] rounded-lg border border-border transition-colors hover:bg-surface-hover"
              >
                ←
              </button>
              <span className="w-40 text-center text-sm font-medium">
                {monthLabel(year, month)}
              </span>
              <button
                onClick={nextMonth}
                aria-label="Next month"
                className="min-h-[44px] min-w-[44px] rounded-lg border border-border transition-colors hover:bg-surface-hover"
              >
                →
              </button>
            </div>
          </div>

          <div className="mb-2 rounded-xl border border-border bg-surface p-4">
            <div className="grid grid-cols-7 gap-1.5">
              {WEEKDAYS.map((d) => (
                <div key={d} className="text-center text-xs text-muted">
                  {d}
                </div>
              ))}
              {monthGrid(year, month).map((cell, i) => {
                if (!cell.date) return <div key={`pad-${i}`} />
                const iso = toISODate(cell.date)
                const log = logsByDate.get(iso)
                const future = iso > todayISO
                const gcal = log?.source === 'google_calendar'
                return (
                  <button
                    key={iso}
                    onClick={() => onCellClick(iso)}
                    disabled={future || gcal}
                    title={
                      gcal
                        ? `${iso} — from Google Calendar (read-only)`
                        : log
                          ? `${iso} — click to delete`
                          : future
                            ? iso
                            : `${iso} — click to log`
                    }
                    className={[
                      'relative flex aspect-square min-h-[44px] items-center justify-center rounded-lg border text-sm transition-colors',
                      iso === todayISO ? 'border-muted' : 'border-transparent',
                      future
                        ? 'cursor-default text-muted/50'
                        : log
                          ? 'font-semibold text-background'
                          : 'bg-[#2a2a2a] hover:bg-surface-hover',
                    ].join(' ')}
                    style={log ? { backgroundColor: color } : undefined}
                  >
                    {cell.date.getDate()}
                    {gcal && (
                      <span className="absolute bottom-0.5 right-1 text-[10px]">📅</span>
                    )}
                  </button>
                )
              })}
            </div>
          </div>
          <p className="mb-6 text-xs text-muted">
            Click a day to add a manual log. Click a logged day to remove it —
            calendar-synced days are read-only.
          </p>

          {loading ? (
            <p className="text-muted">Loading…</p>
          ) : logs.length === 0 ? (
            <p className="text-sm text-muted">No logs this month.</p>
          ) : (
            <ul className="space-y-2">
              {logs.map((log) => (
                <LogEntry
                  key={log.id}
                  log={log}
                  color={color}
                  onDelete={async () => {
                    if (!window.confirm(`Delete log for ${log.date}?`)) return
                    await deleteLog(log.id)
                    await load()
                  }}
                />
              ))}
            </ul>
          )}
        </>
      )}
    </div>
  )
}
