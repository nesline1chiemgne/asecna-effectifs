import { useEffect, useState } from 'react'
import { useAuth } from '../contexts/AuthContext'
import { PageHeader, SmallBox, Card } from '../components/ui'
import {
  Users, CalendarDays, Clock, AlertTriangle,
} from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import {
  employeesService, congesService, coulissementService, missionsService,
} from '../services/api'

interface DashStats {
  effectif_total: number
  conges_valides: number
  conges_en_attente: number
  conflits_actifs: number
  missions_en_cours: number
}

// Longueur d'une reponse API : soit tableau brut, soit reponse paginee { count, results }
function countOf(resp: { data: unknown }): number {
  const d = resp.data as { count?: number; results?: unknown[] } | unknown[]
  if (Array.isArray(d)) return d.length
  if (d && typeof d === 'object') {
    if (typeof d.count === 'number') return d.count
    if (Array.isArray(d.results)) return d.results.length
  }
  return 0
}

export default function DashboardPage() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [stats, setStats] = useState<DashStats>({
    effectif_total: 0,
    conges_valides: 0,
    conges_en_attente: 0,
    conflits_actifs: 0,
    missions_en_cours: 0,
  })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    Promise.all([
      employeesService.list({ is_active: 'true' }).catch(() => ({ data: [] })),
      congesService.list({ statut: 'EN_CONGE' }).catch(() => ({ data: [] })),
      congesService.list({ statut: 'EN_ATTENTE_CHEF' }).catch(() => ({ data: [] })),
      coulissementService.conflits({ statut: 'ACTIF' }).catch(() => ({ data: [] })),
      missionsService.list({ statut: 'EN_COURS' }).catch(() => ({ data: [] })),
    ])
      .then(([emps, congesEnCours, congesAttente, conflits, missions]) => {
        if (cancelled) return
        setStats({
          effectif_total: countOf(emps),
          conges_valides: countOf(congesEnCours),
          conges_en_attente: countOf(congesAttente),
          conflits_actifs: countOf(conflits),
          missions_en_cours: countOf(missions),
        })
      })
      .finally(() => { if (!cancelled) setLoading(false) })
    return () => { cancelled = true }
  }, [])

  return (
    <div className="p-6 lg:p-8 max-w-7xl mx-auto">
      <PageHeader
        title={`Bonjour, ${user?.prenom ?? 'Utilisateur'}`}
        subtitle="Tableau de bord — Unité CNS Douala"
      />

      {/* 4 cards KPI colorées AdminLTE */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <SmallBox
          value={stats.effectif_total}
          label="Effectifs présents"
          icon={Users}
          color="blue"
          onClick={() => navigate('/employees')}
        />
        <SmallBox
          value={stats.conges_valides}
          label="Congés validés ce mois"
          icon={CalendarDays}
          color="green"
          onClick={() => navigate('/conges')}
        />
        <SmallBox
          value={stats.conges_en_attente}
          label="Demandes en attente"
          icon={Clock}
          color="yellow"
          onClick={() => navigate('/conges')}
        />
        <SmallBox
          value={stats.conflits_actifs}
          label={stats.conflits_actifs > 0
            ? "Conflits sur demandes en attente"
            : "Aucun conflit d'effectif"}
          icon={AlertTriangle}
          color={stats.conflits_actifs > 0 ? 'red' : 'green'}
          footerLabel={stats.conflits_actifs > 0
            ? 'Proposer un coulissement →'
            : 'Effectif conforme'}
          onClick={() => navigate('/coulissement')}
        />
      </div>

      {/* Sections additionnelles */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <Card className="p-5">
            <h2 className="text-sm font-semibold text-slate-900 dark:text-slate-100 uppercase tracking-wider mb-4">
              Activité récente
            </h2>
            <ul className="divide-y divide-slate-100 dark:divide-slate-700 text-sm">
              <li className="py-3 flex items-start gap-3">
                <span className="w-2 h-2 mt-2 rounded-full bg-amber-500 flex-shrink-0" />
                <div className="flex-1">
                  <p className="text-slate-800 dark:text-slate-200">Coulissement proposé à M. Kameni</p>
                  <p className="text-xs text-slate-500 dark:text-slate-400">Il y a 2h</p>
                </div>
              </li>
              <li className="py-3 flex items-start gap-3">
                <span className="w-2 h-2 mt-2 rounded-full bg-green-500 flex-shrink-0" />
                <div className="flex-1">
                  <p className="text-slate-800 dark:text-slate-200">Congé validé pour Mme Biya</p>
                  <p className="text-xs text-slate-500 dark:text-slate-400">Il y a 4h</p>
                </div>
              </li>
              <li className="py-3 flex items-start gap-3">
                <span className="w-2 h-2 mt-2 rounded-full bg-blue-500 flex-shrink-0" />
                <div className="flex-1">
                  <p className="text-slate-800 dark:text-slate-200">Mission Douala → Libreville pour M. Ngono</p>
                  <p className="text-xs text-slate-500 dark:text-slate-400">Hier</p>
                </div>
              </li>
            </ul>
          </Card>
        </div>

        <div>
          <Card className="p-5">
            <h2 className="text-sm font-semibold text-slate-900 dark:text-slate-100 uppercase tracking-wider mb-4">
              Statistiques
            </h2>
            <div className="space-y-3 text-sm">
              <div className="flex items-center justify-between">
                <span className="text-slate-600 dark:text-slate-300">Missions en cours</span>
                <span className="font-semibold text-slate-900 dark:text-slate-100">{stats.missions_en_cours}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-600 dark:text-slate-300">Effectif minimum</span>
                <span className="font-semibold text-slate-900 dark:text-slate-100">3</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-600 dark:text-slate-300">Alertes actives</span>
                <span className="font-semibold text-red-600 dark:text-red-400">{stats.conflits_actifs}</span>
              </div>
            </div>
          </Card>
        </div>
      </div>

      {loading && <p className="text-xs text-slate-400 mt-4">Chargement...</p>}
    </div>
  )
}
