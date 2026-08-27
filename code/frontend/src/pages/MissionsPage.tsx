import { useEffect, useState } from 'react'
import { Briefcase, Plus, MapPin, Calendar, User, Check, Flag } from 'lucide-react'
import { missionsService, employeesService } from '../services/api'
import {
  PageHeader, Badge, Table, EmptyState, Btn, Modal, Input, Select,
} from '../components/ui'

interface Mission {
  id: number
  reference?: string
  objet: string
  employee_display?: string
  lieu_depart?: string
  lieu_arrivee: string
  date_debut: string
  date_fin: string
  statut: string
  moyen_transport?: string
  montant_avance?: number
}

function statutBadge(statut: string) {
  const map: Record<string, { label: string; v: 'amber' | 'green' | 'blue' | 'gray' | 'red' }> = {
    EN_ATTENTE: { label: 'En attente', v: 'amber' },
    VALIDEE:    { label: 'Validée',    v: 'green' },
    EN_COURS:   { label: 'En cours',   v: 'blue' },
    TERMINEE:   { label: 'Terminée',   v: 'green' },
    REFUSEE:    { label: 'Refusée',    v: 'red' },
    ANNULEE:    { label: 'Annulée',    v: 'red' },
    BROUILLON:  { label: 'Brouillon',  v: 'gray' },
  }
  const s = map[statut] ?? { label: statut, v: 'gray' as const }
  return <Badge label={s.label} variant={s.v} />
}

function fmt(d?: string) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' })
}

function apiError(e: unknown): string {
  const err = e as { response?: { data?: unknown }; message?: string }
  const data = err?.response?.data
  if (!data) return err?.message ?? 'Erreur inconnue'
  if (typeof data === 'string') return data
  try { return JSON.stringify(data) } catch { return String(data) }
}

const STATUT_TABS = [
  { key: '', label: 'Toutes' },
  { key: 'VALIDEE', label: 'À venir' },
  { key: 'EN_COURS', label: 'En cours' },
  { key: 'TERMINEE', label: 'Terminées' },
]

interface AgentLite { id: number; matricule: string; nom_complet: string }

interface CreateForm {
  employee: string
  objet: string
  lieu_depart: string
  lieu_arrivee: string
  date_debut: string
  date_fin: string
  moyen_transport: string
}

export default function MissionsPage() {
  const [missions, setMissions] = useState<Mission[]>([])
  const [allMissions, setAllMissions] = useState<Mission[]>([])
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('')
  const [showCreate, setShowCreate] = useState(false)
  const [employees, setEmployees] = useState<AgentLite[]>([])
  const [form, setForm] = useState<CreateForm>({
    employee: '', objet: '', lieu_depart: '', lieu_arrivee: '',
    date_debut: '', date_fin: '', moyen_transport: 'AVION',
  })
  const [saving, setSaving] = useState(false)
  const [errMsg, setErrMsg] = useState('')
  const [rowBusyId, setRowBusyId] = useState<number | null>(null)

  useEffect(() => {
    employeesService.list({ page_size: 200 })
      .then(r => {
        const d = r.data
        setEmployees(Array.isArray(d) ? d : (d?.results ?? []))
      })
      .catch(() => setEmployees([]))
  }, [])

  const fetchList = () => {
    setLoading(true)
    const params: Record<string, string | number> = {}
    if (activeTab) params.statut = activeTab
    missionsService.list(params)
      .then(r => {
        const d = r.data
        setMissions(Array.isArray(d) ? d : (d?.results ?? []))
      })
      .catch(() => setMissions([]))
      .finally(() => setLoading(false))

    missionsService.list()
      .then(r => {
        const d = r.data
        setAllMissions(Array.isArray(d) ? d : (d?.results ?? []))
      })
      .catch(() => {})
  }

  useEffect(() => { fetchList() }, [activeTab])

  const handleCreate = async () => {
    setErrMsg('')
    if (!form.employee) { setErrMsg("Vous devez choisir l'agent qui part en mission."); return }
    if (!form.objet) { setErrMsg("L'objet de la mission est requis."); return }
    if (!form.lieu_arrivee) { setErrMsg('La destination est requise.'); return }
    if (!form.date_debut || !form.date_fin) { setErrMsg('Les dates de début et fin sont requises.'); return }

    setSaving(true)
    try {
      await missionsService.create({
        employee: parseInt(form.employee),
        motif: form.objet,
        lieu: form.lieu_arrivee,
        date_debut: form.date_debut,
        date_fin: form.date_fin,
        statut: 'validee',
      })
      setShowCreate(false)
      setForm({
        employee: '', objet: '', lieu_depart: '', lieu_arrivee: '',
        date_debut: '', date_fin: '', moyen_transport: 'AVION',
      })
      fetchList()
    } catch (e) {
      setErrMsg(apiError(e))
    } finally { setSaving(false) }
  }

  const handleValider = async (m: Mission) => {
    setRowBusyId(m.id)
    try {
      await missionsService.valider(m.id)
      fetchList()
    } catch (e) {
      /* interceptor axios affiche la modale professionnelle */
    } finally { setRowBusyId(null) }
  }

  const handleTerminer = async (m: Mission) => {
    setRowBusyId(m.id)
    try {
      await missionsService.terminer(m.id)
      fetchList()
    } catch (e) {
      /* interceptor axios affiche la modale */
    } finally { setRowBusyId(null) }
  }

  const enCours = allMissions.filter(m => m.statut === 'EN_COURS').length

  return (
    <div className="p-6 lg:p-8 min-h-full">
      <PageHeader
        title="Missions"
        subtitle="Ordres de mission"
        action={
          <Btn variant="primary" onClick={() => { setErrMsg(''); setShowCreate(true) }}>
            <Plus className="w-4 h-4" /> Nouvelle mission
          </Btn>
        }
      />

      {/* Summary cards */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        {[
          { label: 'En cours', value: enCours, color: 'text-blue-400', bg: 'bg-blue-500/10 border-blue-500/20' },
          { label: 'À venir', value: allMissions.filter(m => m.statut === 'VALIDEE').length, color: 'text-amber-400', bg: 'bg-amber-500/10 border-amber-500/20' },
          { label: 'Terminées', value: allMissions.filter(m => m.statut === 'TERMINEE').length, color: 'text-green-400', bg: 'bg-green-500/10 border-green-500/20' },
        ].map(({ label, value, color, bg }) => (
          <div key={label} className={`p-4 rounded-md border ${bg} text-center`}>
            <p className={`text-2xl font-bold ${color}`}>{value}</p>
            <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">{label}</p>
          </div>
        ))}
      </div>

      {/* Tabs */}
      <div className="flex gap-1 p-1 bg-white dark:bg-slate-800 rounded-md w-fit mb-6 border border-slate-200 dark:border-slate-700">
        {STATUT_TABS.map(tab => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`px-4 py-2 rounded-md text-sm font-medium transition-all ${
              activeTab === tab.key
                ? 'bg-blue-600 text-white shadow'
                : 'text-slate-600 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <Table
        headers={['Référence', 'Objet', 'Agent', 'Destination', 'Période', 'Statut', 'Actions']}
        loading={loading}
      >
        {missions.length === 0 && !loading ? (
          <tr>
            <td colSpan={7}>
              <EmptyState icon={Briefcase} title="Aucune mission" subtitle="Les ordres de mission apparaîtront ici" />
            </td>
          </tr>
        ) : (
          missions.map(m => (
            <tr key={m.id} className="border-t border-slate-100 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-900/40 transition-colors">
              <td className="px-4 py-3">
                <span className="font-mono text-xs text-blue-700 dark:text-blue-300 bg-blue-100 dark:bg-blue-900/30 px-2 py-1 rounded">
                  {m.reference ?? `#${m.id}`}
                </span>
              </td>
              <td className="px-4 py-3">
                <p className="text-sm text-slate-900 dark:text-white font-medium max-w-xs truncate">{m.objet}</p>
              </td>
              <td className="px-4 py-3">
                <div className="flex items-center gap-2">
                  <User className="w-3.5 h-3.5 text-slate-500 dark:text-slate-400" />
                  <span className="text-sm text-slate-700 dark:text-slate-200">{m.employee_display ?? '—'}</span>
                </div>
              </td>
              <td className="px-4 py-3">
                <div className="flex items-center gap-1.5 text-sm text-slate-700 dark:text-slate-200">
                  <MapPin className="w-3.5 h-3.5 text-slate-500 dark:text-slate-400" />
                  {m.lieu_depart && <span className="text-slate-500 dark:text-slate-400">{m.lieu_depart} →</span>}
                  <span>{m.lieu_arrivee}</span>
                </div>
              </td>
              <td className="px-4 py-3">
                <div className="flex items-center gap-1.5 text-xs text-slate-500 dark:text-slate-400">
                  <Calendar className="w-3 h-3" />
                  <span>{fmt(m.date_debut)}</span>
                  <span>→</span>
                  <span>{fmt(m.date_fin)}</span>
                </div>
              </td>
              <td className="px-4 py-3">{statutBadge(m.statut)}</td>
              <td className="px-4 py-3">
                <div className="flex items-center gap-1">
                  {m.statut === 'EN_ATTENTE' && (
                    <Btn variant="success" size="sm" onClick={() => handleValider(m)} disabled={rowBusyId === m.id}>
                      <Check className="w-3.5 h-3.5" /> Valider
                    </Btn>
                  )}
                  {m.statut === 'EN_COURS' && (
                    <Btn variant="primary" size="sm" onClick={() => handleTerminer(m)} disabled={rowBusyId === m.id}>
                      <Flag className="w-3.5 h-3.5" /> Terminer
                    </Btn>
                  )}
                  {m.statut !== 'EN_ATTENTE' && m.statut !== 'EN_COURS' && (
                    <span className="text-xs text-slate-400">—</span>
                  )}
                </div>
              </td>
            </tr>
          ))
        )}
      </Table>

      {/* Create Modal */}
      <Modal
        open={showCreate}
        onClose={() => setShowCreate(false)}
        title="Nouvelle mission"
        footer={
          <>
            <Btn variant="secondary" onClick={() => setShowCreate(false)}>Annuler</Btn>
            <Btn variant="primary" onClick={handleCreate} disabled={saving}>
              {saving ? 'Création...' : 'Créer la mission'}
            </Btn>
          </>
        }
      >
        <div className="space-y-3">
          {errMsg && (
            <div className="p-2.5 rounded-md bg-red-50 border border-red-200 dark:bg-red-900/20 dark:border-red-800 text-red-700 dark:text-red-300 text-xs">
              {errMsg}
            </div>
          )}
          <Select
            label="Agent en mission *"
            value={form.employee}
            onChange={v => setForm(f => ({ ...f, employee: v }))}
            placeholder="— Choisir un agent —"
            options={employees.map(e => ({
              value: String(e.id),
              label: `${e.matricule} — ${e.nom_complet}`,
            }))}
          />
          <Input
            label="Objet de la mission *"
            placeholder="Ex : Inspection technique du radar de Douala"
            value={form.objet}
            onChange={v => setForm(f => ({ ...f, objet: v }))}
          />
          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Lieu de départ"
              placeholder="Yaoundé"
              value={form.lieu_depart}
              onChange={v => setForm(f => ({ ...f, lieu_depart: v }))}
            />
            <Input
              label="Destination *"
              placeholder="Douala"
              value={form.lieu_arrivee}
              onChange={v => setForm(f => ({ ...f, lieu_arrivee: v }))}
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Date de début *"
              type="date"
              value={form.date_debut}
              onChange={v => setForm(f => ({ ...f, date_debut: v }))}
            />
            <Input
              label="Date de fin *"
              type="date"
              value={form.date_fin}
              onChange={v => setForm(f => ({ ...f, date_fin: v }))}
            />
          </div>
          <Select
            label="Moyen de transport"
            value={form.moyen_transport}
            onChange={v => setForm(f => ({ ...f, moyen_transport: v }))}
            options={[
              { value: 'AVION',    label: 'Avion' },
              { value: 'VEHICULE', label: 'Véhicule de service' },
              { value: 'TRAIN',    label: 'Train' },
              { value: 'AUTRE',    label: 'Autre' },
            ]}
          />
        </div>
      </Modal>
    </div>
  )
}
