export interface MonthCell {
  date: Date | null
}

/** Monday-first calendar grid for a month; null cells pad the first week. */
export function monthGrid(year: number, month: number): MonthCell[] {
  const first = new Date(year, month - 1, 1)
  const daysInMonth = new Date(year, month, 0).getDate()
  const mondayOffset = (first.getDay() + 6) % 7

  const cells: MonthCell[] = []
  for (let i = 0; i < mondayOffset; i++) cells.push({ date: null })
  for (let day = 1; day <= daysInMonth; day++) {
    cells.push({ date: new Date(year, month - 1, day) })
  }
  return cells
}

/** Local-timezone YYYY-MM-DD (dates are displayed in the user's timezone). */
export function toISODate(d: Date): string {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

export function toMonthParam(year: number, month: number): string {
  return `${year}-${String(month).padStart(2, '0')}`
}

export function monthLabel(year: number, month: number): string {
  return new Date(year, month - 1, 1).toLocaleDateString(undefined, {
    month: 'long',
    year: 'numeric',
  })
}

export const WEEKDAYS = ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su']
