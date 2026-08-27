import { FormEvent, useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { Lock, Mail, Eye, EyeOff, User, Phone, Hash, ArrowLeft, ShieldCheck } from 'lucide-react'
import { api } from '../services/api'

export default function RegisterPage() {
  const navigate = useNavigate()
  const [form, setForm] = useState({
    username: '', email: '', prenom: '', nom: '',
    telephone: '', matricule: '',
    password: '', password_confirm: '',
    motif_supplance: '',
  })
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)
  const [loading, setLoading] = useState(false)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError('')

    if (form.password !== form.password_confirm) {
      setError('Les mots de passe ne correspondent pas')
      return
    }
    if (form.password.length < 8) {
      setError('Le mot de passe doit contenir au moins 8 caractères')
      return
    }
    if (!form.motif_supplance.trim()) {
      setError('Veuillez indiquer le motif de la suppléance')
      return
    }

    setLoading(true)
    try {
      // POST vers l'endpoint Django (à brancher côté backend si non fait)
      await api.post('/auth/register/', {
        username: form.username,
        email: form.email,
        prenom: form.prenom,
        nom: form.nom,
        telephone: form.telephone,
        matricule: form.matricule,
        password: form.password,
        role: 'CHEF_UNITE',
        motif_supplance: form.motif_supplance,
      })
      setSuccess(true)
      setTimeout(() => navigate('/login'), 2500)
    } catch (err: any) {
      const msg = err.response?.data
        ? (typeof err.response.data === 'string' ? err.response.data : JSON.stringify(err.response.data))
        : 'Erreur lors de l\'inscription. Veuillez réessayer.'
      setError(msg)
    } finally {
      setLoading(false)
    }
  }

  if (success) {
    return (
      <div
        className="min-h-screen flex items-center justify-center p-6 bg-slate-100 dark:bg-slate-700"
      >
        <div className="relative z-10 w-full max-w-md bg-white dark:bg-slate-800 rounded-md shadow-card p-8 border border-asecna-border text-center">
          <div className="w-20 h-20 mx-auto mb-4 bg-green-500/20 rounded-full flex items-center justify-center">
            <ShieldCheck className="w-10 h-10 text-green-500" />
          </div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-900 dark:text-white">Inscription envoyée</h1>
          <p className="text-sm text-gray-600 dark:text-gray-600 dark:text-gray-400 mt-2">
            Votre demande de suppléance a été enregistrée. Vous serez redirigé vers la connexion…
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-6 bg-slate-100 dark:bg-slate-700">
      {/* Carte */}
      <div className="relative z-10 w-full max-w-xl bg-white dark:bg-slate-800 rounded-md shadow-card p-8 border border-asecna-border my-6">
        <Link
          to="/login"
          className="inline-flex items-center gap-1 text-xs text-asecna-muted dark:text-gray-600 dark:text-gray-400 hover:text-asecna-blue mb-4"
        >
          <ArrowLeft className="w-3 h-3" /> Retour à la connexion
        </Link>

        <div className="text-center mb-6">
          <div className="w-20 h-20 mx-auto mb-3 bg-white dark:bg-slate-800 rounded-md flex items-center justify-center shadow-lg p-2 border-2 border-asecna-gold/30">
            <img src="/logo-asecna.png" alt="Logo ASECNA" className="w-full h-full object-contain" />
          </div>
          <h1 className="text-xl font-bold text-gray-900 dark:text-gray-900 dark:text-white">Inscription — Suppléance chef d'unité</h1>
          <p className="text-xs text-gray-600 dark:text-gray-600 dark:text-gray-400 mt-1">
            Réservé aux cas où le chef titulaire est indisponible.
          </p>
        </div>

        {error && (
          <div className="mb-4 p-3 rounded-lg bg-red-50 dark:bg-red-900/20 text-red-700 dark:text-red-300 text-xs">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-3">
          {/* Identité */}
          <div className="grid grid-cols-2 gap-3">
            <Field label="Prénom *" icon={User} value={form.prenom}
              onChange={v => setForm(f => ({ ...f, prenom: v }))} />
            <Field label="Nom *" icon={User} value={form.nom}
              onChange={v => setForm(f => ({ ...f, nom: v }))} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <Field label="Matricule *" icon={Hash} placeholder="CMR-00XX" value={form.matricule}
              onChange={v => setForm(f => ({ ...f, matricule: v }))} />
            <Field label="Téléphone" icon={Phone} placeholder="+237 ..." value={form.telephone}
              onChange={v => setForm(f => ({ ...f, telephone: v }))} />
          </div>

          {/* Compte */}
          <Field label="Nom d'utilisateur *" icon={User} value={form.username}
            onChange={v => setForm(f => ({ ...f, username: v }))} />
          <Field label="Email *" icon={Mail} type="email" value={form.email}
            onChange={v => setForm(f => ({ ...f, email: v }))} />

          {/* Mot de passe */}
          <div>
            <label className="block text-xs font-medium text-gray-700 dark:text-gray-200 mb-1">Mot de passe *</label>
            <div className="relative">
              <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-600 dark:text-gray-400" />
              <input
                type={showPassword ? 'text' : 'password'}
                value={form.password}
                onChange={e => setForm(f => ({ ...f, password: e.target.value }))}
                required minLength={8}
                className="w-full pl-10 pr-10 py-2 rounded-lg border border-gray-200 dark:border-gray-700 bg-white dark:bg-asecna-bg text-gray-900 dark:text-gray-900 dark:text-white focus:ring-2 focus:ring-asecna-blue focus:border-transparent outline-none text-sm"
                placeholder="Minimum 8 caractères"
              />
              <button type="button" onClick={() => setShowPassword(v => !v)}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-600 dark:text-gray-400 hover:text-gray-600 dark:text-gray-300">
                {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
          </div>
          <Field label="Confirmer le mot de passe *" icon={Lock} type="password"
            value={form.password_confirm}
            onChange={v => setForm(f => ({ ...f, password_confirm: v }))} />

          {/* Motif suppléance */}
          <div>
            <label className="block text-xs font-medium text-gray-700 dark:text-gray-200 mb-1">
              Motif de la suppléance *
            </label>
            <textarea
              value={form.motif_supplance}
              onChange={e => setForm(f => ({ ...f, motif_supplance: e.target.value }))}
              required rows={2}
              placeholder="Ex : Chef titulaire en arrêt maladie longue durée du 15/06 au 30/09…"
              className="w-full px-3 py-2 rounded-lg border border-gray-200 dark:border-gray-700 bg-white dark:bg-asecna-bg text-gray-900 dark:text-gray-900 dark:text-white focus:ring-2 focus:ring-asecna-blue focus:border-transparent outline-none text-sm resize-none"
            />
          </div>

          <button
            type="submit" disabled={loading}
            className="w-full py-2.5 rounded-lg bg-gradient-to-r from-asecna-blue to-asecna-blue-dark text-gray-900 dark:text-white font-semibold shadow-lg hover:shadow-xl disabled:opacity-60 transition-shadow mt-4"
          >
            {loading ? 'Inscription…' : "Demander l'accès suppléance"}
          </button>
        </form>

        <p className="text-[10px] text-center text-asecna-muted dark:text-gray-600 dark:text-gray-400 mt-4">
          Cette demande sera soumise à validation par la hiérarchie ASECNA.
        </p>
      </div>
    </div>
  )
}

function Field({
  label, icon: Icon, value, onChange, type = 'text', placeholder,
}: {
  label: string
  icon: React.ElementType
  value: string
  onChange: (v: string) => void
  type?: string
  placeholder?: string
}) {
  return (
    <div>
      <label className="block text-xs font-medium text-gray-700 dark:text-gray-200 mb-1">{label}</label>
      <div className="relative">
        <Icon className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-600 dark:text-gray-400" />
        <input
          type={type}
          value={value}
          onChange={e => onChange(e.target.value)}
          required={label.includes('*')}
          placeholder={placeholder}
          className="w-full pl-10 pr-3 py-2 rounded-lg border border-gray-200 dark:border-gray-700 bg-white dark:bg-asecna-bg text-gray-900 dark:text-gray-900 dark:text-white focus:ring-2 focus:ring-asecna-blue focus:border-transparent outline-none text-sm"
        />
      </div>
    </div>
  )
}
