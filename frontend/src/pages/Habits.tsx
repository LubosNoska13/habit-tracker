import { useEffect, useState } from 'react'
import {
  createHabit,
  deleteHabit,
  listHabits,
  updateHabit,
  type HabitInput,
} from '../api/habits'
import HabitFormModal from '../components/HabitFormModal'
import type { HabitType } from '../types'

export default function Habits() {
  const [habits, setHabits] = useState<HabitType[]>([])
  const [loading, setLoading] = useState(true)
  const [modal, setModal] = useState<'closed' | 'create' | HabitType>('closed')

  const load = () =>
    listHabits()
      .then(setHabits)
      .finally(() => setLoading(false))

  useEffect(() => {
    load()
  }, [])

  const save = async (data: HabitInput) => {
    if (modal === 'create') await createHabit(data)
    else if (modal !== 'closed') await updateHabit(modal.id, data)
    setModal('closed')
    await load()
  }

  const remove = async (habit: HabitType) => {
    if (!window.confirm(`Delete habit “${habit.name}”?`)) return
    await deleteHabit(habit.id)
    await load()
  }

  return (
    <div>
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Habits</h1>
        <button
          onClick={() => setModal('create')}
          className="min-h-[44px] rounded-lg border border-border bg-surface px-4 text-sm font-medium transition-colors hover:bg-surface-hover"
        >
          + Add Habit
        </button>
      </div>

      {loading ? (
        <p className="text-muted">Loading…</p>
      ) : habits.length === 0 ? (
        <div className="rounded-xl border border-border bg-surface p-8 text-center text-muted">
          No habits yet. Add your first one.
        </div>
      ) : (
        <ul className="space-y-2">
          {habits.map((habit) => (
            <li
              key={habit.id}
              className="flex items-center gap-4 rounded-xl border border-border bg-surface p-4 transition-colors hover:bg-surface-hover"
            >
              <span className="text-2xl">{habit.icon}</span>
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <span
                    className="h-3 w-3 shrink-0 rounded-full"
                    style={{ backgroundColor: habit.color }}
                  />
                  <span className="truncate font-medium">{habit.name}</span>
                </div>
                {habit.google_calendar_id && (
                  <p className="truncate text-xs text-muted">
                    📅 {habit.google_calendar_id}
                  </p>
                )}
              </div>
              <button
                onClick={() => setModal(habit)}
                className="min-h-[44px] rounded-lg border border-border px-3 text-sm transition-colors hover:bg-background"
              >
                Edit
              </button>
              <button
                onClick={() => remove(habit)}
                className="min-h-[44px] rounded-lg border border-border px-3 text-sm text-muted transition-colors hover:bg-background hover:text-primary"
              >
                Delete
              </button>
            </li>
          ))}
        </ul>
      )}

      {modal !== 'closed' && (
        <HabitFormModal
          habit={modal === 'create' ? null : modal}
          onSave={save}
          onClose={() => setModal('closed')}
        />
      )}
    </div>
  )
}
