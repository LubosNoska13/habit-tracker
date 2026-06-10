import HeatmapCalendar from './HeatmapCalendar'
import type { HabitStats } from '../types'

interface Props {
  stats: HabitStats
  icon: string
  loggedDates: Set<string>
  onLogToday: () => void
  logging: boolean
}

export default function HabitCard({
  stats,
  icon,
  loggedDates,
  onLogToday,
  logging,
}: Props) {
  const now = new Date()

  return (
    <div className="overflow-hidden rounded-xl border border-border bg-surface transition-colors hover:bg-surface-hover">
      <div className="h-1" style={{ backgroundColor: stats.color }} />
      <div className="p-4 sm:p-5">
        <div className="mb-4 flex items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <span className="text-2xl">{icon}</span>
            <div>
              <h2 className="font-semibold">{stats.habit_name}</h2>
              <p className="text-xs text-muted">
                {stats.month_count} this month · {stats.total_count} total
              </p>
            </div>
          </div>
          <button
            onClick={onLogToday}
            disabled={stats.today_done || logging}
            className={[
              'min-h-[44px] rounded-lg border px-4 text-sm font-medium transition-colors',
              stats.today_done
                ? 'cursor-default border-transparent text-primary'
                : 'border-border hover:bg-background',
            ].join(' ')}
            style={stats.today_done ? { backgroundColor: stats.color } : undefined}
          >
            {stats.today_done ? '✓ Done' : 'Log today'}
          </button>
        </div>

        <div className="mb-4 flex items-center gap-4 text-sm">
          <span title="Current streak">
            🔥 <span className="font-semibold">{stats.current_streak}</span>{' '}
            <span className="text-muted">day streak</span>
          </span>
          <span className="text-muted">·</span>
          <span className="text-muted">best {stats.longest_streak}</span>
        </div>

        <HeatmapCalendar
          year={now.getFullYear()}
          month={now.getMonth() + 1}
          loggedDates={loggedDates}
          color={stats.color}
        />
      </div>
    </div>
  )
}
