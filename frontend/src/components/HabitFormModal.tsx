import { useEffect, useState } from 'react'
import type { HabitInput } from '../api/habits'
import type { HabitType } from '../types'

export const PRESET_COLORS = [
  '#ef4444',
  '#f97316',
  '#eab308',
  '#22c55e',
  '#06b6d4',
  '#3b82f6',
  '#8b5cf6',
  '#ec4899',
]

export const PRESET_ICONS = ['💪', '🏃', '📖', '🧘', '💧', '🛌', '🥗', '✍️', '🎯', '🎸', '🧹', '💊']

interface Props {
  habit: HabitType | null
  onSave: (data: HabitInput) => Promise<void>
  onClose: () => void
}

export default function HabitFormModal({ habit, onSave, onClose }: Props) {
  const [name, setName] = useState(habit?.name ?? '')
  const [color, setColor] = useState(habit?.color ?? PRESET_COLORS[3])
  const [icon, setIcon] = useState(habit?.icon ?? PRESET_ICONS[0])
  const [calendarId, setCalendarId] = useState(habit?.google_calendar_id ?? '')
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [onClose])

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!name.trim()) return
    setSaving(true)
    try {
      await onSave({
        name: name.trim(),
        color,
        icon,
        google_calendar_id: calendarId.trim() || null,
      })
    } finally {
      setSaving(false)
    }
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-end justify-center bg-black/60 sm:items-center"
      onClick={onClose}
    >
      <form
        onSubmit={submit}
        onClick={(e) => e.stopPropagation()}
        className="w-full max-w-md rounded-t-xl border border-border bg-surface p-6 sm:rounded-xl"
      >
        <h2 className="mb-5 text-lg font-semibold">
          {habit ? 'Edit habit' : 'Add habit'}
        </h2>

        <label className="mb-1 block text-sm text-muted" htmlFor="habit-name">
          Name
        </label>
        <input
          id="habit-name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="e.g. Morning run"
          autoFocus
          className="mb-4 w-full rounded-lg border border-border bg-background px-3 py-2 min-h-[44px] outline-none focus:border-muted"
        />

        <span className="mb-1 block text-sm text-muted">Color</span>
        <div className="mb-4 flex flex-wrap gap-2">
          {PRESET_COLORS.map((c) => (
            <button
              key={c}
              type="button"
              onClick={() => setColor(c)}
              aria-label={`Color ${c}`}
              className={[
                'h-9 w-9 rounded-lg transition-transform',
                color === c ? 'scale-110 ring-2 ring-primary' : '',
              ].join(' ')}
              style={{ backgroundColor: c }}
            />
          ))}
        </div>

        <span className="mb-1 block text-sm text-muted">Icon</span>
        <div className="mb-4 flex flex-wrap gap-2">
          {PRESET_ICONS.map((i) => (
            <button
              key={i}
              type="button"
              onClick={() => setIcon(i)}
              className={[
                'flex h-10 w-10 items-center justify-center rounded-lg border text-xl',
                icon === i
                  ? 'border-primary bg-surface-hover'
                  : 'border-border hover:bg-surface-hover',
              ].join(' ')}
            >
              {i}
            </button>
          ))}
        </div>

        <label className="mb-1 block text-sm text-muted" htmlFor="habit-cal">
          Google Calendar ID <span className="opacity-60">(optional)</span>
        </label>
        <input
          id="habit-cal"
          value={calendarId}
          onChange={(e) => setCalendarId(e.target.value)}
          placeholder="abc123@group.calendar.google.com"
          className="mb-6 w-full rounded-lg border border-border bg-background px-3 py-2 min-h-[44px] outline-none focus:border-muted"
        />

        <div className="flex justify-end gap-2">
          <button
            type="button"
            onClick={onClose}
            className="min-h-[44px] rounded-lg border border-border px-4 text-sm transition-colors hover:bg-surface-hover"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={saving || !name.trim()}
            className="min-h-[44px] rounded-lg px-4 text-sm font-medium text-background disabled:opacity-50"
            style={{ backgroundColor: color }}
          >
            {saving ? 'Saving…' : 'Save'}
          </button>
        </div>
      </form>
    </div>
  )
}
