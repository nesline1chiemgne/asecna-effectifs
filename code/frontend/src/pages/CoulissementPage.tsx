import { useEffect, useState } from 'react'
import {
  ArrowLeftRight, AlertTriangle, CheckCircle2, XCircle,
  Sparkles, Calendar, ChevronRight, Clock, RefreshCw,
} from 'lucide-react'
import { coulissementService } from '../services/api'
import { PageHeader, Badge, Card, EmptyState, Btn, Modal, Input } from '../components/ui'

interface Conflit {
  id: number
  unite_display?: string
  date_conflit: string
  effectif_disponible: number
  effectif_minimum: number
  statut: string
  leave_requests?: Array<{ id: number; employee_display?: string; date_debut: string; date_fin: string }>
  proposition?: Proposition | null
}

interface Proposition {
  id: number
  leave_request_id?: number
  employee_display?: string
  date_debut_initiale: string
  date_fin_initiale: string
  date_debut_proposee: string
  date_fin_proposee: string
  decalage_jours: number
  statut: string
  message_chef?: string
  suggere_par_ia?: boolean
}

interface CoulissementOption {
  date_debut: string
  date_fin: string
  decalage_jours: number
  score?: number
}

function fmt(d?: string) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' })
}

function conflitBadge(statut: string) {
  const map: Record<string, { label: string; v: 'red' | 'amber' | 'green' | 'gray' }> = {
    OUVERT: { label: 'Conflit ouvert', v: 'red' },
    EN_TRAITEMENT: { label: 'En traitement', v: 'amber' },
    RESOLU_COULISSEMENT: { label: 'Résolu', v: 'green' },
    RESOLU_ANNULATION: { label: 'Annulé', v: 'gray' },
  }
  const s = map[statut] ?? { label: statut, v: 'gray' }
  return <Badge label={s.label} variant={s.v} />
}

function propBadge(statut: string) {
  const map: Record<string, { label: string; v: 'amber' | 'green' | 'red' | 'gray' }> = {
    EN_ATTENTE: { label: 'En attente', v: 'amber' },
    ACCEPTEE: { label: 'Acceptée', v: 'green' },
    REFUSEE: { label: 'Refusée', v: 'red' },
    EXPIREE: { label: 'Expirée', v: 'gray' },
  }
  const s = map[statut] ?? { label: statut, v: 'gray' }
  return <Badge label={s.label} variant={s.v} />
}

export default function CoulissementPage() {
  const [conflits, setConflits] = useState<Conflit[]>([])
  const [propositions, setPropositions] = useState<Proposition[]>([])
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState<'conflits' | 'propositions'>('conflits')

  // Modal calcul IA
  const [calcModal, setCalcModal] = useState<Conflit | null>(null)
  const [calcOptions, setCalcOptions] = useState<CoulissementOption[]>([])
  const [calcLoading, setCalcLoading] = useState(false)
  const [selectedOption, setSelectedOption] = useState<CoulissementOption | null>(null)
  const [msgChef, setMsgChef] = useState('')
  const [sendLoading, setSendLoading] = useState(false)

  const fetchAll = () => {
    setLoading(true)
    Promise.allSettled([
      coulissementService.conflits(),
      coulissementService.propositions(),
    ]).then(([c, p]) => {
      const parseList = (r: PromiseSettledResult<{ data: unknown }>) =>
        r.status === 'fulfilled'
          ? Array.isArray(r.value.data) ? r.value.data : ((r.value.data as { results?: unknown[] }).results ?? [])
          : []
      setConflits(parseList(c) as Conflit[])
      setPropositions(parseList(p) as Proposition[])
    }).finally(() => setLoading(false))
  }

  useEffect(() => { fetchAll() }, [])

  const handleCalculer = async (conflit: Conflit) => {
    setCalcModal(conflit)
    setCalcOptions([])
    setSelectedOption(null)
    if (!conflit.leave_requests?.length) return
    setCalcLoading(true)
    try {
      const r = await coulissementService.calculer(conflit.leave_requests[0].id)
      setCalcOptions(r.data?.propositions ?? [])
    } catch {
      setCalcOptions([])
    } finally { setCalcLoading(false) }
  }

  const handleProposer = async () => {
    if (!calcModal || !selectedOption || !calcModal.leave_requests?.length) return
    setSendLoading(true)
    try {
      await coulissementService.proposer({
        leave_request_id: calcModal.leave_requests[0].id,
        conflit_id: calcModal.id,
        date_debut_proposee: selectedOption.date_debut,
        date_fin_proposee: selectedOption.date_fin,
        message: msgChef,
        suggere_par_ia: true,
      })
      setCalcModal(null)
      fetchAll()
    } finally { setSendLoading(false) }
  }

  const ouvertCount = conflits.filter(c => c.statut === 'OUVERT').length
  const attente = propositions.filter(p => p.statut === 'EN_ATTENTE').length

  return (
    <div className="p-6 lg:p-8 min-h-full">
      <PageHeader title="Coulissement" subtitle="Gestion des conflits d'effectif" />

      {/* Banner alerte */}
      {ouvertCount > 0 && (
        <div className="mb-6 p-4 rounded-md bg-red-500/10 border border-red-500/30 flex items-center gap-4">
          <div className="p-3 rounded-md bg-red-500/20">
            <AlertTriangle className="w-5 h-5 text-red-400" />
          </div>
          <div className="flex-1">
            <p className="text-red-400 font-semibold">{ouvertCount} conflit(s) d'effectif ouvert(s)</p>
            <p className="text-red-300/60 text-sm">Des périodes de sous-effectif ont été détectées. Proposez des coulissements pour résoudre ces conflits.</p>
          </div>
          <button onClick={fetchAll} className="p-2 rounded-md hover:bg-white dark:bg-slate-800 text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:text-white transition-colors">
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Tabs */}
      <div className="flex gap-1 p-1 bg-white dark:bg-slate-800 rounded-md w-fit mb-6">
        <button
          onClick={() => setActiveTab('conflits')}
          className={`px-5 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-2 ${activeTab === 'conflits' ? 'bg-red-500/20 text-red-300 border border-red-500/30' : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:text-white'}`}
        >
          <AlertTriangle className="w-3.5 h-3.5" />
          Conflits
          {ouvertCount > 0 && <span className="bg-red-500 text-gray-900 dark:text-white text-xs rounded-full px-1.5 py-0.5 leading-none">{ouvertCount}</span>}
        </button>
        <button
          onClick={() => setActiveTab('propositions')}
          className={`px-5 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-2 ${activeTab === 'propositions' ? 'bg-amber-500/20 text-amber-300 border border-amber-500/30' : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:text-white'}`}
        >
          <ArrowLeftRight className="w-3.5 h-3.5" />
          Propositions
          {attente > 0 && <span className="bg-amber-500 text-gray-900 dark:text-white text-xs rounded-full px-1.5 py-0.5 leading-none">{attente}</span>}
        </button>
      </div>

      {/* ─── Conflits ─────────────────────────────────────────────────────── */}
      {activeTab === 'conflits' && (
        <div className="space-y-4">
          {loading ? (
            Array.from({ length: 3 }).map((_, i) => (
              <div key={i} className="h-28 rounded-md bg-white dark:bg-slate-800 animate-pulse" />
            ))
          ) : conflits.length === 0 ? (
            <EmptyState icon={CheckCircle2} title="Aucun conflit détecté" subtitle="Tous les effectifs sont conformes aux minimums requis" />
          ) : (
            conflits.map(c => (
              <Card key={c.id} className="p-5">
                <div className="flex items-start justify-between gap-4">
                  <div className="flex items-start gap-4 flex-1">
                    <div className={`p-3 rounded-md flex-shrink-0 ${c.statut === 'OUVERT' ? 'bg-red-500/20' : 'bg-green-500/20'}`}>
                      {c.statut === 'OUVERT'
                        ? <AlertTriangle className="w-5 h-5 text-red-400" />
                        : <CheckCircle2 className="w-5 h-5 text-green-400" />
                      }
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-3 flex-wrap mb-2">
                        <h3 className="font-semibold text-gray-900 dark:text-white">{c.unite_display ?? `Unité #${c.id}`}</h3>
                        {conflitBadge(c.statut)}
                      </div>
                      <div className="flex flex-wrap gap-4 text-sm text-gray-600 dark:text-gray-400">
                        <span className="flex items-center gap-1.5">
                          <Calendar className="w-3.5 h-3.5" />
                          Conflit le {fmt(c.date_conflit)}
                        </span>
                        <span className="flex items-center gap-1.5">
                          <AlertTriangle className="w-3.5 h-3.5 text-red-400" />
                          Effectif : <strong className="text-red-400 ml-1">{c.effectif_disponible}</strong>
                          <span className="text-gray-600 dark:text-gray-400">/ min requis</span>
                          <strong className="text-slate-700 dark:text-slate-200">{c.effectif_minimum}</strong>
                        </span>
                      </div>
                      {c.leave_requests && c.leave_requests.length > 0 && (
                        <div className="mt-3 flex flex-wrap gap-2">
                          {c.leave_requests.map(lr => (
                            <span key={lr.id} className="flex items-center gap-1.5 text-xs px-3 py-1 rounded-full bg-white dark:bg-slate-800 border border-asecna-border text-slate-700 dark:text-slate-200">
                              <Clock className="w-3 h-3" />
                              {lr.employee_display ?? `Agent #${lr.id}`} — {fmt(lr.date_debut)} → {fmt(lr.date_fin)}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                  {c.statut === 'OUVERT' && (
                    <Btn variant="primary" size="sm" onClick={() => handleCalculer(c)}>
                      <Sparkles className="w-3.5 h-3.5" />
                      Suggérer
                    </Btn>
                  )}
                </div>
              </Card>
            ))
          )}
        </div>
      )}

      {/* ─── Propositions ─────────────────────────────────────────────────── */}
      {activeTab === 'propositions' && (
        <div className="space-y-4">
          {loading ? (
            Array.from({ length: 3 }).map((_, i) => <div key={i} className="h-32 rounded-md bg-white dark:bg-slate-800 animate-pulse" />)
          ) : propositions.length === 0 ? (
            <EmptyState icon={ArrowLeftRight} title="Aucune proposition" subtitle="Les propositions de coulissement apparaîtront ici" />
          ) : (
            propositions.map(p => (
              <Card key={p.id} className="p-5">
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-3 flex-wrap">
                      <h3 className="font-semibold text-gray-900 dark:text-white">{p.employee_display ?? 'Employé'}</h3>
                      {propBadge(p.statut)}
                      {p.suggere_par_ia && (
                        <span className="flex items-center gap-1 text-xs text-purple-400 bg-purple-500/10 border border-purple-500/20 px-2 py-0.5 rounded-full">
                          <Sparkles className="w-3 h-3" /> Suggestion auto
                        </span>
                      )}
                    </div>
                    <div className="grid grid-cols-2 gap-4 text-sm">
                      <div className="p-3 rounded-md bg-white dark:bg-slate-800">
                        <p className="text-xs text-gray-600 dark:text-gray-400 mb-1">Dates initiales</p>
                        <p className="text-slate-700 dark:text-slate-200">{fmt(p.date_debut_initiale)} → {fmt(p.date_fin_initiale)}</p>
                      </div>
                      <div className="p-3 rounded-md bg-asecna-blue/10 border border-asecna-blue/20">
                        <p className="text-xs text-asecna-blue mb-1">Dates proposées</p>
                        <p className="text-gray-900 dark:text-white font-medium">{fmt(p.date_debut_proposee)} → {fmt(p.date_fin_proposee)}</p>
                      </div>
                    </div>
                    {p.message_chef && (
                      <p className="mt-3 text-sm text-gray-600 dark:text-gray-400 italic">"{p.message_chef}"</p>
                    )}
                    <p className="mt-2 text-xs text-gray-600 dark:text-gray-400">
                      Décalage : <strong className="text-slate-700 dark:text-slate-200">+{p.decalage_jours} jour(s)</strong>
                    </p>
                  </div>
                  {p.statut === 'EN_ATTENTE' && (
                    <div className="flex flex-col gap-2">
                      <Btn variant="primary" size="sm" onClick={() => coulissementService.accepter(p.id).then(fetchAll)}>
                        <CheckCircle2 className="w-3.5 h-3.5" /> Accepter
                      </Btn>
                      <Btn variant="danger" size="sm" onClick={() => coulissementService.refuser(p.id, '').then(fetchAll)}>
                        <XCircle className="w-3.5 h-3.5" /> Refuser
                      </Btn>
                    </div>
                  )}
                </div>
              </Card>
            ))
          )}
        </div>
      )}

      {/* ─── Modal calcul suggestions ─────────────────────────────────────── */}
      <Modal open={!!calcModal} onClose={() => setCalcModal(null)} title="Suggestions de coulissement">
        {calcModal && (
          <div className="space-y-4">
            <div className="p-3 rounded-md bg-purple-500/10 border border-purple-500/20 flex items-center gap-2 text-sm text-purple-300">
              <Sparkles className="w-4 h-4 flex-shrink-0" />
              L'assistant analyse les disponibilités et propose des dates alternatives pour résoudre le conflit.
            </div>

            {calcLoading ? (
              <div className="flex flex-col items-center py-8 gap-3">
                <div className="w-10 h-10 rounded-full border-2 border-asecna-blue border-t-transparent animate-spin" />
                <p className="text-sm text-gray-600 dark:text-gray-400">Analyse en cours…</p>
              </div>
            ) : calcOptions.length === 0 ? (
              <div className="py-6 text-center text-gray-600 dark:text-gray-400 text-sm">
                Aucune option disponible ou conflit non lié à un congé.
              </div>
            ) : (
              <div className="space-y-2">
                <p className="text-xs text-gray-600 dark:text-gray-400 uppercase tracking-wider font-medium">Choisissez une option</p>
                {calcOptions.map((opt, i) => (
                  <button
                    key={i}
                    onClick={() => setSelectedOption(opt)}
                    className={`w-full flex items-center justify-between p-4 rounded-md border transition-all text-left ${
 selectedOption === opt
 ? 'border-asecna-blue bg-asecna-blue/10'
 : 'border-asecna-border bg-slate-50 dark:bg-slate-800 hover:bg-white dark:bg-slate-800'
 }`}
                  >
                    <div>
                      <p className="text-sm font-medium text-gray-900 dark:text-white">
                        Option {i + 1} — Décalage de +{opt.decalage_jours} jour(s)
                      </p>
                      <p className="text-xs text-gray-600 dark:text-gray-400 mt-0.5">
                        {fmt(opt.date_debut)} → {fmt(opt.date_fin)}
                      </p>
                    </div>
                    {selectedOption === opt && (
                      <ChevronRight className="w-4 h-4 text-asecna-blue" />
                    )}
                  </button>
                ))}
              </div>
            )}

            {selectedOption && (
              <Input
                label="Message pour l'employé (optionnel)"
                placeholder="Ex : Conflit avec l'absence de M. KOM en mission..."
                value={msgChef}
                onChange={e => setMsgChef(e.target.value)}
              />
            )}

            <div className="flex justify-end gap-2 pt-2">
              <Btn variant="secondary" onClick={() => setCalcModal(null)}>Annuler</Btn>
              <Btn
                variant="primary"
                onClick={handleProposer}
                disabled={!selectedOption || sendLoading}
              >
                <ArrowLeftRight className="w-4 h-4" />
                {sendLoading ? 'Envoi…' : 'Envoyer la proposition'}
              </Btn>
            </div>
          </div>
        )}
      </Modal>
    </div>
  )
}
