import type { HabitLog } from '../types'

interface Props {
  log: HabitLog
  color: string
  onDelete: () => void
}

export default function LogEntry({ log, color, onDelete }: Props) {
  const isManual = log.source === 'manual'

  return (
    <li className="flex items-center gap-3 rounded-xl border border-border bg-surface px-4 py-3">
      <span className="h-2.5 w-2.5 shrink-0 rounded-full" style={{ backgroundColor: color }} />
      <div className="min-w-0 flex-1">
        <span className="font-medium">
          {new Date(`${log.date}T00:00:00`).toLocaleDateString(undefined, {
            weekday: 'short',
            day: 'numeric',
            month: 'short',
            year: 'numeric',
          })}
        </span>
        {log.note && <p className="truncate text-sm text-muted">{log.note}</p>}
      </div>
      <span
        className={[
          'shrink-0 rounded-lg border px-2 py-1 text-xs',
          isManual ? 'border-border text-muted' : 'border-border text-primary',
        ].join(' ')}
      >
        {isManual ? 'manual' : '📅 calendar'}
      </span>
      {isManual && (
        <button
          onClick={onDelete}
          aria-label="Delete log"
          className="min-h-[44px] shrink-0 rounded-lg border border-border px-3 text-sm text-muted transition-colors hover:bg-surface-hover hover:text-primary"
        >
          ✕
        </button>
      )}
    </li>
  )
}
