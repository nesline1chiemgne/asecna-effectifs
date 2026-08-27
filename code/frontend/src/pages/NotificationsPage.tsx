import { useEffect, useState } from 'react'
import {
  Bell, CheckCheck, CalendarDays, ArrowLeftRight, AlertTriangle, Info,
  Star, Clock, Briefcase, Stethoscope, Award, Users, Sparkles,
} from 'lucide-react'
import { notificationsService } from '../services/api'
import { PageHeader, EmptyState, Btn } from '../components/ui'

interface Notification {
  id: number
  type_notification: string
  titre: string
  contenu: string
  lue: boolean
  is_favorite?: boolean
  date_envoi: string
  metadata?: Record<string, unknown>
}

type Tab = 'unread' | 'all' | 'favorites'

function notifIcon(type: string) {
  if (type.includes('COULISSEMENT')) return <ArrowLeftRight className="w-4 h-4 text-amber-500" />
  if (type.includes('CONGE')) return <CalendarDays className="w-4 h-4 text-blue-500" />
  if (type.includes('CONFLIT') || type.includes('SOUS_EFFECTIF')) return <AlertTriangle className="w-4 h-4 text-red-500" />
  if (type.includes('MALADIE')) return <Stethoscope className="w-4 h-4 text-red-500" />
  if (type.includes('MISSION')) return <Briefcase className="w-4 h-4 text-purple-500" />
  if (type.includes('CERTIF')) return <Award className="w-4 h-4 text-amber-500" />
  if (type.includes('RAPPEL')) return <Clock className="w-4 h-4 text-blue-500" />
  if (type.includes('INSCRIPTION')) return <Users className="w-4 h-4 text-green-500" />
  if (type.includes('IA')) return <Sparkles className="w-4 h-4 text-purple-500" />
  return <Info className="w-4 h-4 text-gray-600 dark:text-gray-400" />
}

function fmtRelative(d?: string): string {
  if (!d) return ''
  const date = new Date(d)
  if (isNaN(date.getTime())) return ''
  const diff = Date.now() - date.getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 1) return "À l'instant"
  if (mins < 60) return `Il y a ${mins} min`
  const h = Math.floor(mins / 60)
  if (h < 24) return `Il y a ${h}h`
  const days = Math.floor(h / 24)
  if (days < 7) return `Il y a ${days} jour${days > 1 ? 's' : ''}`
  return date.toLocaleDateString('fr-FR', { day: '2-digit', month: 'short' })
}

export default function NotificationsPage() {
  const [notifs, setNotifs] = useState<Notification[]>([])
  const [loading, setLoading] = useState(true)
  const [tab, setTab] = useState<Tab>('unread')

  const fetch = () => {
    setLoading(true)
    notificationsService.list()
      .then(r => {
        const d = r.data
        const list = Array.isArray(d) ? d : (d.results ?? [])
        setNotifs(list)
      })
      .catch(() => setNotifs([]))
      .finally(() => setLoading(false))
  }

  useEffect(() => { fetch() }, [])

  const markAllRead = async () => {
    try { await notificationsService.marquerTousLus() } catch {}
    setNotifs(prev => prev.map(n => ({ ...n, lue: true })))
  }

  const markRead = async (id: number) => {
    try { await notificationsService.marquerLu(id) } catch {}
    setNotifs(prev => prev.map(n => n.id === id ? { ...n, lue: true } : n))
  }

  const toggleFav = async (id: number, e: React.MouseEvent) => {
    e.stopPropagation()
    try {
      const r = await notificationsService.toggleFavori(id)
      setNotifs(prev => prev.map(n => n.id === id ? { ...n, is_favorite: r.data.is_favorite } : n))
    } catch {
      setNotifs(prev => prev.map(n => n.id === id ? { ...n, is_favorite: !n.is_favorite } : n))
    }
  }

  const unread = notifs.filter(n => !n.lue).length
  const favs = notifs.filter(n => n.is_favorite).length

  const filtered = notifs.filter(n => {
    if (tab === 'unread') return !n.lue
    if (tab === 'favorites') return n.is_favorite
    return true
  }).sort((a, b) => new Date(b.date_envoi).getTime() - new Date(a.date_envoi).getTime())

  return (
    <div className="p-6 lg:p-8 min-h-full max-w-3xl">
      <PageHeader
        title="Notifications"
        subtitle="Alertes du système et rappels proactifs"
        action={
          unread > 0 ? (
            <Btn variant="ghost" size="sm" onClick={markAllRead}>
              <CheckCheck className="w-4 h-4" /> Tout marquer lu
            </Btn>
          ) : undefined
        }
      />

      {/* Tabs */}
      <div className="flex gap-1 p-1 bg-white dark:bg-slate-800 rounded-md w-fit mb-6">
        <button onClick={() => setTab('unread')}
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-2 ${
 tab === 'unread' ? 'bg-blue-600 text-white shadow' : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white'
 }`}>
          <Bell className="w-3.5 h-3.5" /> Non lues
          {unread > 0 && <span className="bg-red-500 text-gray-900 dark:text-white text-xs rounded-full px-1.5 leading-5">{unread}</span>}
        </button>
        <button onClick={() => setTab('all')}
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
 tab === 'all' ? 'bg-blue-600 text-white shadow' : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white'
 }`}>
          Toutes ({notifs.length})
        </button>
        <button onClick={() => setTab('favorites')}
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-2 ${
 tab === 'favorites' ? 'bg-amber-500 text-gray-900 dark:text-white shadow' : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white'
 }`}>
          <Star className="w-3.5 h-3.5" /> Favoris
          {favs > 0 && <span className="bg-white/30 text-gray-900 dark:text-white text-xs rounded-full px-1.5 leading-5">{favs}</span>}
        </button>
      </div>

      {loading ? (
        <div className="space-y-3">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="h-24 rounded-md bg-gray-100 dark:bg-slate-800 animate-pulse" />
          ))}
        </div>
      ) : filtered.length === 0 ? (
        <EmptyState icon={Bell} title="Aucune notification"
          subtitle={tab === 'unread' ? 'Vous êtes à jour !' : tab === 'favorites' ? 'Aucun favori. Cliquez sur ⭐ pour épingler.' : 'Pas encore de notifications.'} />
      ) : (
        <div className="space-y-2">
          {filtered.map(n => (
            <div key={n.id}
              onClick={() => !n.lue && markRead(n.id)}
              className={`group flex items-start gap-4 p-4 rounded-md border transition-all cursor-pointer ${
 n.lue
 ? 'border-gray-200 dark:border-slate-700 bg-white dark:bg-slate-800 opacity-90 hover:opacity-100'
 : 'border-blue-300 dark:border-blue-700 bg-blue-50 dark:bg-slate-800 hover:bg-blue-100 dark:hover:bg-slate-700 shadow-sm'
 }`}>
              <div className={`p-2.5 rounded-md flex-shrink-0 mt-0.5 ${n.lue ? 'bg-gray-100 dark:bg-slate-700' : 'bg-white dark:bg-slate-700'}`}>
                {notifIcon(n.type_notification)}
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-start justify-between gap-2">
                  <h3 className={`text-sm font-semibold ${n.lue ? 'text-gray-700 dark:text-gray-300' : 'text-gray-900 dark:text-white'}`}>
                    {n.titre}
                  </h3>
                  <div className="flex items-center gap-2 flex-shrink-0">
                    {!n.lue && <span className="w-2 h-2 bg-blue-500 rounded-full" />}
                    <span className="text-xs text-gray-500 dark:text-gray-400 whitespace-nowrap">{fmtRelative(n.date_envoi)}</span>
                  </div>
                </div>
                <p className={`text-sm mt-1 leading-relaxed ${n.lue ? 'text-gray-600 dark:text-gray-400' : 'text-gray-800 dark:text-gray-200'}`}>
                  {n.contenu}
                </p>
              </div>
              <button onClick={e => toggleFav(n.id, e)}
                className={`p-1.5 rounded-lg flex-shrink-0 transition-colors ${
 n.is_favorite ? 'text-amber-500 hover:bg-amber-100 dark:hover:bg-amber-500/20' : 'text-gray-400 dark:text-gray-500 dark:text-gray-400 hover:text-amber-500 hover:bg-gray-100 dark:hover:bg-slate-700'
 }`}
                title={n.is_favorite ? 'Retirer des favoris' : 'Mettre en favori'}>
                <Star className={`w-4 h-4 ${n.is_favorite ? 'fill-current' : ''}`} />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
