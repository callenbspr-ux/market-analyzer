import { NavLink } from 'react-router-dom'

const navItems = [
  { to: '/', label: 'Dashboard', icon: '~' },
  { to: '/campaigns', label: 'Campaign Simulator', icon: '#' },
  { to: '/sentiment', label: 'Sentiment Analyzer', icon: '%' },
  { to: '/competitors', label: 'Competitor War Room', icon: '!' },
  { to: '/reports', label: 'Reports', icon: '@' },
  { to: '/settings', label: 'Settings', icon: '*' },
]

export default function Sidebar() {
  return (
    <aside className="w-64 bg-gray-900 text-white min-h-screen flex flex-col">
      <div className="p-6 border-b border-gray-700">
        <h1 className="text-xl font-bold">Market Analyzer</h1>
        <p className="text-xs text-gray-400 mt-1">Powered by MiroFish</p>
      </div>
      <nav className="flex-1 p-4 space-y-1">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${
                isActive
                  ? 'bg-indigo-600 text-white'
                  : 'text-gray-300 hover:bg-gray-800 hover:text-white'
              }`
            }
          >
            <span className="w-5 text-center font-mono">{item.icon}</span>
            {item.label}
          </NavLink>
        ))}
      </nav>
    </aside>
  )
}
