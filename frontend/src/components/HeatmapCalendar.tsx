import { monthGrid, toISODate, WEEKDAYS } from '../lib/dates'

interface Props {
  year: number
  month: number
  loggedDates: Set<string>
  color: string
}

export default function HeatmapCalendar({ year, month, loggedDates, color }: Props) {
  const todayISO = toISODate(new Date())

  return (
    <div className="grid grid-cols-7 gap-1">
      {WEEKDAYS.map((d) => (
        <div key={d} className="text-center text-[10px] text-muted">
          {d}
        </div>
      ))}
      {monthGrid(year, month).map((cell, i) => {
        if (!cell.date) return <div key={`pad-${i}`} />
        const iso = toISODate(cell.date)
        const logged = loggedDates.has(iso)
        const isToday = iso === todayISO
        return (
          <div
            key={iso}
            title={iso}
            className={[
              'aspect-square rounded-md',
              isToday ? 'ring-1 ring-muted' : '',
            ].join(' ')}
            style={{ backgroundColor: logged ? color : '#2a2a2a' }}
          />
        )
      })}
    </div>
  )
}
