import { useEffect, useState } from 'react'
import { Plus, Stethoscope, Heart, Calendar, FileText, CheckCircle } from 'lucide-react'
import {
  employeesService, maladiesService, permissionsService,
} from '../services/api'
import { PageHeader, Btn, Modal, Input, Badge, Card, EmptyState } from '../components/ui'
import { showBusinessRule } from '../components/BusinessRuleModal'

type Tab = 'maladies' | 'permissions'

interface Employee { id: number; matricule: string; nom_complet: string }
interface PermType { id: number; code: string; libelle: string; categorie: string; duree_jours_max: number }
interface Maladie {
  id: number; employee_nom: string; matricule: string;
  date_debut: string; date_fin_prevue: string; duree_jours: number;
  numero_certificat_medical: string; statut_display: string;
}
interface Permission {
  id: number; employee_nom: string; matricule: string;
  permission_type_libelle: string; permission_type_categorie: string;
  date_debut: string; date_fin: string; jours_decomptes: number;
  statut: string; statut_display: string;
}

function fmt(d?: string) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' })
}

export default function AbsencesPage() {
  const [tab, setTab] = useState<Tab>('maladies')
  const [employees, setEmployees] = useState<Employee[]>([])
  const [permTypes, setPermTypes] = useState<PermType[]>([])

  const [maladies, setMaladies] = useState<Maladie[]>([])
  const [permissions, setPermissions] = useState<Permission[]>([])

  const [showMaladie, setShowMaladie] = useState(false)
  const [showPermission, setShowPermission] = useState(false)

  const [savingMal, setSavingMal] = useState(false)
  const [savingPerm, setSavingPerm] = useState(false)

  const today = new Date().toISOString().split('T')[0]
  const [malForm, setMalForm] = useState({
    employee: '', date_debut: today, date_fin_prevue: '',
    duree_jours: '', numero_certificat_medical: '', medecin_emetteur: '', notes: '',
  })

  // Calcule automatiquement date_fin_prevue = date_debut + duree_jours - 1 (dernier jour d'arrêt)
  // La date de reprise affichée = date_fin_prevue + 1
  useEffect(() => {
    if (malForm.date_debut && malForm.duree_jours) {
      const debut = new Date(malForm.date_debut)
      const jours = parseInt(malForm.duree_jours)
      if (!isNaN(jours) && jours > 0) {
        const fin = new Date(debut)
        fin.setDate(debut.getDate() + jours - 1)
        const finStr = fin.toISOString().split('T')[0]
        if (finStr !== malForm.date_fin_prevue) {
          setMalForm(f => ({ ...f, date_fin_prevue: finStr }))
        }
      }
    }
  }, [malForm.date_debut, malForm.duree_jours])

  // Date de reprise = date_fin_prevue + 1 jour
  const dateReprise = malForm.date_fin_prevue
    ? (() => { const d = new Date(malForm.date_fin_prevue); d.setDate(d.getDate() + 1); return d })()
    : null
  const [permForm, setPermForm] = useState({
    employee: '', permission_type: '',
    date_evenement: '', date_debut: '', date_fin: '',
    jours_decomptes: '', motif: '',
  })
  useEffect(() => {
    employeesService.list({ page_size: 50 }).then(r => {
      const data = r.data
      setEmployees(Array.isArray(data) ? data : (data.results ?? []))
    }).catch(() => setEmployees([]))
    permissionsService.types().then(r => {
      const data = r.data
      setPermTypes(Array.isArray(data) ? data : (data.results ?? []))
    }).catch(() => setPermTypes([]))
  }, [])

  const loadData = () => {
    if (tab === 'maladies') {
      maladiesService.list().then(r => {
        const d = r.data
        setMaladies(Array.isArray(d) ? d : (d.results ?? []))
      })
    } else if (tab === 'permissions') {
      permissionsService.list().then(r => {
        const d = r.data
        setPermissions(Array.isArray(d) ? d : (d.results ?? []))
      })
    }
  }
  useEffect(loadData, [tab])

  const submitMaladie = async () => {
    if (!malForm.employee || !malForm.date_debut || !malForm.date_fin_prevue) {
      showBusinessRule({ type: 'info', title: 'Champs manquants',
        message: "Veuillez remplir tous les champs obligatoires avant de soumettre." })
      return
    }
    setSavingMal(true)
    try {
      await maladiesService.create({
        employee: parseInt(malForm.employee),
        date_debut: malForm.date_debut,
        date_fin_prevue: malForm.date_fin_prevue,
        duree_jours: parseFloat(malForm.duree_jours || '1'),
        numero_certificat_medical: malForm.numero_certificat_medical,
        medecin_emetteur: malForm.medecin_emetteur,
        notes: malForm.notes,
        statut: 'declaree',
      })
      setShowMaladie(false)
      setMalForm({ employee: '', date_debut: '', date_fin_prevue: '', duree_jours: '',
        numero_certificat_medical: '', medecin_emetteur: '', notes: '' })
      loadData()
    } catch (e: any) {
      /* modale automatique via intercepteur axios */
    }
    setSavingMal(false)
  }

  const submitPermission = async () => {
    if (!permForm.employee || !permForm.permission_type || !permForm.date_debut) {
      showBusinessRule({ type: 'info', title: 'Champs manquants',
        message: "Veuillez remplir tous les champs obligatoires avant de soumettre." })
      return
    }
    setSavingPerm(true)
    try {
      await permissionsService.create({
        employee: parseInt(permForm.employee),
        permission_type: parseInt(permForm.permission_type),
        date_evenement: permForm.date_evenement || permForm.date_debut,
        date_debut: permForm.date_debut,
        date_fin: permForm.date_fin || permForm.date_debut,
        jours_decomptes: parseFloat(permForm.jours_decomptes || '1'),
        motif: permForm.motif,
        statut: 'en_attente',
      })
      setShowPermission(false)
      setPermForm({ employee: '', permission_type: '', date_evenement: '',
        date_debut: '', date_fin: '', jours_decomptes: '', motif: '' })
      loadData()
    } catch (e: any) {
      /* modale automatique via intercepteur axios */
    }
    setSavingPerm(false)
  }

  return (
    <div className="p-6 lg:p-8 min-h-full">
      <PageHeader
        title="Absences"
        subtitle="Maladies et permissions déclarées par les agents"
        action={
          <Btn variant="primary" onClick={() => {
            if (tab === 'maladies') setShowMaladie(true)
            else setShowPermission(true)
          }}>
            <Plus className="w-4 h-4" />
            {tab === 'maladies' ? 'Saisir en urgence' : 'Saisir en urgence'}
          </Btn>
        }
      />

      <div className="mb-4 p-3 rounded-md bg-blue-50 dark:bg-blue-500/10 border border-blue-200 dark:border-blue-500/30 text-xs text-blue-800 dark:text-blue-300">
        <strong>ℹ Note :</strong> Normalement, les agents déclarent eux-mêmes leurs maladies et permissions
        depuis l'application mobile. Le bouton <em>« Saisir en urgence »</em> est réservé aux cas où l'agent
        ne peut pas accéder à l'application (hospitalisation, etc.).
      </div>

      {/* Tabs */}
      <div className="flex gap-2 mb-6">
        {[
          { key: 'maladies', label: 'Maladies', icon: Stethoscope },
          { key: 'permissions', label: 'Permissions', icon: Heart },
        ].map(({ key, label, icon: Icon }) => (
          <button
            key={key}
            onClick={() => setTab(key as Tab)}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg font-medium text-sm transition-colors ${
 tab === key
 ? 'bg-asecna-blue text-gray-900 dark:text-white'
 : 'bg-white dark:bg-slate-800 text-gray-600 dark:text-gray-400 hover:bg-slate-50 dark:bg-slate-800'
 }`}
          >
            <Icon className="w-4 h-4" /> {label}
          </button>
        ))}
      </div>

      {/* Contenu selon onglet */}
      {tab === 'maladies' && (
        maladies.length === 0 ? (
          <EmptyState
            icon={Stethoscope}
            title="Aucune maladie déclarée"
            subtitle="Les maladies déclarées par les agents apparaîtront ici."
          />
        ) : (
          <div className="space-y-3">
            {maladies.map(m => (
              <Card key={m.id} className="p-4 flex items-start gap-4">
                <div className="p-2 rounded-lg bg-red-500/10">
                  <Stethoscope className="w-5 h-5 text-red-400" />
                </div>
                <div className="flex-1">
                  <p className="text-sm font-semibold text-gray-900 dark:text-gray-900 dark:text-white">{m.employee_nom} <span className="text-xs text-gray-600 dark:text-gray-400">— {m.matricule}</span></p>
                  <p className="text-xs text-gray-600 dark:text-gray-600 dark:text-gray-400 mt-1">
                    Du {fmt(m.date_debut)} au {fmt(m.date_fin_prevue)} ({m.duree_jours}j)
                  </p>
                  {m.numero_certificat_medical && (
                    <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">Certificat n° {m.numero_certificat_medical}</p>
                  )}
                </div>
                <Badge label={m.statut_display} variant={m.statut_display === 'Terminee' ? 'green' : 'amber'} />
                {m.statut_display !== 'Terminee' && (
                  <button
                    onClick={async () => {
                      if (!confirm(`Clôturer la maladie de ${m.employee_nom} ?\n\nL'agent reprend son service à partir d'aujourd'hui.`)) return
                      try {
                        await maladiesService.cloturer(m.id)
                        loadData()
                      } catch (e: any) {
                        /* modale automatique via intercepteur axios */
                      }
                    }}
                    className="px-3 py-1.5 rounded-lg bg-green-500/20 hover:bg-green-500/30 text-green-600 dark:text-green-400 font-semibold text-xs transition-colors border border-green-500/30 flex items-center gap-1"
                    title="L'agent est revenu plus tôt — clôturer la maladie"
                  >
                    <CheckCircle className="w-3.5 h-3.5" /> Clôturer (reprise)
                  </button>
                )}
              </Card>
            ))}
          </div>
        )
      )}

      {tab === 'permissions' && (
        permissions.length === 0 ? (
          <EmptyState
            icon={Heart}
            title="Aucune permission"
            subtitle="Les demandes de permission apparaîtront ici."
          />
        ) : (
          <div className="space-y-3">
            {permissions.map(p => (
              <Card key={p.id} className="p-4 flex items-start gap-4">
                <div className={`p-2 rounded-lg ${
 p.permission_type_categorie === 'HEUREUX' ? 'bg-yellow-500/10' : 'bg-gray-500/10'
 }`}>
                  <Heart className={`w-5 h-5 ${
 p.permission_type_categorie === 'HEUREUX' ? 'text-yellow-400' : 'text-gray-600 dark:text-gray-400'
 }`} />
                </div>
                <div className="flex-1">
                  <p className="text-sm font-semibold text-gray-900 dark:text-white">{p.employee_nom} <span className="text-xs text-gray-600 dark:text-gray-400">— {p.matricule}</span></p>
                  <p className="text-xs text-slate-700 dark:text-slate-200 mt-1">{p.permission_type_libelle}</p>
                  <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">
                    Du {fmt(p.date_debut)} au {fmt(p.date_fin)} ({p.jours_decomptes}j)
                  </p>
                </div>
                <Badge label={p.statut_display}
                  variant={p.statut === 'validee' ? 'green' : p.statut === 'refusee' ? 'red' : 'amber'} />
              </Card>
            ))}
          </div>
        )
      )}

      {/* Modal MALADIE */}
      <Modal open={showMaladie} onClose={() => setShowMaladie(false)} title="Enregistrer une maladie déclarée">
        <div className="space-y-4">
          <div className="p-3 rounded-lg bg-amber-50 dark:bg-amber-500/10 border border-amber-200 dark:border-amber-500/30 text-xs text-amber-800 dark:text-amber-300">
            L'agent a signalé sa maladie. Indiquez la <strong>durée de soin accordée</strong> selon le certificat médical
            ou votre évaluation. La date de fin se calculera automatiquement.
          </div>
          <div>
            <label className="text-sm text-gray-700 dark:text-gray-200 mb-1 block">Agent malade *</label>
            <select value={malForm.employee} onChange={e => setMalForm(f => ({...f, employee: e.target.value}))}
              className="w-full px-3 py-2 rounded-lg bg-white dark:bg-slate-800 border border-gray-300 dark:border-asecna-border text-gray-900 dark:text-gray-900 dark:text-white">
              <option value="">— Choisir un agent —</option>
              {employees.map(e => (
                <option key={e.id} value={e.id}>{e.matricule} - {e.nom_complet}</option>
              ))}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <Input label="Date de début (signalement) *" type="date" value={malForm.date_debut}
              onChange={e => setMalForm(f => ({...f, date_debut: e.target.value}))} />
            <Input label="Durée accordée (jours) *" type="number" min="1" placeholder="Ex: 3" value={malForm.duree_jours}
              onChange={e => setMalForm(f => ({...f, duree_jours: e.target.value}))} />
          </div>
          {dateReprise && (
            <div className="p-2 rounded-lg bg-green-50 dark:bg-green-500/10 text-xs text-green-700 dark:text-green-400">
              ✓ Reprise prévue le <strong>{dateReprise.toLocaleDateString('fr-FR')}</strong>
            </div>
          )}
          <Input label="N° certificat médical" placeholder="Ex: CM-2026-001" value={malForm.numero_certificat_medical}
            onChange={e => setMalForm(f => ({...f, numero_certificat_medical: e.target.value}))} />
          <Input label="Médecin / établissement" placeholder="Ex: Dr KOUM (Hôpital Laquintinie)" value={malForm.medecin_emetteur}
            onChange={e => setMalForm(f => ({...f, medecin_emetteur: e.target.value}))} />
          <div className="flex justify-end gap-2 pt-2">
            <Btn variant="secondary" onClick={() => setShowMaladie(false)}>Annuler</Btn>
            <Btn variant="primary" onClick={submitMaladie} disabled={savingMal}>
              {savingMal ? 'Enregistrement...' : 'Accorder le congé maladie'}
            </Btn>
          </div>
        </div>
      </Modal>

      {/* Modal PERMISSION */}
      <Modal open={showPermission} onClose={() => setShowPermission(false)} title="Valider une permission">
        <div className="space-y-4">
          <div>
            <label className="text-sm text-slate-700 dark:text-slate-200 mb-1 block">Agent concerné *</label>
            <select value={permForm.employee} onChange={e => setPermForm(f => ({...f, employee: e.target.value}))}
              className="w-full px-3 py-2.5 rounded-md border border-gray-300 dark:border-asecna-border bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-900 dark:text-white outline-none text-sm">
              <option value="">— Choisir un agent —</option>
              {employees.map(e => (
                <option key={e.id} value={e.id}>{e.matricule} - {e.nom_complet}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="text-sm text-slate-700 dark:text-slate-200 mb-1 block">Type de permission *</label>
            <select value={permForm.permission_type} onChange={e => setPermForm(f => ({...f, permission_type: e.target.value}))}
              className="w-full px-3 py-2.5 rounded-md border border-gray-300 dark:border-asecna-border bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-900 dark:text-white outline-none text-sm">
              <option value="">— Choisir un type —</option>
              <optgroup label="Événements heureux">
                {permTypes.filter(p => p.categorie === 'HEUREUX').map(p => (
                  <option key={p.id} value={p.id}>{p.libelle} ({p.duree_jours_max}j max)</option>
                ))}
              </optgroup>
              <optgroup label="Événements malheureux">
                {permTypes.filter(p => p.categorie === 'MALHEUREUX').map(p => (
                  <option key={p.id} value={p.id}>{p.libelle} ({p.duree_jours_max}j max)</option>
                ))}
              </optgroup>
            </select>
          </div>
          <Input label="Date de l'événement" type="date" value={permForm.date_evenement}
            onChange={e => setPermForm(f => ({...f, date_evenement: e.target.value}))} />
          <Input label="Date de début *" type="date" value={permForm.date_debut}
            onChange={e => setPermForm(f => ({...f, date_debut: e.target.value}))} />
          <Input label="Date de fin" type="date" value={permForm.date_fin}
            onChange={e => setPermForm(f => ({...f, date_fin: e.target.value}))} />
          <Input label="Jours décomptés" type="number" value={permForm.jours_decomptes}
            onChange={e => setPermForm(f => ({...f, jours_decomptes: e.target.value}))} />
          <Input label="Motif" value={permForm.motif}
            onChange={e => setPermForm(f => ({...f, motif: e.target.value}))} />
          <div className="flex justify-end gap-2 pt-2">
            <Btn variant="secondary" onClick={() => setShowPermission(false)}>Annuler</Btn>
            <Btn variant="primary" onClick={submitPermission} disabled={savingPerm}>
              {savingPerm ? 'Enregistrement...' : 'Enregistrer'}
            </Btn>
          </div>
        </div>
      </Modal>

    </div>
  )
}
