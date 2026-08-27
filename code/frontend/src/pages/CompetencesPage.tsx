import { useEffect, useState } from 'react'
import { Award, AlertTriangle, Clock, CheckCircle2, Shield, Users, ChevronDown, ChevronRight } from 'lucide-react'
import { competencesService } from '../services/api'
import { PageHeader, Badge, Card, EmptyState, Skeleton } from '../components/ui'

interface Competence {
  id: number
  employee_display?: string
  employee_matricule?: string
  type_competence_display?: string
  type_competence?: string
  niveau?: string
  date_obtention?: string
  date_expiration?: string
  est_valide?: boolean
  jours_avant_expiration?: number | null
  obligatoire?: boolean
}

interface AgentGroup {
  matricule: string
  nom_complet: string
  role: string
  certifications: Competence[]
}

function fmt(d?: string) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' })
}

function expirationBadge(c: Competence) {
  if (!c.date_expiration) return <Badge label="Permanente" variant="gray" />
  if (!c.est_valide) return <Badge label="Expirée" variant="red" />
  const j = c.jours_avant_expiration ?? 0
  if (j <= 30) return <Badge label={`${j}j restants`} variant="red" />
  if (j <= 90) return <Badge label={`${j}j restants`} variant="amber" />
  return <Badge label="Valide" variant="green" />
}

function urgencyColor(c: Competence): string {
  if (!c.est_valide) return 'border-red-300 dark:border-red-500/40 bg-red-50 dark:bg-red-500/5'
  const j = c.jours_avant_expiration ?? 999
  if (j <= 30) return 'border-red-300 dark:border-red-500/30 bg-red-50 dark:bg-red-500/5'
  if (j <= 90) return 'border-amber-300 dark:border-amber-500/30 bg-amber-50 dark:bg-amber-500/5'
  return 'border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800'
}

export default function CompetencesPage() {
  const [vue, setVue] = useState<'par_agent' | 'expirantes' | 'toutes'>('par_agent')
  const [loading, setLoading] = useState(true)
  const [competences, setCompetences] = useState<Competence[]>([])
  const [expirantes, setExpirantes] = useState<Competence[]>([])
  const [groupes, setGroupes] = useState<AgentGroup[]>([])
  const [expandedAgents, setExpandedAgents] = useState<Set<string>>(new Set())

  useEffect(() => {
    Promise.allSettled([
      competencesService.list(),
      competencesService.expirantes(undefined, 90),
      competencesService.parAgent(),
    ]).then(([all, exp, agt]) => {
      if (all.status === 'fulfilled') {
        const d = all.value.data
        setCompetences(Array.isArray(d) ? d : (d.results ?? []))
      }
      if (exp.status === 'fulfilled') {
        const d = exp.value.data
        setExpirantes(Array.isArray(d) ? d : (d.results ?? []))
      }
      if (agt.status === 'fulfilled') {
        const d = agt.value.data
        const groupes = Array.isArray(d) ? d : (d.results ?? [])
        setGroupes(groupes)
        // Auto-expand le premier agent
        if (groupes.length > 0) setExpandedAgents(new Set([groupes[0].matricule]))
      }
    }).finally(() => setLoading(false))
  }, [])

  const toggleAgent = (mat: string) => {
    setExpandedAgents(prev => {
      const n = new Set(prev)
      if (n.has(mat)) n.delete(mat); else n.add(mat)
      return n
    })
  }

  const critiques = expirantes.filter(c => (c.jours_avant_expiration ?? 0) <= 30 || !c.est_valide).length

  return (
    <div className="p-6 lg:p-8 min-h-full">
      <PageHeader title="Compétences" subtitle="Certifications & qualifications ICAO par agent" />

      {/* Alert banner */}
      {critiques > 0 && (
        <div className="mb-6 p-4 rounded-md bg-red-50 dark:bg-red-500/10 border border-red-300 dark:border-red-500/30 flex items-center gap-3">
          <AlertTriangle className="w-5 h-5 text-red-600 dark:text-red-400 flex-shrink-0" />
          <div>
            <p className="text-red-700 dark:text-red-400 font-semibold text-sm">
              {critiques} compétence(s) expirée(s) ou expirant dans moins de 30 jours
            </p>
            <p className="text-red-600 dark:text-red-300/60 text-xs mt-0.5">
              Renouvellements urgents pour conformité ICAO.
            </p>
          </div>
        </div>
      )}

      {/* Summary */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        {[
          { label: 'Agents avec certifications', value: groupes.length, icon: Users, color: 'text-blue-600 dark:text-blue-400', bg: 'bg-blue-50 dark:bg-blue-500/10 border-blue-200 dark:border-blue-500/20' },
          { label: 'Expirent dans 90 jours', value: expirantes.length, icon: Clock, color: 'text-amber-600 dark:text-amber-400', bg: 'bg-amber-50 dark:bg-amber-500/10 border-amber-200 dark:border-amber-500/20' },
          { label: 'Certifications valides', value: competences.filter(c => c.est_valide).length, icon: CheckCircle2, color: 'text-green-600 dark:text-green-400', bg: 'bg-green-50 dark:bg-green-500/10 border-green-200 dark:border-green-500/20' },
        ].map(({ label, value, icon: Icon, color, bg }) => (
          <div key={label} className={`p-4 rounded-md border ${bg} flex items-center gap-4`}>
            <div className={`p-3 rounded-md ${bg}`}>
              <Icon className={`w-5 h-5 ${color}`} />
            </div>
            <div>
              <p className={`text-2xl font-bold ${color}`}>{loading ? '…' : value}</p>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{label}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Tabs */}
      <div className="flex gap-1 p-1 bg-white dark:bg-slate-800 rounded-md w-fit mb-6">
        {[
          { key: 'par_agent', label: 'Par agent' },
          { key: 'expirantes', label: 'Expirent bientôt' },
          { key: 'toutes', label: 'Toutes' },
        ].map(({ key, label }) => (
          <button
            key={key}
            onClick={() => setVue(key as typeof vue)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
 vue === key ? 'bg-asecna-blue text-slate-900 dark:text-white shadow-md' : 'text-slate-500 dark:text-slate-400 hover:text-gray-900 dark:hover:text-slate-900 dark:text-white'
 }`}
          >
            {label}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-40" />)}
        </div>
      ) : vue === 'par_agent' ? (
        // ─── Vue par agent (accordéon) ─────────────────────────────
        groupes.length === 0 ? (
          <EmptyState icon={Users} title="Aucune compétence enregistrée" subtitle="Lancez le seed pour ajouter des certifications." />
        ) : (
          <div className="space-y-3">
            {groupes.map(agent => {
              const expanded = expandedAgents.has(agent.matricule)
              const expirees = agent.certifications.filter(c => !c.est_valide).length
              const expirantes30 = agent.certifications.filter(c => c.est_valide && (c.jours_avant_expiration ?? 999) <= 30).length
              return (
                <Card key={agent.matricule} className="overflow-hidden">
                  <button
                    onClick={() => toggleAgent(agent.matricule)}
                    className="w-full flex items-center gap-4 p-4 hover:bg-slate-50 dark:hover:bg-slate-700 transition-colors"
                  >
                    <div className="w-12 h-12 rounded-md bg-asecna-primary flex items-center justify-center text-slate-900 dark:text-white font-bold flex-shrink-0">
                      {agent.nom_complet.split(' ').map(p => p[0]).slice(0, 2).join('')}
                    </div>
                    <div className="flex-1 text-left">
                      <p className="font-semibold text-slate-900 dark:text-white">{agent.nom_complet}</p>
                      <p className="text-xs text-slate-500 dark:text-slate-400">
                        {agent.matricule} · {agent.certifications.length} certification(s)
                      </p>
                    </div>
                    <div className="flex gap-2">
                      {expirees > 0 && <Badge label={`${expirees} expirée(s)`} variant="red" />}
                      {expirantes30 > 0 && <Badge label={`${expirantes30} urgente(s)`} variant="amber" />}
                    </div>
                    {expanded ? <ChevronDown className="w-5 h-5 text-slate-500 dark:text-slate-400" /> : <ChevronRight className="w-5 h-5 text-slate-500 dark:text-slate-400" />}
                  </button>
                  {expanded && (
                    <div className="px-4 pb-4 grid grid-cols-1 md:grid-cols-2 gap-3 border-t border-slate-200 dark:border-slate-700 pt-4">
                      {agent.certifications.map(c => (
                        <div key={c.id} className={`p-3 rounded-md border ${urgencyColor(c)}`}>
                          <div className="flex items-start justify-between mb-2">
                            <div className="flex items-center gap-2">
                              <Shield className="w-4 h-4 text-asecna-blue" />
                              <p className="text-sm font-semibold text-slate-900 dark:text-white">
                                {c.type_competence_display}
                              </p>
                            </div>
                            {expirationBadge(c)}
                          </div>
                          <div className="text-xs text-slate-500 dark:text-slate-400 space-y-0.5">
                            <p>Obtenu : <span className="text-slate-700 dark:text-slate-100">{fmt(c.date_obtention)}</span></p>
                            <p>Expire : <span className={!c.est_valide || (c.jours_avant_expiration ?? 999) <= 30 ? 'text-red-600 dark:text-red-400 font-semibold' : 'text-slate-700 dark:text-slate-100'}>{fmt(c.date_expiration)}</span></p>
                            {c.niveau && <p>Niveau : <span className="text-slate-700 dark:text-slate-100">{c.niveau}</span></p>}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </Card>
              )
            })}
          </div>
        )
      ) : (
        // ─── Vue en grille (expirantes ou toutes) ───────────────────
        (() => {
          const list = vue === 'expirantes' ? expirantes : competences
          if (list.length === 0) {
            return (
              <EmptyState
                icon={vue === 'expirantes' ? CheckCircle2 : Award}
                title={vue === 'expirantes' ? 'Aucune compétence à renouveler' : 'Aucune compétence'}
                subtitle={vue === 'expirantes' ? 'Toutes les certifications sont à jour ✓' : 'Les compétences apparaîtront ici.'}
              />
            )
          }
          return (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {list.map(c => (
                <Card key={c.id} className={`p-5 border ${urgencyColor(c)}`}>
                  <div className="flex items-start justify-between mb-3">
                    <div className="p-2.5 rounded-md bg-white dark:bg-slate-800">
                      <Shield className="w-5 h-5 text-asecna-blue" />
                    </div>
                    {expirationBadge(c)}
                  </div>
                  <h3 className="font-semibold text-slate-900 dark:text-white text-sm mb-1">
                    {c.type_competence_display ?? c.type_competence}
                  </h3>
                  <div className="flex items-center gap-2 mb-3">
                    <div className="w-5 h-5 rounded-full bg-asecna-blue/20 flex items-center justify-center text-[10px] font-bold text-asecna-blue">
                      {(c.employee_display ?? '?')[0]}
                    </div>
                    <p className="text-xs text-slate-500 dark:text-slate-400">{c.employee_display ?? '—'}</p>
                  </div>
                  <div className="space-y-1.5 text-xs text-slate-500 dark:text-slate-400">
                    <div className="flex justify-between">
                      <span>Obtenu le</span>
                      <span className="text-gray-700 dark:text-gray-200">{fmt(c.date_obtention)}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Expire le</span>
                      <span className={!c.est_valide || (c.jours_avant_expiration ?? 999) <= 30 ? 'text-red-600 dark:text-red-400 font-semibold' : 'text-gray-700 dark:text-gray-200'}>
                        {fmt(c.date_expiration)}
                      </span>
                    </div>
                    {c.niveau && (
                      <div className="flex justify-between">
                        <span>Niveau</span>
                        <span className="text-gray-700 dark:text-gray-200">{c.niveau}</span>
                      </div>
                    )}
                  </div>
                </Card>
              ))}
            </div>
          )
        })()
      )}
    </div>
  )
}
