import { useEffect, useState } from 'react'
import { CalendarDays, Plus, Check, X } from 'lucide-react'
import { congesService, employeesService } from '../services/api'
import {
  PageHeader, Badge, Table, EmptyState, Btn, Modal, Input, Select, Textarea,
} from '../components/ui'

interface LeaveRequest {
  id: number
  employee?: number
  employee_display?: string
  employee_nom?: string
  leave_type?: number
  type_conge_display?: string
  date_debut: string
  date_fin: string
  nb_jours?: number
  statut: string
  motif?: string
}

interface LeaveType {
  id: number
  code: string
  libelle: string
}

interface AgentLite {
  id: number
  matricule: string
  nom_complet: string
}

const STATUT_TABS = [
  { key: '', label: 'Tous' },
  { key: 'EN_ATTENTE_CHEF', label: 'En attente' },
  { key: 'VALIDEE', label: 'À venir' },
  { key: 'EN_CONGE', label: 'En cours' },
  { key: 'TERMINEE', label: 'Terminés' },
  { key: 'REJETEE', label: 'Rejetés' },
]

function statutBadge(statut: string) {
  const map: Record<string, { label: string; v: 'green' | 'amber' | 'red' | 'blue' | 'gray' }> = {
    EN_ATTENTE_CHEF: { label: 'En attente', v: 'amber' },
    VALIDEE:         { label: 'Validé',     v: 'green' },
    EN_CONGE:        { label: 'En cours',   v: 'blue' },
    TERMINEE:        { label: 'Terminé',    v: 'gray' },
    REJETEE:         { label: 'Rejeté',     v: 'red' },
  }
  const m = map[statut] ?? { label: statut, v: 'gray' as const }
  return <Badge label={m.label} variant={m.v} />
}

function fmtDate(iso: string) {
  if (!iso) return '—'
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return iso
  return d.toLocaleDateString('fr-FR', { day: '2-digit', month: '2-digit', year: 'numeric' })
}

function apiError(e: unknown): string {
  const err = e as { response?: { data?: unknown }; message?: string }
  const data = err?.response?.data
  if (!data) return err?.message ?? 'Erreur inconnue'
  if (typeof data === 'string') return data
  try { return JSON.stringify(data) } catch { return String(data) }
}

export default function CongesPage() {
  const [conges, setConges] = useState<LeaveRequest[]>([])
  const [tab, setTab] = useState('')
  const [loading, setLoading] = useState(true)

  // Modals
  const [showCreate, setShowCreate] = useState(false)
  const [refuseTarget, setRefuseTarget] = useState<LeaveRequest | null>(null)
  const [employees, setEmployees] = useState<AgentLite[]>([])
  const [leaveTypes, setLeaveTypes] = useState<LeaveType[]>([])

  const [form, setForm] = useState({
    employee: '', leave_type: '', date_debut: '', date_fin: '', motif: '',
  })
  const [refuseMotif, setRefuseMotif] = useState('')
  const [saving, setSaving] = useState(false)
  const [errMsg, setErrMsg] = useState('')
  const [rowBusyId, setRowBusyId] = useState<number | null>(null)

  const loadConges = () => {
    setLoading(true)
    congesService.list(tab ? { statut: tab } : undefined)
      .then(r => setConges(r.data?.results ?? r.data ?? []))
      .catch(() => setConges([]))
      .finally(() => setLoading(false))
  }

  useEffect(() => { loadConges() }, [tab])

  // Charger les employees et leave types une seule fois
  useEffect(() => {
    employeesService.list({ page_size: 200 })
      .then(r => {
        const d = r.data
        setEmployees(Array.isArray(d) ? d : (d?.results ?? []))
      })
      .catch(() => setEmployees([]))
    congesService.types()
      .then(r => {
        const d = r.data
        setLeaveTypes(Array.isArray(d) ? d : (d?.results ?? []))
      })
      .catch(() => setLeaveTypes([]))
  }, [])

  const openCreate = () => {
    setErrMsg('')
    setForm({ employee: '', leave_type: '', date_debut: '', date_fin: '', motif: '' })
    setShowCreate(true)
  }

  const submitCreate = async () => {
    setErrMsg('')
    if (!form.employee) { setErrMsg('Choisissez un employé.'); return }
    if (!form.leave_type) { setErrMsg('Choisissez un type de congé.'); return }
    if (!form.date_debut || !form.date_fin) { setErrMsg('Renseignez les dates.'); return }
    setSaving(true)
    try {
      await congesService.create({
        employee: parseInt(form.employee),
        leave_type: parseInt(form.leave_type),
        date_debut: form.date_debut,
        date_fin: form.date_fin,
        motif: form.motif,
      })
      setShowCreate(false)
      loadConges()
    } catch (e) {
      setErrMsg(apiError(e))
    } finally { setSaving(false) }
  }

  const handleValider = async (c: LeaveRequest) => {
    setRowBusyId(c.id)
    try {
      await congesService.valider(c.id, '')
      loadConges()
    } catch (_e) {
      // Le message d'erreur (conflit d'effectif, etc.) est deja affiche
      // automatiquement par la modale professionnelle via l'intercepteur axios.
    } finally { setRowBusyId(null) }
  }

  const openRefuse = (c: LeaveRequest) => {
    setErrMsg('')
    setRefuseMotif('')
    setRefuseTarget(c)
  }

  const submitRefuse = async () => {
    if (!refuseTarget) return
    if (!refuseMotif.trim()) { setErrMsg('Le motif est requis.'); return }
    setSaving(true); setErrMsg('')
    try {
      await congesService.refuser(refuseTarget.id, refuseMotif.trim())
      setRefuseTarget(null)
      loadConges()
    } catch (e) {
      setErrMsg(apiError(e))
    } finally { setSaving(false) }
  }

  return (
    <div className="p-6 lg:p-8 max-w-7xl mx-auto">
      <PageHeader
        title="Gestion des congés"
        subtitle="Demandes des agents et validations"
        action={
          <Btn variant="primary" size="sm" onClick={openCreate}>
            <Plus className="w-4 h-4" /> Nouvelle demande
          </Btn>
        }
      />

      {/* Tabs */}
      <div className="flex flex-wrap gap-2 mb-4">
        {STATUT_TABS.map(t => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
              tab === t.key
                ? 'bg-blue-600 text-white'
                : 'bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-700 border border-slate-200 dark:border-slate-700'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {loading ? (
        <p className="text-sm text-slate-500 dark:text-slate-400">Chargement...</p>
      ) : conges.length === 0 ? (
        <EmptyState icon={CalendarDays} title="Aucun congé" subtitle="Aucune demande dans cette catégorie." />
      ) : (
        <Table headers={['#', 'Employé', 'Type', 'Période', 'Jours', 'Statut', 'Actions']}>
          {conges.map(c => (
            <tr key={c.id} className="border-t border-slate-100 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-900/40 text-sm">
              <td className="px-4 py-3 text-xs font-mono text-slate-500 dark:text-slate-400">#{c.id}</td>
              <td className="px-4 py-3 font-medium text-slate-900 dark:text-slate-100">
                {c.employee_display ?? c.employee_nom ?? '—'}
              </td>
              <td className="px-4 py-3 text-slate-600 dark:text-slate-300">{c.type_conge_display ?? '—'}</td>
              <td className="px-4 py-3 text-slate-600 dark:text-slate-300 text-xs">
                {fmtDate(c.date_debut)} → {fmtDate(c.date_fin)}
              </td>
              <td className="px-4 py-3 text-slate-700 dark:text-slate-200 font-semibold">{c.nb_jours ?? '—'}</td>
              <td className="px-4 py-3">{statutBadge(c.statut)}</td>
              <td className="px-4 py-3">
                {c.statut === 'EN_ATTENTE_CHEF' ? (
                  <div className="flex items-center gap-1">
                    <Btn
                      variant="success"
                      size="sm"
                      onClick={() => handleValider(c)}
                      disabled={rowBusyId === c.id}
                    >
                      <Check className="w-3.5 h-3.5" /> Valider
                    </Btn>
                    <Btn
                      variant="danger"
                      size="sm"
                      onClick={() => openRefuse(c)}
                      disabled={rowBusyId === c.id}
                    >
                      <X className="w-3.5 h-3.5" /> Refuser
                    </Btn>
                  </div>
                ) : (
                  <span className="text-xs text-slate-400">—</span>
                )}
              </td>
            </tr>
          ))}
        </Table>
      )}

      {/* Modal NOUVELLE DEMANDE */}
      <Modal
        open={showCreate}
        onClose={() => setShowCreate(false)}
        title="Nouvelle demande de congé"
        footer={
          <>
            <Btn variant="secondary" onClick={() => setShowCreate(false)}>Annuler</Btn>
            <Btn variant="primary" onClick={submitCreate} disabled={saving}>
              {saving ? 'Envoi...' : 'Envoyer'}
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
            label="Employé *"
            value={form.employee}
            onChange={v => setForm(f => ({ ...f, employee: v }))}
            placeholder="— Choisir un employé —"
            options={employees.map(e => ({
              value: String(e.id),
              label: `${e.matricule} — ${e.nom_complet}`,
            }))}
          />
          <Select
            label="Type de congé *"
            value={form.leave_type}
            onChange={v => setForm(f => ({ ...f, leave_type: v }))}
            placeholder="— Choisir un type —"
            options={leaveTypes.map(t => ({
              value: String(t.id),
              label: t.libelle,
            }))}
          />
          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Date de début *"
              type="date"
              value={form.date_debut}
              onChange={v => {
                // Auto-calcul de la date de fin = 30 jours ouvrés
                // (lundi-vendredi) a partir de la date de debut.
                // Weekends non decomptes — Code du travail camerounais.
                let newFin = ''
                if (v) {
                  const start = new Date(v)
                  let d = new Date(start)
                  let count = 0
                  while (true) {
                    const w = d.getDay()
                    if (w >= 1 && w <= 5) {
                      count++
                      if (count === 30) break
                    }
                    d = new Date(d.getTime() + 86400000)
                  }
                  newFin = d.toISOString().slice(0, 10)
                }
                setForm(f => ({ ...f, date_debut: v, date_fin: newFin }))
              }}
            />
            <Input
              label="Date de fin *"
              type="date"
              value={form.date_fin}
              onChange={v => setForm(f => ({ ...f, date_fin: v }))}
            />
          </div>
          <p className="text-xs text-amber-700 dark:text-amber-400 -mt-2">
            Congé annuel : 30 jours ouvrés (lundi–vendredi). Les weekends ne
            sont pas décomptés.
          </p>
          <Textarea
            label="Motif"
            rows={3}
            value={form.motif}
            onChange={v => setForm(f => ({ ...f, motif: v }))}
            placeholder="Précisez le motif de la demande..."
          />
        </div>
      </Modal>

      {/* Modal REFUSER */}
      <Modal
        open={!!refuseTarget}
        onClose={() => setRefuseTarget(null)}
        title="Refuser la demande"
        footer={
          <>
            <Btn variant="secondary" onClick={() => setRefuseTarget(null)}>Annuler</Btn>
            <Btn variant="danger" onClick={submitRefuse} disabled={saving}>
              {saving ? 'Envoi...' : 'Refuser'}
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
          {refuseTarget && (
            <p className="text-sm text-slate-700 dark:text-slate-300">
              Demande #{refuseTarget.id} — <strong>{refuseTarget.employee_display ?? refuseTarget.employee_nom}</strong>
              <br />
              <span className="text-xs text-slate-500 dark:text-slate-400">
                {fmtDate(refuseTarget.date_debut)} → {fmtDate(refuseTarget.date_fin)}
              </span>
            </p>
          )}
          <Textarea
            label="Motif du refus *"
            rows={3}
            value={refuseMotif}
            onChange={setRefuseMotif}
            placeholder="Expliquez pourquoi la demande est refusée..."
          />
        </div>
      </Modal>
    </div>
  )
}
