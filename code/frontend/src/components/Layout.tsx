import { NavLink, useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import {
  LayoutDashboard, Users, CalendarDays, ArrowLeftRight,
  Briefcase, Award, Bell, LogOut, GraduationCap, UserCircle,
  ChevronLeft, ChevronRight, Stethoscope, Menu, BarChart3,
} from 'lucide-react'
import { ReactNode, useEffect, useState } from 'react'
import { notificationsService } from '../services/api'
import ChatBubble from './ChatBubble'
import ThemeToggle from './ThemeToggle'

const NAV_ITEMS = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Tableau de bord' },
  { to: '/profil', icon: UserCircle, label: 'Mon profil' },
  { to: '/employees', icon: Users, label: 'Effectifs' },
  { to: '/conges', icon: CalendarDays, label: 'Congés' },
  { to: '/absences', icon: Stethoscope, label: 'Absences' },
  { to: '/stages', icon: GraduationCap, label: 'Stages' },
  { to: '/coulissement', icon: ArrowLeftRight, label: 'Coulissement', badge: true },
  { to: '/missions', icon: Briefcase, label: 'Missions' },
  { to: '/competences', icon: Award, label: 'Compétences' },
  { to: '/notifications', icon: Bell, label: 'Notifications', badge: true },
  { to: '/analytics', icon: BarChart3, label: 'Analytics' },
]

export default function Layout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [unreadCount, setUnreadCount] = useState(0)
  const [collapsed, setCollapsed] = useState(false)

  useEffect(() => {
    notificationsService.list()
      .then(r => {
        const list = r.data?.results ?? r.data ?? []
        const unread = list.filter((n: Record<string, unknown>) => !n.lue).length
        setUnreadCount(unread)
      })
      .catch(() => {})
  }, [location.pathname])

  const handleLogout = async () => {
    try {
      await logout()
    } catch {
      // ignore
    } finally {
      localStorage.clear()
      navigate('/login', { replace: true })
    }
  }

  return (
    <div className="flex h-screen bg-slate-100 dark:bg-slate-900 overflow-hidden text-slate-800 dark:text-slate-200">
      {/* ─── Sidebar ────────────────────────────────────────────────────── */}
      <aside
        className={`flex flex-col transition-[width] duration-200 bg-white dark:bg-slate-900 border-r border-slate-200 dark:border-slate-700 shadow-sidebar ${
          collapsed ? 'w-16' : 'w-[260px]'
        }`}
      >
        {/* Brand */}
        <div className={`flex items-center gap-3 px-4 py-4 border-b border-slate-200 dark:border-slate-700 ${collapsed ? 'justify-center' : ''}`}>
          <div className="w-10 h-10 flex-shrink-0 bg-white dark:bg-slate-800 rounded flex items-center justify-center p-1 border border-slate-200 dark:border-slate-700">
            <img src="/logo-asecna.png" alt="ASECNA" className="w-full h-full object-contain" />
          </div>
          {!collapsed && (
            <div className="overflow-hidden">
              <p className="font-bold text-asecna-primary dark:text-blue-400 text-sm leading-tight">ASECNA</p>
              <p className="text-[10px] text-slate-500 dark:text-slate-400 tracking-widest uppercase font-semibold">Effectifs</p>
            </div>
          )}
        </div>

        {/* Nav */}
        <nav className="flex-1 py-3 overflow-y-auto">
          {NAV_ITEMS.map(({ to, icon: Icon, label, badge }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `group flex items-center gap-3 px-4 py-2.5 text-sm font-medium border-l-4 transition-colors ${
                  isActive
                    ? 'bg-asecna-blue-light dark:bg-blue-900/30 text-asecna-primary dark:text-blue-300 border-asecna-primary dark:border-blue-400'
                    : 'text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 hover:text-slate-900 dark:hover:text-white border-transparent'
                } ${collapsed ? 'justify-center px-0' : ''}`
              }
              title={collapsed ? label : undefined}
            >
              <div className="relative flex-shrink-0">
                <Icon className="w-[18px] h-[18px]" />
                {badge && unreadCount > 0 && to === '/notifications' && (
                  <span className="absolute -top-1.5 -right-2 min-w-[16px] h-[16px] px-1 bg-asecna-danger rounded-full text-[9px] text-white flex items-center justify-center font-bold">
                    {unreadCount > 9 ? '9+' : unreadCount}
                  </span>
                )}
                {badge && to === '/coulissement' && (
                  <span className="absolute -top-1 -right-1 w-2 h-2 bg-asecna-warning rounded-full" />
                )}
              </div>
              {!collapsed && <span className="truncate">{label}</span>}
            </NavLink>
          ))}
        </nav>

        {/* Footer */}
        <div className="border-t border-slate-200 dark:border-slate-700 p-2 space-y-1">
          {/* Collapse toggle */}
          <button
            onClick={() => setCollapsed(c => !c)}
            className={`w-full flex items-center gap-3 px-3 py-2 rounded text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 hover:text-slate-900 dark:hover:text-white text-sm ${
              collapsed ? 'justify-center' : ''
            }`}
            title={collapsed ? 'Etendre' : 'Reduire'}
          >
            {collapsed
              ? <ChevronRight className="w-4 h-4 flex-shrink-0" />
              : <ChevronLeft  className="w-4 h-4 flex-shrink-0" />}
            {!collapsed && <span>Réduire</span>}
          </button>

          {/* User */}
          {!collapsed ? (
            <div className="flex items-center gap-3 px-3 py-2 rounded bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700">
              <div className="w-8 h-8 rounded-full bg-asecna-primary text-white flex items-center justify-center text-xs font-bold flex-shrink-0">
                {user?.prenom?.[0]}{user?.nom?.[0]}
              </div>
              <div className="overflow-hidden flex-1 min-w-0">
                <p className="text-xs font-semibold text-slate-900 dark:text-slate-100 truncate">{user?.nom_complet}</p>
                <p className="text-[10px] text-slate-500 dark:text-slate-400 truncate">{user?.role_display}</p>
              </div>
              <button
                onClick={handleLogout}
                className="flex-shrink-0 p-1.5 rounded hover:bg-red-50 dark:hover:bg-red-900/20 text-slate-500 dark:text-slate-400 hover:text-asecna-danger"
                title="Se déconnecter"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          ) : (
            <button
              onClick={handleLogout}
              className="w-full flex justify-center p-2 rounded hover:bg-red-50 dark:hover:bg-red-900/20 text-slate-500 dark:text-slate-400 hover:text-asecna-danger"
              title="Se déconnecter"
            >
              <LogOut className="w-4 h-4" />
            </button>
          )}
        </div>
      </aside>

      {/* Contenu principal */}
      <main className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Topbar */}
        <header className="h-14 flex items-center justify-between px-4 border-b border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 flex-shrink-0">
          <button
            onClick={() => setCollapsed(v => !v)}
            className="p-2 rounded hover:bg-slate-100 dark:hover:bg-slate-700 text-slate-600 dark:text-slate-300"
            aria-label="Toggle sidebar"
          >
            <Menu className="w-5 h-5" />
          </button>
          <div className="flex items-center gap-3">
            <ThemeToggle />
            <NavLink
              to="/notifications"
              className="relative p-2 rounded hover:bg-slate-100 dark:hover:bg-slate-700 text-slate-600 dark:text-slate-300"
            >
              <Bell className="w-5 h-5" />
              {unreadCount > 0 && (
                <span className="absolute -top-0.5 -right-0.5 bg-red-500 text-white text-[10px] rounded-full min-w-[16px] h-4 px-1 flex items-center justify-center font-semibold">
                  {unreadCount > 9 ? '9+' : unreadCount}
                </span>
              )}
            </NavLink>
            <div className="flex items-center gap-2 pl-3 border-l border-slate-200 dark:border-slate-700">
              <div className="w-8 h-8 rounded-full bg-asecna-primary text-white flex items-center justify-center text-xs font-bold">
                {user?.prenom?.[0]}{user?.nom?.[0]}
              </div>
              <div className="hidden md:block leading-tight">
                <p className="text-xs font-semibold text-slate-900 dark:text-slate-100">{user?.nom_complet}</p>
                <p className="text-[10px] text-slate-500 dark:text-slate-400">{user?.role_display}</p>
              </div>
            </div>
          </div>
        </header>

        {/* Page content */}
        <div className="flex-1 overflow-y-auto">
          {children}
        </div>
      </main>

      <ChatBubble />
    </div>
  )
}
