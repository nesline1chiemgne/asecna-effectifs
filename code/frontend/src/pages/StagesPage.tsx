import { useEffect, useState } from 'react'
import { Plus, GraduationCap, FileText, School, Calendar, User, CheckCircle, Trash2 } from 'lucide-react'
import { employeesService } from '../services/api'
import { PageHeader, Btn, Modal, Input, Badge, Card, EmptyState } from '../components/ui'
import { showBusinessRule } from '../components/BusinessRuleModal'

interface Employee { id: number; matricule: string; nom_complet: string }
type StageStatut = 'EN_COURS' | 'TERMINE' | 'PLANIFIE'
type TypeStage = 'ACADEMIQUE' | 'PROFESSIONNEL' | 'OBSERVATION'

interface Stage {
  id: number
  nom_stagiaire: string
  ecole: string
  date_debut: string
  date_fin: string
  type_stage: TypeStage
  encadreur_nom?: string
  statut: StageStatut
  date_cloture?: string
}

const TYPES_LABEL: Record<TypeStage, string> = {
  ACADEMIQUE: 'Académique',
  PROFESSIONNEL: 'Professionnel',
  OBSERVATION: 'Observation',
}

function fmt(d?: string) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' })
}

function calculerStatut(debut: string, fin: string, cloturee?: boolean): StageStatut {
  if (cloturee) return 'TERMINE'
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const dDebut = new Date(debut)
  const dFin = new Date(fin)
  if (today < dDebut) return 'PLANIFIE'
  if (today > dFin) return 'TERMINE'
  return 'EN_COURS'
}

const STORAGE_KEY = 'asecna_stages_v2'

export default function StagesPage() {
  const [stages, setStages] = useState<Stage[]>([])
  const [employees, setEmployees] = useState<Employee[]>([])
  const [showCreate, setShowCreate] = useState(false)
  const [filter, setFilter] = useState<'all' | StageStatut>('all')
  const [form, setForm] = useState({
    nom_stagiaire: '', ecole: '', date_debut: '', date_fin: '',
    type_stage: 'ACADEMIQUE' as TypeStage, encadreur: '',
  })

  useEffect(() => {
    employeesService.list({ page_size: 50 }).then(r => {
      const data = r.data
      setEmployees(Array.isArray(data) ? data : (data.results ?? []))
    }).catch(() => setEmployees([]))

    const stored = localStorage.getItem(STORAGE_KEY)
    if (stored) {
      try {
        const parsed: Stage[] = JSON.parse(stored)
        // Recalcule les statuts à chaque chargement (un stage peut changer de statut avec le temps)
        const updated = parsed.map(s => ({ ...s, statut: calculerStatut(s.date_debut, s.date_fin, !!s.date_cloture) }))
        setStages(updated)
      } catch { setStages([]) }
    } else {
      const today = new Date()
      const toIso = (d: Date) => d.toISOString().split('T')[0]
      const demo: Stage[] = [
        {
          id: 1, nom_stagiaire: 'MBARGA Sophie', ecole: "Université de Yaoundé I",
          date_debut: toIso(new Date(today.getFullYear(), today.getMonth() - 1, 1)),
          date_fin: toIso(new Date(today.getFullYear(), today.getMonth() + 2, 0)),
          type_stage: 'ACADEMIQUE',
          encadreur_nom: 'Jean KAMENI',
          statut: 'EN_COURS',
        },
        {
          id: 2, nom_stagiaire: 'NGONO Paul', ecole: 'IUT de Douala',
          date_debut: toIso(new Date(today.getFullYear(), today.getMonth() - 3, 15)),
          date_fin: toIso(new Date(today.getFullYear(), today.getMonth() - 1, 30)),
          type_stage: 'PROFESSIONNEL',
          encadreur_nom: 'Pauline BIYA',
          statut: 'TERMINE',
        },
      ]
      setStages(demo)
      localStorage.setItem(STORAGE_KEY, JSON.stringify(demo))
    }
  }, [])

  const sauver = (newStages: Stage[]) => {
    setStages(newStages)
    localStorage.setItem(STORAGE_KEY, JSON.stringify(newStages))
  }

  const handleCreate = () => {
    if (!form.nom_stagiaire || !form.date_debut || !form.date_fin) {
      showBusinessRule({ type: 'info', title: 'Champs manquants',
        message: "Veuillez remplir le nom du stagiaire et les dates (début et fin)." })
      return
    }
    const encadreur = employees.find(e => String(e.id) === form.encadreur)
    const newStage: Stage = {
      id: Math.max(0, ...stages.map(s => s.id)) + 1,
      nom_stagiaire: form.nom_stagiaire,
      ecole: form.ecole,
      date_debut: form.date_debut,
      date_fin: form.date_fin,
      type_stage: form.type_stage,
      encadreur_nom: encadreur?.nom_complet,
      statut: calculerStatut(form.date_debut, form.date_fin),
    }
    sauver([...stages, newStage])
    setShowCreate(false)
    setForm({ nom_stagiaire: '', ecole: '', date_debut: '', date_fin: '', type_stage: 'ACADEMIQUE', encadreur: '' })
  }

  const handleCloturer = (id: number) => {
    const stage = stages.find(s => s.id === id)
    if (!stage) return
    if (!confirm(`Clôturer définitivement le stage de ${stage.nom_stagiaire} ?\n\nLe stage passera en "Terminé" et ne pourra plus être modifié.`)) return
    const today = new Date().toISOString().split('T')[0]
    sauver(stages.map(s => s.id === id ? { ...s, statut: 'TERMINE', date_cloture: today } : s))
  }

  const handleSupprimer = (id: number) => {
    const stage = stages.find(s => s.id === id)
    if (!stage) return
    if (!confirm(`Supprimer le stage de ${stage.nom_stagiaire} ?\n\nCette action est irréversible.`)) return
    sauver(stages.filter(s => s.id !== id))
  }

  const filtres = filter === 'all' ? stages : stages.filter(s => s.statut === filter)
  const stats = {
    total: stages.length,
    en_cours: stages.filter(s => s.statut === 'EN_COURS').length,
    planifies: stages.filter(s => s.statut === 'PLANIFIE').length,
    termines: stages.filter(s => s.statut === 'TERMINE').length,
  }

  const statutBadge = (statut: StageStatut) => {
    if (statut === 'EN_COURS') return <Badge label="En cours" variant="blue" />
    if (statut === 'TERMINE') return <Badge label="Terminé" variant="green" />
    return <Badge label="Planifié" variant="amber" />
  }

  return (
    <div className="p-6 lg:p-8 min-h-full">
      <PageHeader
        title="Stages"
        subtitle="Stagiaires accueillis dans l'unité"
        action={
          <Btn variant="primary" onClick={() => setShowCreate(true)}>
            <Plus className="w-4 h-4" /> Nouveau stage
          </Btn>
        }
      />

      <div className="mb-4 p-3 rounded-md bg-blue-50 dark:bg-blue-500/10 border border-blue-200 dark:border-blue-500/30 text-xs text-blue-800 dark:text-blue-300">
        <strong>Statuts automatiques :</strong> <span className="font-semibold text-amber-700 dark:text-amber-400">Planifié</span> = stage à venir ·{' '}
        <span className="font-semibold text-blue-700 dark:text-blue-400">En cours</span> = stage actuel ·{' '}
        <span className="font-semibold text-green-700 dark:text-green-400">Terminé</span> = stage achevé ou clôturé par le chef.
      </div>

      {/* Stats */}
      <div className="grid grid-cols-4 gap-4 mb-6">
        {[
          { label: 'Total', value: stats.total, icon: GraduationCap, color: 'text-purple-600 dark:text-purple-400', bg: 'bg-purple-50 dark:bg-purple-500/10 border-purple-200 dark:border-purple-500/20' },
          { label: 'En cours', value: stats.en_cours, icon: User, color: 'text-blue-600 dark:text-blue-400', bg: 'bg-blue-50 dark:bg-blue-500/10 border-blue-200 dark:border-blue-500/20' },
          { label: 'Planifiés', value: stats.planifies, icon: Calendar, color: 'text-amber-600 dark:text-amber-400', bg: 'bg-amber-50 dark:bg-amber-500/10 border-amber-200 dark:border-amber-500/20' },
          { label: 'Terminés', value: stats.termines, icon: FileText, color: 'text-green-600 dark:text-green-400', bg: 'bg-green-50 dark:bg-green-500/10 border-green-200 dark:border-green-500/20' },
        ].map(({ label, value, icon: Icon, color, bg }) => (
          <div key={label} className={`p-4 rounded-md border ${bg} flex items-center gap-4`}>
            <div className={`p-3 rounded-md ${bg}`}><Icon className={`w-5 h-5 ${color}`} /></div>
            <div>
              <p className={`text-2xl font-bold ${color}`}>{value}</p>
              <p className="text-xs text-asecna-muted dark:text-gray-600 dark:text-gray-400 mt-0.5">{label}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Filtres */}
      <div className="flex gap-1 p-1 bg-white/60 dark:bg-slate-800 rounded-md w-fit mb-6">
        {[
          { key: 'all', label: 'Tous' },
          { key: 'EN_COURS', label: 'En cours' },
          { key: 'PLANIFIE', label: 'Planifiés' },
          { key: 'TERMINE', label: 'Terminés' },
        ].map(({ key, label }) => (
          <button key={key} onClick={() => setFilter(key as typeof filter)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
 filter === key ? 'bg-asecna-blue text-gray-900 dark:text-white shadow-md' : 'text-asecna-muted dark:text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-900 dark:text-white'
 }`}>
            {label}
          </button>
        ))}
      </div>

      {/* Liste */}
      {filtres.length === 0 ? (
        <EmptyState icon={GraduationCap} title="Aucun stage" subtitle="Cliquez sur + Nouveau stage pour ajouter un stagiaire." />
      ) : (
        <div className="grid gap-4">
          {filtres.map(s => (
            <Card key={s.id} className="p-5">
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-3">
                  <div className="w-12 h-12 rounded-md bg-gradient-to-br from-asecna-blue/30 to-asecna-gold/30 flex items-center justify-center text-gray-900 dark:text-gray-900 dark:text-white font-bold">
                    {s.nom_stagiaire.split(' ').map(p => p[0]).slice(0, 2).join('')}
                  </div>
                  <div>
                    <h3 className="text-base font-semibold text-gray-900 dark:text-gray-900 dark:text-white">{s.nom_stagiaire}</h3>
                    <p className="text-xs text-asecna-muted dark:text-gray-600 dark:text-gray-400 flex items-center gap-1 mt-0.5">
                      <School className="w-3 h-3" /> {s.ecole}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  {statutBadge(s.statut)}
                  {s.statut === 'EN_COURS' && (
                    <button onClick={() => handleCloturer(s.id)}
                      className="px-2.5 py-1 rounded-lg bg-green-500/20 hover:bg-green-500/30 text-green-600 dark:text-green-400 text-xs font-semibold border border-green-500/30 flex items-center gap-1"
                      title="Clôturer le stage (l'agent est parti plus tôt)">
                      <CheckCircle className="w-3 h-3" /> Clôturer
                    </button>
                  )}
                  <button onClick={() => handleSupprimer(s.id)}
                    className="p-1.5 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-600 dark:text-red-400 text-xs"
                    title="Supprimer">
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3 mt-3 pt-3 border-t border-gray-100 dark:border-asecna-border">
                <div className="text-xs">
                  <p className="text-gray-600 dark:text-gray-400 mb-0.5">Période</p>
                  <p className="text-gray-700 dark:text-gray-900 dark:text-white flex items-center gap-1">
                    <Calendar className="w-3 h-3" />
                    {fmt(s.date_debut)} → {fmt(s.date_fin)}
                  </p>
                </div>
                <div className="text-xs">
                  <p className="text-gray-600 dark:text-gray-400 mb-0.5">Type</p>
                  <p className="text-gray-700 dark:text-gray-900 dark:text-white">{TYPES_LABEL[s.type_stage] ?? s.type_stage}</p>
                </div>
                <div className="text-xs">
                  <p className="text-gray-600 dark:text-gray-400 mb-0.5">Encadreur</p>
                  <p className="text-gray-700 dark:text-gray-900 dark:text-white">{s.encadreur_nom ?? 'Non assigné'}</p>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Modal création */}
      <Modal open={showCreate} onClose={() => setShowCreate(false)} title="Accueillir un nouveau stagiaire">
        <div className="space-y-4">
          <Input label="Nom et prénom du stagiaire *" value={form.nom_stagiaire}
            onChange={e => setForm(f => ({ ...f, nom_stagiaire: e.target.value }))} />
          <Input label="École / Établissement de formation" placeholder="Ex: Université de Yaoundé I" value={form.ecole}
            onChange={e => setForm(f => ({ ...f, ecole: e.target.value }))} />
          <div className="grid grid-cols-2 gap-3">
            <Input label="Date de début *" type="date" value={form.date_debut}
              onChange={e => setForm(f => ({ ...f, date_debut: e.target.value }))} />
            <Input label="Date de fin *" type="date" value={form.date_fin}
              onChange={e => setForm(f => ({ ...f, date_fin: e.target.value }))} />
          </div>
          <div className="space-y-1">
            <label className="text-xs font-semibold text-gray-600 dark:text-gray-600 dark:text-gray-400 uppercase tracking-wider">Type de stage</label>
            <select value={form.type_stage}
              onChange={e => setForm(f => ({ ...f, type_stage: e.target.value as TypeStage }))}
              className="w-full px-3 py-2.5 rounded-md border border-gray-300 dark:border-asecna-border bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-900 dark:text-white outline-none text-sm">
              <option value="ACADEMIQUE">Stage académique (étudiant, mémoire)</option>
              <option value="PROFESSIONNEL">Stage professionnel (insertion)</option>
              <option value="OBSERVATION">Stage d'observation (court)</option>
            </select>
          </div>
          <div className="space-y-1">
            <label className="text-xs font-semibold text-gray-600 dark:text-gray-600 dark:text-gray-400 uppercase tracking-wider">Attribuer un encadreur</label>
            <select value={form.encadreur}
              onChange={e => setForm(f => ({ ...f, encadreur: e.target.value }))}
              className="w-full px-3 py-2.5 rounded-md border border-gray-300 dark:border-asecna-border bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-900 dark:text-white outline-none text-sm">
              <option value="">— À attribuer plus tard —</option>
              {employees.map(e => (
                <option key={e.id} value={e.id}>{e.nom_complet}</option>
              ))}
            </select>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <Btn variant="secondary" onClick={() => setShowCreate(false)}>Annuler</Btn>
            <Btn variant="primary" onClick={handleCreate}>Enregistrer le stage</Btn>
          </div>
        </div>
      </Modal>
    </div>
  )
}
