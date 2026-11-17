import { NavLink } from 'react-router-dom'

export default function Navbar() {
  return (
    <nav className="bg-brand-surface border-b border-brand-border sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
        <NavLink to="/" className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-brand-primary flex items-center justify-center text-white font-bold text-sm">
            MB
          </div>
          <span className="font-bold text-lg text-white">MoodBridge</span>
        </NavLink>
        <div className="flex items-center gap-1">
          <NavLink to="/" end className={({ isActive }) =>
            `px-4 py-2 rounded-lg text-sm font-medium transition-colors ${isActive ? 'bg-brand-primary text-white' : 'text-gray-400 hover:text-white hover:bg-brand-card'}`}>
            Discover
          </NavLink>
          <NavLink to="/about" className={({ isActive }) =>
            `px-4 py-2 rounded-lg text-sm font-medium transition-colors ${isActive ? 'bg-brand-primary text-white' : 'text-gray-400 hover:text-white hover:bg-brand-card'}`}>
            About
          </NavLink>
        </div>
      </div>
    </nav>
  )
}
