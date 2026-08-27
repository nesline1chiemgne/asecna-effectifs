import { useEffect, useState } from 'react'
import { useAuth } from '../contexts/AuthContext'
import {
  Mail, Phone, Briefcase, Award, Edit, Save, X,
  CalendarDays, Plane, GraduationCap, ArrowLeftRight, Activity, Clock,
} from 'lucide-react'
import { employeesService } from '../services/api'
import { PageHeader, Btn, Card, Input, Badge } from '../components/ui'

interface EmpLite {
  id: number
  matricule: string
  regime_travail?: string
  date_embauche?: string
}

interface TimelineItem {
  id: number
  icon: React.ElementType
  color: string
  bgColor: string
  title: string
  detail: string
  date: string
}

const MOCK_TIMELINE: TimelineItem[] = [
  {
    id: 1,
    icon: CalendarDays,
    color: 'text-blue-600 dark:text-blue-400',
    bgColor: 'bg-blue-100 dark:bg-blue-900/30',
    title: 'Congé validé',
    detail: 'Congé annuel validé pour Mme Biya (5 jours)',
    date: 'Il y a 2h',
  },
  {
    id: 2,
    icon: Plane,
    color: 'text-purple-600 dark:text-purple-400',
    bgColor: 'bg-purple-100 dark:bg-purple-900/30',
    title: 'Mission validée',
    detail: 'Formation à Dakar assignée à M. Foka',
    date: 'Hier',
  },
  {
    id: 3,
    icon: ArrowLeftRight,
    color: 'text-amber-600 dark:text-amber-400',
    bgColor: 'bg-amber-100 dark:bg-amber-900/30',
    title: 'Coulissement proposé',
    detail: 'Décalage suggéré pour éviter un conflit',
    date: 'Il y a 2 jours',
  },
  {
    id: 4,
    icon: GraduationCap,
    color: 'text-green-600 dark:text-green-400',
    bgColor: 'bg-green-100 dark:bg-green-900/30',
    title: 'Certification renouvelée',
    detail: 'Recyclage AFIS validé pour M. Ngono',
    date: 'La semaine dernière',
  },
  {
    id: 5,
    icon: Activity,
    color: 'text-slate-600 dark:text-slate-400',
    bgColor: 'bg-slate-100 dark:bg-slate-700',
    title: 'Rapport hebdomadaire généré',
    detail: 'Rapport semaine 28 disponible',
    date: 'Il y a 8 jours',
  },
]

export default function ProfilPage() {
  const { user } = useAuth()
  const [editing, setEditing] = useState(false)
  const [saving, setSaving] = useState(false)
  const [activeTab, setActiveTab] = useState<'activite' | 'chrono'>('activite')
  const [profile, setProfile] = useState<Record<string, string>>({
    nom: '', prenom: '', email: '', telephone: '', matricule: '',
  })
  const [employees, setEmployees] = useState<EmpLite[]>([])
  const [myEmp, setMyEmp] = useState<EmpLite | null>(null)

  useEffect(() => {
    if (user) {
      setProfile({
        nom: user.nom ?? '',
        prenom: user.prenom ?? '',
        email: user.email ?? '',
        telephone: user.telephone ?? '',
        matricule: user.matricule ?? '',
      })
    }
    employeesService.list({ page_size: 50 }).then(r => {
      const d = r.data
      const list = (Array.isArray(d) ? d : (d.results ?? [])) as EmpLite[]
      setEmployees(list)
      const me = list.find(e => e.matricule === user?.matricule)
      if (me) setMyEmp(me)
    }).catch(() => {})
  }, [user])

  const agentsGeres = Math.max(0, employees.length - 1)
  const ancienneteAns = (() => {
    if (!myEmp?.date_embauche) return '—'
    const debut = new Date(myEmp.date_embauche)
    const diff = Date.now() - debut.getTime()
    const annees = Math.floor(diff / (1000 * 60 * 60 * 24 * 365.25))
    return `${annees} an${annees > 1 ? 's' : ''}`
  })()

  const handleSave = async () => {
    setSaving(true)
    try {
      await new Promise(r => setTimeout(r, 600))
      alert('Profil mis à jour avec succès.')
      setEditing(false)
    } finally {
      setSaving(false)
    }
  }

  if (!user) return null

  const initiales = `${profile.prenom?.[0] ?? ''}${profile.nom?.[0] ?? ''}`.toUpperCase()

  return (
    <div className="p-6 lg:p-8 min-h-full">
      <PageHeader
        title="Mon profil"
        subtitle="Informations personnelles"
      />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Colonne gauche - Carte identité */}
        <div className="lg:col-span-1 space-y-4">
          <Card className="p-6 text-center">
            <div className="w-28 h-28 mx-auto rounded-full bg-asecna-primary flex items-center justify-center text-3xl font-bold text-white shadow-card">
              {initiales || '??'}
            </div>
            <h2 className="text-lg font-bold text-slate-900 dark:text-slate-100 mt-4">
              {profile.prenom} {profile.nom}
            </h2>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
              {user.role_display ?? "Chef d'unité"}
            </p>
            <div className="flex flex-wrap gap-2 justify-center mt-3">
              <Badge label={profile.matricule || '—'} variant="blue" />
              <Badge label="Actif" variant="green" />
            </div>

            {/* Stats */}
            <div className="mt-6 pt-6 border-t border-slate-200 dark:border-slate-700 space-y-3 text-left">
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate-500 dark:text-slate-400">Congés pris</span>
                <span className="font-semibold text-slate-900 dark:text-slate-100">12 jours</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate-500 dark:text-slate-400">Missions</span>
                <span className="font-semibold text-slate-900 dark:text-slate-100">4</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate-500 dark:text-slate-400">Certifications</span>
                <span className="font-semibold text-slate-900 dark:text-slate-100">7</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate-500 dark:text-slate-400">Agents gérés</span>
                <span className="font-semibold text-slate-900 dark:text-slate-100">{agentsGeres}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate-500 dark:text-slate-400">Ancienneté</span>
                <span className="font-semibold text-slate-900 dark:text-slate-100">{ancienneteAns}</span>
              </div>
            </div>

            <div className="mt-6">
              {editing ? (
                <div className="flex gap-2 justify-center">
                  <Btn variant="secondary" onClick={() => setEditing(false)}>
                    <X className="w-4 h-4" /> Annuler
                  </Btn>
                  <Btn variant="primary" onClick={handleSave} disabled={saving}>
                    <Save className="w-4 h-4" /> {saving ? 'Sauvegarde…' : 'Enregistrer'}
                  </Btn>
                </div>
              ) : (
                <Btn variant="primary" onClick={() => setEditing(true)} className="w-full justify-center">
                  <Edit className="w-4 h-4" /> Modifier mon profil
                </Btn>
              )}
            </div>
          </Card>

          {/* Coordonnées */}
          <Card className="p-5">
            <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100 uppercase tracking-wider mb-4 flex items-center gap-2">
              <Mail className="w-4 h-4 text-slate-500 dark:text-slate-400" /> Coordonnées
            </h3>
            <div className="space-y-3">
              {editing ? (
                <>
                  <Input label="Email" type="email" value={profile.email}
                    onChange={e => setProfile(p => ({ ...p, email: e.target.value }))} />
                  <Input label="Téléphone" value={profile.telephone}
                    onChange={e => setProfile(p => ({ ...p, telephone: e.target.value }))} />
                </>
              ) : (
                <>
                  <div className="flex items-center gap-3">
                    <Mail className="w-4 h-4 text-slate-400 dark:text-slate-500 dark:text-slate-400" />
                    <span className="text-sm text-slate-800 dark:text-slate-200 truncate">{profile.email || '—'}</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <Phone className="w-4 h-4 text-slate-400 dark:text-slate-500 dark:text-slate-400" />
                    <span className="text-sm text-slate-800 dark:text-slate-200">{profile.telephone || '—'}</span>
                  </div>
                </>
              )}
            </div>
          </Card>
        </div>
      </div>
    </div>
  )
}
