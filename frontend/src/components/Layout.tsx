import { NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

const NAV_ITEMS = [
  { to: '/', label: 'Dashboard', icon: '📊' },
  { to: '/habits', label: 'Habits', icon: '✅' },
  { to: '/logs', label: 'Logs', icon: '📅' },
]

function navClass(isActive: boolean) {
  return [
    'flex items-center gap-3 rounded-lg px-3 py-2 min-h-[44px] transition-colors',
    isActive
      ? 'bg-surface-hover text-primary'
      : 'text-muted hover:bg-surface-hover hover:text-primary',
  ].join(' ')
}

export default function Layout() {
  const { logout } = useAuth()

  return (
    <div className="min-h-screen bg-background">
      {/* Desktop sidebar */}
      <aside className="fixed inset-y-0 left-0 hidden w-56 flex-col border-r border-border bg-surface p-4 md:flex">
        <div className="mb-8 flex items-center gap-2 px-2 text-lg font-semibold">
          <span>🔥</span> Habit Tracker
        </div>
        <nav className="flex flex-1 flex-col gap-1">
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/'}
              className={({ isActive }) => navClass(isActive)}
            >
              <span>{item.icon}</span>
              {item.label}
            </NavLink>
          ))}
        </nav>
        <button
          onClick={logout}
          className="mt-4 rounded-lg border border-border px-3 py-2 min-h-[44px] text-sm text-muted transition-colors hover:bg-surface-hover hover:text-primary"
        >
          Sign out
        </button>
      </aside>

      {/* Content */}
      <main className="px-4 pb-24 pt-6 md:ml-56 md:pb-8 md:px-8">
        <Outlet />
      </main>

      {/* Mobile bottom tab bar */}
      <nav className="fixed inset-x-0 bottom-0 flex border-t border-border bg-surface md:hidden">
        {NAV_ITEMS.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === '/'}
            className={({ isActive }) =>
              [
                'flex min-h-[56px] flex-1 flex-col items-center justify-center gap-0.5 text-xs',
                isActive ? 'text-primary' : 'text-muted',
              ].join(' ')
            }
          >
            <span className="text-lg">{item.icon}</span>
            {item.label}
          </NavLink>
        ))}
      </nav>
    </div>
  )
}
