import { FormEvent, useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { Lock, Mail, Eye, EyeOff, UserPlus, AlertCircle } from 'lucide-react'
import { useAuth } from '../contexts/AuthContext'
import ThemeToggle from '../components/ThemeToggle'

export default function LoginPage() {
  const navigate = useNavigate()
  const { login } = useAuth()

  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [remember, setRemember] = useState(false)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await login(username, password)
      navigate('/dashboard')
    } catch {
      setError('Identifiants invalides')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen grid lg:grid-cols-2 bg-white dark:bg-slate-900">
      {/* COLONNE GAUCHE : formulaire */}
      <div className="flex flex-col justify-between px-6 py-8 lg:px-16 lg:py-12 relative">
        <div className="absolute top-4 right-4">
          <ThemeToggle />
        </div>

        <div className="flex-1 flex flex-col justify-center max-w-md w-full mx-auto">
          <h1 className="text-3xl font-bold text-slate-900 dark:text-white">Se connecter</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-2 mb-8">
            Entrez votre matricule et votre mot de passe pour acceder au progiciel.
          </p>

          {error && (
            <div className="mb-4 p-3 rounded border border-red-200 dark:border-red-800 bg-red-50 dark:bg-red-900/20 text-red-800 dark:text-red-300 text-sm flex items-start gap-2">
              <AlertCircle className="w-4 h-4 flex-shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">
                Matricule <span className="text-red-500">*</span>
              </label>
              <div className="relative">
                <input
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  required
                  placeholder="cmr0001"
                  className="w-full pl-3 pr-10 py-2.5 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:ring-2 focus:ring-blue-500/40 focus:border-blue-500 outline-none text-sm transition-colors"
                />
                <Mail className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400 pointer-events-none" />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">
                Mot de passe <span className="text-red-500">*</span>
              </label>
              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  placeholder="Entrez votre mot de passe"
                  className="w-full pl-3 pr-10 py-2.5 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:ring-2 focus:ring-blue-500/40 focus:border-blue-500 outline-none text-sm transition-colors"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((v) => !v)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-300"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <label className="flex items-center gap-2 text-sm text-slate-600 dark:text-slate-400 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={remember}
                  onChange={(e) => setRemember(e.target.checked)}
                  className="rounded border-slate-300 dark:border-slate-600 accent-blue-600 w-4 h-4"
                />
                Se souvenir de moi
              </label>
              <Link to="/forgot-password" className="text-sm text-blue-600 dark:text-blue-400 hover:underline font-medium">
                Mot de passe oublié ?
              </Link>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 rounded-md bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-semibold transition-colors text-sm shadow-sm"
            >
              {loading ? 'Connexion...' : 'Se connecter'}
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-slate-600 dark:text-slate-400">
            Pas encore de compte ?{' '}
            <Link to="/register" className="inline-flex items-center gap-1 text-blue-600 dark:text-blue-400 hover:underline font-medium">
              <UserPlus className="w-3.5 h-3.5" />
              S&apos;inscrire (suppleance)
            </Link>
          </p>
        </div>

        <p className="text-center text-xs text-slate-400 dark:text-slate-500 mt-8">
          &copy; 2026 ASECNA - Representation Cameroun
        </p>
      </div>

      {/* COLONNE DROITE : branding avion */}
      <div className="hidden lg:flex relative bg-gradient-to-br from-[#0D47A1] via-[#1565C0] to-[#0D47A1] overflow-hidden">
        <img
          src="/avion-bg.jpg"
          alt="Avion ASECNA"
          className="absolute inset-0 w-full h-full object-cover opacity-25 mix-blend-luminosity"
          onError={(e) => { (e.currentTarget as HTMLImageElement).style.display = 'none' }}
        />
        <div className="absolute inset-0 bg-gradient-to-br from-[#0D47A1]/70 via-transparent to-[#0D47A1]/70" />

        <div className="relative z-10 flex flex-col items-center justify-center w-full px-12 text-center">
          <div className="w-24 h-24 bg-white rounded-2xl p-3 shadow-2xl mb-6">
            <img src="/logo-asecna.png" alt="Logo ASECNA" className="w-full h-full object-contain" />
          </div>

          <h2 className="text-4xl font-bold text-white mb-3">
            ASECNA <span className="text-orange-400">Effectifs</span>
          </h2>

          <p className="text-base text-blue-100 max-w-md leading-relaxed">
            Progiciel de gestion des effectifs et de planification pour le chef d&apos;unite CNS de la Tour de controle.
          </p>

          <div className="mt-8 flex items-center gap-3">
            <div className="w-16 h-0.5 bg-orange-400" />
            <span className="text-white text-xs uppercase tracking-widest font-medium">
              Representation Cameroun
            </span>
            <div className="w-16 h-0.5 bg-orange-400" />
          </div>

          <div className="mt-10 grid grid-cols-3 gap-8 text-white">
            <div>
              <div className="text-3xl font-bold">18</div>
              <div className="text-xs uppercase tracking-wide text-blue-200">Etats membres</div>
            </div>
            <div>
              <div className="text-3xl font-bold">16M</div>
              <div className="text-xs uppercase tracking-wide text-blue-200">km espace aerien</div>
            </div>
            <div>
              <div className="text-3xl font-bold">24/7</div>
              <div className="text-xs uppercase tracking-wide text-blue-200">Surveillance</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
