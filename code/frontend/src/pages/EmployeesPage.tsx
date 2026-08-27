import { useEffect, useState } from 'react'
import { Users, Pencil, Trash2, Eye, Plus, Clock, RotateCcw } from 'lucide-react'
import { employeesService, heuresService } from '../services/api'
import { useAuth } from '../contexts/AuthContext'
import {
  PageHeader, Badge, Table, EmptyState, Btn, Modal, Input,
} from '../components/ui'

interface HeuresResume {
  employee_id: number
  effectuees: number
  theoriques: number
  override: boolean
}

interface Employee {
  id: number
  matricule: string
  nom: string
  prenom: string
  nom_complet: string
  email: string
  telephone?: string
  poste?: string
  categorie_display?: string
  unite_display?: string
  regime_travail?: string
  regime_travail_display?: string
  date_embauche?: string
  statut?: string
  role_display?: string
  is_active?: boolean
}

function statutBadge(statut?: string) {
  if (!statut) return <Badge label="—" variant="gray" />
  const map: Record<string, { label: string; v: 'green' | 'amber' | 'red' | 'gray' | 'blue' }> = {
    ACTIF:    { label: 'Actif',    v: 'green' },
    CONGE:    { label: 'En congé', v: 'amber' },
    MISSION:  { label: 'Mission',  v: 'blue' },
    MALADIE:  { label: 'Maladie',  v: 'red' },
    ABSENT:   { label: 'Absent',   v: 'red' },
    INACTIF:  { label: 'Inactif',  v: 'gray' },
  }
  const m = map[statut] ?? { label: statut, v: 'gray' as const }
  return <Badge label={m.label} variant={m.v} />
}

function roleBadge(role?: string) {
  if (!role) return <Badge label="—" variant="gray" />
  const v = role.toLowerCase().includes('chef') ? 'blue' :
            role.toLowerCase().includes('admin') ? 'red' : 'gray'
  return <Badge label={role} variant={v as 'blue' | 'red' | 'gray'} />
}

function regimeBadge(regime?: string, display?: string) {
  const code = (regime ?? '').toUpperCase()
  const label = display ?? (code === 'QUART' ? 'Quart' : code === 'BUREAU' ? 'Bureau' : '—')
  const cls = code === 'QUART'
    ? 'bg-purple-50 text-purple-700 border-purple-200 dark:bg-purple-900/30 dark:text-purple-300 dark:border-purple-700'
    : code === 'BUREAU'
      ? 'bg-sky-50 text-sky-700 border-sky-200 dark:bg-sky-900/30 dark:text-sky-300 dark:border-sky-700'
      : 'bg-slate-100 text-slate-600 border-slate-200 dark:bg-slate-800 dark:text-slate-400 dark:border-slate-600'
  return (
    <span className={`inline-flex items-center px-1.5 py-0.5 text-[10px] font-semibold rounded border ${cls}`}>
      {label}
    </span>
  )
}

function fmtDate(iso?: string) {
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

export default function EmployeesPage() {
  const { user } = useAuth()
  const isChef = !!user && (user.role === 'CHEF_UNITE' || user.role_display?.toLowerCase().includes('chef'))

  const [employees, setEmployees] = useState<Employee[]>([])
  const [heures, setHeures] = useState<Record<number, HeuresResume>>({})
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')

  // Modals
  const [viewEmp, setViewEmp] = useState<Employee | null>(null)
  const [editEmp, setEditEmp] = useState<Employee | null>(null)
  const [deleteEmp, setDeleteEmp] = useState<Employee | null>(null)
  const [showCreate, setShowCreate] = useState(false)
  const [heuresEmp, setHeuresEmp] = useState<Employee | null>(null)
  const [heuresForm, setHeuresForm] = useState({ heures_effectuees: '', commentaire: '' })

  // Formulaires
  const [editForm, setEditForm] = useState({ email: '', telephone: '', poste: '' })
  const [createForm, setCreateForm] = useState({
    matricule: '', nom: '', prenom: '', email: '', telephone: '', poste: '',
  })
  const [saving, setSaving] = useState(false)
  const [errMsg, setErrMsg] = useState('')

  const loadEmployees = () => {
    setLoading(true)
    employeesService.list()
      .then(r => {
        const list = r.data?.results ?? r.data ?? []
        setEmployees(list)
      })
      .catch(() => setEmployees([]))
      .finally(() => setLoading(false))
  }

  const loadHeures = () => {
    heuresService.resume()
      .then(r => {
        const list: HeuresResume[] = r.data ?? []
        const map: Record<number, HeuresResume> = {}
        list.forEach(h => { map[h.employee_id] = h })
        setHeures(map)
      })
      .catch(() => setHeures({}))
  }

  useEffect(() => { loadEmployees(); loadHeures() }, [])

  const openHeures = (emp: Employee) => {
    setErrMsg('')
    const h = heures[emp.id]
    setHeuresForm({
      heures_effectuees: h ? h.effectuees.toString() : '',
      commentaire: '',
    })
    setHeuresEmp(emp)
  }

  const submitHeures = async () => {
    if (!heuresEmp) return
    const val = parseFloat(heuresForm.heures_effectuees)
    if (Number.isNaN(val) || val < 0 || val > 168) {
      setErrMsg('Valeur invalide (0 à 168 heures).')
      return
    }
    setSaving(true); setErrMsg('')
    try {
      await heuresService.updateAgent(heuresEmp.id, val, heuresForm.commentaire)
      setHeuresEmp(null)
      loadHeures()
    } catch (e) {
      setErrMsg(apiError(e))
    } finally { setSaving(false) }
  }

  const resetHeures = async () => {
    if (!heuresEmp) return
    setSaving(true); setErrMsg('')
    try {
      await heuresService.resetAgent(heuresEmp.id)
      setHeuresEmp(null)
      loadHeures()
    } catch (e) {
      setErrMsg(apiError(e))
    } finally { setSaving(false) }
  }

  const openEdit = (emp: Employee) => {
    setErrMsg('')
    setEditForm({
      email: emp.email ?? '',
      telephone: emp.telephone ?? '',
      poste: emp.poste ?? '',
    })
    setEditEmp(emp)
  }

  const submitEdit = async () => {
    if (!editEmp) return
    setSaving(true); setErrMsg('')
    try {
      await employeesService.update(editEmp.id, editForm)
      setEditEmp(null)
      loadEmployees()
    } catch (e) {
      setErrMsg(apiError(e))
    } finally { setSaving(false) }
  }

  const submitDeactivate = async () => {
    if (!deleteEmp) return
    setSaving(true); setErrMsg('')
    try {
      await employeesService.update(deleteEmp.id, { is_active: false })
      setDeleteEmp(null)
      loadEmployees()
    } catch (e) {
      setErrMsg(apiError(e))
    } finally { setSaving(false) }
  }

  const openCreate = () => {
    setErrMsg('')
    setCreateForm({ matricule: '', nom: '', prenom: '', email: '', telephone: '', poste: '' })
    setShowCreate(true)
  }

  const submitCreate = async () => {
    setErrMsg('')
    if (!createForm.matricule.trim()) { setErrMsg('Le matricule est requis.'); return }
    if (!createForm.nom.trim() || !createForm.prenom.trim()) { setErrMsg('Nom et prénom sont requis.'); return }
    setSaving(true)
    try {
      await employeesService.create(createForm)
      setShowCreate(false)
      loadEmployees()
    } catch (e) {
      setErrMsg(apiError(e))
    } finally { setSaving(false) }
  }

  const filtered = employees.filter(e =>
    !search ||
    e.nom_complet.toLowerCase().includes(search.toLowerCase()) ||
    e.matricule.toLowerCase().includes(search.toLowerCase())
  )

  return (
    <div className="p-6 lg:p-8 max-w-7xl mx-auto">
      <PageHeader
        title="Effectifs"
        subtitle="Annuaire des agents de l'unité"
        action={
          <Btn variant="primary" size="sm" onClick={openCreate}>
            <Plus className="w-4 h-4" /> Nouvel employé
          </Btn>
        }
      />

      {/* Barre recherche */}
      <div className="mb-4 flex gap-3">
        <input
          type="search"
          value={search}
          onChange={e => setSearch(e.target.value)}
          placeholder="Rechercher par nom ou matricule..."
          className="flex-1 px-3 py-2 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-blue-500/40 outline-none text-sm"
        />
      </div>

      {loading ? (
        <p className="text-sm text-slate-500 dark:text-slate-400">Chargement...</p>
      ) : filtered.length === 0 ? (
        <EmptyState icon={Users} title="Aucun employé" subtitle="Vérifiez la connexion au backend." />
      ) : (
        <Table headers={['Employé', 'Heures', 'Matricule', 'Email', 'Rôle', 'Statut', 'Actions']}>
          {filtered.map(emp => {
            const h = heures[emp.id]
            const pct = h && h.theoriques > 0 ? (h.effectuees / h.theoriques) * 100 : 0
            const hColor = pct >= 95 ? 'text-green-600 dark:text-green-400'
                         : pct >= 80 ? 'text-amber-600 dark:text-amber-400'
                         : 'text-red-600 dark:text-red-400'
            return (
            <tr key={emp.id} className="border-t border-slate-100 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-900/40">
              <td className="px-4 py-3">
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-full bg-blue-600 text-white flex items-center justify-center text-xs font-bold flex-shrink-0">
                    {emp.prenom?.[0]}{emp.nom?.[0]}
                  </div>
                  <div className="flex flex-col gap-0.5">
                    <span className="text-sm font-medium text-slate-900 dark:text-slate-100 leading-tight">{emp.nom_complet}</span>
                    <div>{regimeBadge(emp.regime_travail, emp.regime_travail_display)}</div>
                  </div>
                </div>
              </td>
              <td className="px-4 py-3">
                {h ? (
                  <div className="flex items-center gap-1.5">
                    <Clock className={`w-3.5 h-3.5 ${hColor}`} />
                    <span className={`text-sm font-semibold ${hColor}`}>
                      {h.effectuees}h
                    </span>
                    <span className="text-xs text-slate-500 dark:text-slate-400">
                      / {h.theoriques}h
                    </span>
                    {h.override && (
                      <span className="ml-1 px-1.5 py-0.5 text-[9px] font-bold rounded bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300">
                        M
                      </span>
                    )}
                  </div>
                ) : (
                  <span className="text-xs text-slate-400 dark:text-slate-500">—</span>
                )}
              </td>
              <td className="px-4 py-3 text-xs font-mono text-slate-600 dark:text-slate-400">{emp.matricule}</td>
              <td className="px-4 py-3 text-sm text-slate-600 dark:text-slate-300">{emp.email}</td>
              <td className="px-4 py-3">{roleBadge(emp.role_display)}</td>
              <td className="px-4 py-3">{statutBadge(emp.statut)}</td>
              <td className="px-4 py-3">
                <div className="flex items-center gap-1">
                  <button
                    onClick={() => setViewEmp(emp)}
                    className="p-1.5 rounded hover:bg-slate-100 dark:hover:bg-slate-700 text-slate-500 hover:text-blue-600"
                    title="Voir"
                  >
                    <Eye className="w-4 h-4" />
                  </button>
                  {isChef && (
                    <button
                      onClick={() => openHeures(emp)}
                      className="p-1.5 rounded hover:bg-slate-100 dark:hover:bg-slate-700 text-slate-500 hover:text-indigo-600"
                      title="Ajuster les heures"
                    >
                      <Clock className="w-4 h-4" />
                    </button>
                  )}
                  <button
                    onClick={() => openEdit(emp)}
                    className="p-1.5 rounded hover:bg-slate-100 dark:hover:bg-slate-700 text-slate-500 hover:text-amber-600"
                    title="Modifier"
                  >
                    <Pencil className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => { setErrMsg(''); setDeleteEmp(emp) }}
                    className="p-1.5 rounded hover:bg-red-50 dark:hover:bg-red-900/20 text-slate-500 hover:text-red-600"
                    title="Désactiver"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </td>
            </tr>
            )
          })}
        </Table>
      )}

      {/* Modal DETAILS */}
      <Modal
        open={!!viewEmp}
        onClose={() => setViewEmp(null)}
        title="Détails de l'employé"
        footer={<Btn variant="secondary" onClick={() => setViewEmp(null)}>Fermer</Btn>}
      >
        {viewEmp && (
          <div className="space-y-3 text-sm">
            <div className="flex items-center gap-3 pb-3 border-b border-slate-200 dark:border-slate-700">
              <div className="w-12 h-12 rounded-full bg-blue-600 text-white flex items-center justify-center text-base font-bold">
                {viewEmp.prenom?.[0]}{viewEmp.nom?.[0]}
              </div>
              <div>
                <p className="font-semibold text-slate-900 dark:text-slate-100">{viewEmp.nom_complet}</p>
                <p className="text-xs font-mono text-slate-500 dark:text-slate-400">{viewEmp.matricule}</p>
              </div>
              <div className="ml-auto">{statutBadge(viewEmp.statut)}</div>
            </div>
            <dl className="grid grid-cols-3 gap-y-2 gap-x-3">
              <dt className="text-slate-500 dark:text-slate-400">Email</dt>
              <dd className="col-span-2 text-slate-900 dark:text-slate-100">{viewEmp.email || '—'}</dd>

              <dt className="text-slate-500 dark:text-slate-400">Téléphone</dt>
              <dd className="col-span-2 text-slate-900 dark:text-slate-100">{viewEmp.telephone || '—'}</dd>

              <dt className="text-slate-500 dark:text-slate-400">Poste</dt>
              <dd className="col-span-2 text-slate-900 dark:text-slate-100">{viewEmp.poste || '—'}</dd>

              <dt className="text-slate-500 dark:text-slate-400">Unité</dt>
              <dd className="col-span-2 text-slate-900 dark:text-slate-100">{viewEmp.unite_display || '—'}</dd>

              <dt className="text-slate-500 dark:text-slate-400">Catégorie</dt>
              <dd className="col-span-2 text-slate-900 dark:text-slate-100">{viewEmp.categorie_display || '—'}</dd>

              <dt className="text-slate-500 dark:text-slate-400">Régime</dt>
              <dd className="col-span-2 text-slate-900 dark:text-slate-100">{viewEmp.regime_travail_display || viewEmp.regime_travail || '—'}</dd>

              <dt className="text-slate-500 dark:text-slate-400">Date d'embauche</dt>
              <dd className="col-span-2 text-slate-900 dark:text-slate-100">{fmtDate(viewEmp.date_embauche)}</dd>

              <dt className="text-slate-500 dark:text-slate-400">Rôle</dt>
              <dd className="col-span-2 text-slate-900 dark:text-slate-100">{viewEmp.role_display || '—'}</dd>
            </dl>
          </div>
        )}
      </Modal>

      {/* Modal MODIFIER */}
      <Modal
        open={!!editEmp}
        onClose={() => setEditEmp(null)}
        title={editEmp ? `Modifier ${editEmp.nom_complet}` : ''}
        footer={
          <>
            <Btn variant="secondary" onClick={() => setEditEmp(null)}>Annuler</Btn>
            <Btn variant="primary" onClick={submitEdit} disabled={saving}>
              {saving ? 'Enregistrement...' : 'Enregistrer'}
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
          <Input label="Email" type="email" value={editForm.email} onChange={v => setEditForm(f => ({ ...f, email: v }))} />
          <Input label="Téléphone" value={editForm.telephone} onChange={v => setEditForm(f => ({ ...f, telephone: v }))} />
          <Input label="Poste / Fonction" value={editForm.poste} onChange={v => setEditForm(f => ({ ...f, poste: v }))} />
          <p className="text-xs text-slate-500 dark:text-slate-400">
            L'unité et la catégorie ne sont pas modifiables ici (contactez la RH).
          </p>
        </div>
      </Modal>

      {/* Modal DESACTIVER */}
      <Modal
        open={!!deleteEmp}
        onClose={() => setDeleteEmp(null)}
        title="Désactiver l'employé"
        footer={
          <>
            <Btn variant="secondary" onClick={() => setDeleteEmp(null)}>Annuler</Btn>
            <Btn variant="danger" onClick={submitDeactivate} disabled={saving}>
              {saving ? 'Désactivation...' : 'Désactiver'}
            </Btn>
          </>
        }
      >
        {deleteEmp && (
          <div className="space-y-3 text-sm">
            {errMsg && (
              <div className="p-2.5 rounded-md bg-red-50 border border-red-200 dark:bg-red-900/20 dark:border-red-800 text-red-700 dark:text-red-300 text-xs">
                {errMsg}
              </div>
            )}
            <p className="text-slate-700 dark:text-slate-300">
              Confirmer la désactivation de <strong>{deleteEmp.nom_complet}</strong> ({deleteEmp.matricule}) ?
            </p>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              L'agent ne pourra plus se connecter mais ses données historiques sont conservées.
            </p>
          </div>
        )}
      </Modal>

      {/* Modal CREER */}
      <Modal
        open={showCreate}
        onClose={() => setShowCreate(false)}
        title="Nouvel employé"
        footer={
          <>
            <Btn variant="secondary" onClick={() => setShowCreate(false)}>Annuler</Btn>
            <Btn variant="primary" onClick={submitCreate} disabled={saving}>
              {saving ? 'Création...' : 'Créer'}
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
          <Input label="Matricule *" placeholder="ex: 2026-045" value={createForm.matricule} onChange={v => setCreateForm(f => ({ ...f, matricule: v }))} />
          <div className="grid grid-cols-2 gap-3">
            <Input label="Prénom *" value={createForm.prenom} onChange={v => setCreateForm(f => ({ ...f, prenom: v }))} />
            <Input label="Nom *" value={createForm.nom} onChange={v => setCreateForm(f => ({ ...f, nom: v }))} />
          </div>
          <Input label="Email" type="email" value={createForm.email} onChange={v => setCreateForm(f => ({ ...f, email: v }))} />
          <Input label="Téléphone" value={createForm.telephone} onChange={v => setCreateForm(f => ({ ...f, telephone: v }))} />
          <Input label="Poste / Fonction" value={createForm.poste} onChange={v => setCreateForm(f => ({ ...f, poste: v }))} />
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Mot de passe par défaut attribué : <span className="font-mono">Asecna2026!</span>
          </p>
        </div>
      </Modal>

      {/* Modal AJUSTER HEURES */}
      <Modal
        open={!!heuresEmp}
        onClose={() => setHeuresEmp(null)}
        title={heuresEmp ? `Heures de ${heuresEmp.nom_complet}` : ''}
        footer={
          <>
            {heures[heuresEmp?.id ?? 0]?.override && (
              <Btn variant="ghost" onClick={resetHeures} disabled={saving}>
                <RotateCcw className="w-4 h-4" /> Réinitialiser
              </Btn>
            )}
            <Btn variant="secondary" onClick={() => setHeuresEmp(null)}>Annuler</Btn>
            <Btn variant="primary" onClick={submitHeures} disabled={saving}>
              {saving ? 'Enregistrement...' : 'Enregistrer'}
            </Btn>
          </>
        }
      >
        {heuresEmp && (
          <div className="space-y-3">
            {errMsg && (
              <div className="p-2.5 rounded-md bg-red-50 border border-red-200 dark:bg-red-900/20 dark:border-red-800 text-red-700 dark:text-red-300 text-xs">
                {errMsg}
              </div>
            )}
            <div className="p-3 rounded-md bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-xs text-slate-600 dark:text-slate-300">
              <div className="flex justify-between mb-1">
                <span>Régime</span>
                <span className="font-semibold">{heuresEmp.regime_travail_display ?? heuresEmp.regime_travail ?? '—'}</span>
              </div>
              <div className="flex justify-between mb-1">
                <span>Heures théoriques (semaine)</span>
                <span className="font-semibold">{heures[heuresEmp.id]?.theoriques ?? '—'}h</span>
              </div>
              <div className="flex justify-between">
                <span>Calcul auto actuel</span>
                <span className="font-semibold">{heures[heuresEmp.id]?.effectuees ?? '—'}h</span>
              </div>
            </div>
            <Input
              label="Heures effectuées (semaine courante)"
              type="number"
              value={heuresForm.heures_effectuees}
              onChange={v => setHeuresForm(f => ({ ...f, heures_effectuees: v }))}
              placeholder="ex: 42.5"
            />
            <Input
              label="Motif de l'ajustement (facultatif)"
              value={heuresForm.commentaire}
              onChange={v => setHeuresForm(f => ({ ...f, commentaire: v }))}
              placeholder="ex: heures supplémentaires..."
            />
            <p className="text-xs text-slate-500 dark:text-slate-400">
              L'agent sera notifié de cet ajustement. Le badge "M" indique qu'une modification manuelle est active.
            </p>
          </div>
        )}
      </Modal>
    </div>
  )
}
