import { describe, expect, it } from 'vitest'
import { monthGrid, toISODate, toMonthParam } from './dates'

describe('monthGrid', () => {
  it('pads June 2026 to start on Monday', () => {
    // 2026-06-01 is a Monday: no padding, 30 day cells
    const cells = monthGrid(2026, 6)
    expect(cells).toHaveLength(30)
    expect(cells[0].date?.getDate()).toBe(1)
  })

  it('pads months that start mid-week', () => {
    // 2026-05-01 is a Friday: 4 leading nulls + 31 days
    const cells = monthGrid(2026, 5)
    expect(cells).toHaveLength(35)
    expect(cells.slice(0, 4).every((c) => c.date === null)).toBe(true)
    expect(cells[4].date?.getDate()).toBe(1)
  })
})

describe('toISODate', () => {
  it('formats with zero padding', () => {
    expect(toISODate(new Date(2026, 5, 9))).toBe('2026-06-09')
  })
})

describe('toMonthParam', () => {
  it('formats YYYY-MM', () => {
    expect(toMonthParam(2026, 6)).toBe('2026-06')
  })
})
