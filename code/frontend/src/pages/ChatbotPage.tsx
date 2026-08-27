import { useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  MessageSquare, Loader2, RefreshCw, Users, Palmtree, Plane,
  AlertTriangle, GraduationCap, Calendar, Headphones, LucideIcon,
  ChevronDown, ChevronRight, ExternalLink,
} from 'lucide-react'
import { chatbotService } from '../services/api'
import { useAuth } from '../contexts/AuthContext'

// Route de destination selon la catégorie de question
const CATEGORY_ROUTE: Record<string, string> = {
  Effectifs: '/employees',
  'Congés': '/conges',
  Conges: '/conges',
  Missions: '/missions',
  Alertes: '/coulissement',
  'Compétences': '/competences',
  Competences: '/competences',
  Planning: '/employees',
}

interface PredefinedQuestion {
  code: string
  question: string
  ordre: number
}
interface CategoryBlock {
  key: string
  icone: string
  questions: PredefinedQuestion[]
}
interface AnswerData {
  code: string
  question: string
  categorie: string | null
  answer: string
  data: Record<string, unknown>[]
  timestamp: string
}

type CatColor = 'blue' | 'green' | 'cyan' | 'red' | 'yellow' | 'purple'

const CATEGORY_META: Record<string, { icon: LucideIcon; color: CatColor }> = {
  Effectifs:      { icon: Users, color: 'blue' },
  'Congés':       { icon: Palmtree, color: 'green' },
  Conges:         { icon: Palmtree, color: 'green' },
  Missions:       { icon: Plane, color: 'cyan' },
  Alertes:        { icon: AlertTriangle, color: 'red' },
  'Compétences':  { icon: GraduationCap, color: 'yellow' },
  Competences:    { icon: GraduationCap, color: 'yellow' },
  Planning:       { icon: Calendar, color: 'purple' },
}

const COLOR_BG: Record<CatColor, string> = {
  blue: 'bg-blue-500 text-white',
  green: 'bg-green-600 text-white',
  cyan: 'bg-cyan-500 text-white',
  red: 'bg-red-500 text-white',
  yellow: 'bg-yellow-400 text-slate-900',
  purple: 'bg-purple-500 text-white',
}

export default function ChatbotPage() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [categories, setCategories] = useState<Record<string, CategoryBlock>>({})
  const [expanded, setExpanded] = useState<Record<string, boolean>>({})
  const [loadingCatalog, setLoadingCatalog] = useState(true)
  const [loadingCode, setLoadingCode] = useState<string | null>(null)
  const [answer, setAnswer] = useState<AnswerData | null>(null)
  const [errorMsg, setErrorMsg] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    setLoadingCatalog(true)
    chatbotService.getQuestions()
      .then(r => {
        if (cancelled) return
        const cats = (r.data?.categories ?? {}) as Record<string, CategoryBlock>
        setCategories(cats)
      })
      .catch(() => { if (!cancelled) setErrorMsg('Impossible de charger le catalogue.') })
      .finally(() => { if (!cancelled) setLoadingCatalog(false) })
    return () => { cancelled = true }
  }, [])

  const toggleCategory = (name: string) => setExpanded(prev => ({ ...prev, [name]: !prev[name] }))

  const askQuestion = async (code: string) => {
    if (loadingCode) return
    // Vider immédiatement l'ancienne réponse pour ne pas garder l'ancienne question à l'écran
    setAnswer(null)
    setLoadingCode(code)
    setErrorMsg(null)
    try {
      const r = await chatbotService.ask(code)
      setAnswer(r.data)
    } catch {
      setErrorMsg('La requête a échoué.')
    } finally {
      setLoadingCode(null)
    }
  }

  const dataColumns = useMemo(() => {
    if (!answer?.data || answer.data.length === 0) return [] as string[]
    return Object.keys(answer.data[0])
  }, [answer])

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-md bg-blue-600 flex items-center justify-center">
            <Headphones className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="font-semibold text-slate-900 dark:text-slate-100">Assistant Tour de Contrôle</h1>
            <p className="text-xs text-slate-500 dark:text-slate-400">Menu guidé · {user?.prenom ?? 'Utilisateur'}</p>
          </div>
        </div>
        {answer && (
          <button
            onClick={() => setAnswer(null)}
            className="flex items-center gap-2 text-xs px-3 py-2 rounded border border-slate-200 dark:border-slate-600 text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-700"
          >
            <RefreshCw className="w-3.5 h-3.5" /> Nouvelle question
          </button>
        )}
      </div>

      {/* Corps 2 colonnes */}
      <div className="flex-1 overflow-y-auto p-6 grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.4fr)] bg-slate-100 dark:bg-slate-900">
        {/* Colonne gauche : categories */}
        <div className="space-y-3">
          <p className="text-xs uppercase tracking-wider text-slate-500 dark:text-slate-400 font-semibold mb-2">
            Choisissez une catégorie :
          </p>

          {loadingCatalog && (
            <div className="flex items-center gap-2 text-slate-500 dark:text-slate-400 text-sm">
              <Loader2 className="w-4 h-4 animate-spin" /> Chargement...
            </div>
          )}

          {errorMsg && (
            <div className="p-3 rounded bg-red-50 dark:bg-red-900/20 text-red-700 dark:text-red-300 text-sm border border-red-200 dark:border-red-800">
              {errorMsg}
            </div>
          )}

          {!loadingCatalog && Object.entries(categories).map(([name, block]) => {
            const meta = CATEGORY_META[name] ?? { icon: MessageSquare, color: 'blue' as CatColor }
            const isOpen = !!expanded[name]
            const CatIcon = meta.icon
            return (
              <div key={name} className="rounded-md overflow-hidden shadow-card">
                <button
                  onClick={() => toggleCategory(name)}
                  className={`w-full ${COLOR_BG[meta.color]} hover:brightness-110 transition-all p-4 text-left flex items-center justify-between`}
                >
                  <div>
                    <p className="text-2xl font-bold leading-none">{block.questions.length}</p>
                    <p className="mt-1 text-sm font-medium">{name}</p>
                  </div>
                  <CatIcon className="w-10 h-10 opacity-40" />
                </button>
                {isOpen && (
                  <div className="bg-white dark:bg-slate-800 border-t border-slate-200 dark:border-slate-700 divide-y divide-slate-100 dark:divide-slate-700">
                    {block.questions.map(q => (
                      <button
                        key={q.code}
                        onClick={() => askQuestion(q.code)}
                        disabled={!!loadingCode}
                        className="w-full text-left px-4 py-2.5 text-sm text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-700 flex items-center gap-2 disabled:opacity-50"
                      >
                        {loadingCode === q.code
                          ? <Loader2 className="w-3.5 h-3.5 animate-spin flex-shrink-0" />
                          : <ChevronRight className="w-3.5 h-3.5 flex-shrink-0 text-slate-400" />}
                        <span className="flex-1">{q.question}</span>
                      </button>
                    ))}
                  </div>
                )}
                {!isOpen && (
                  <button
                    onClick={() => toggleCategory(name)}
                    className="w-full bg-white dark:bg-slate-800 border-t border-slate-200 dark:border-slate-700 text-xs text-slate-500 dark:text-slate-400 py-1.5 flex items-center justify-center gap-1 hover:bg-slate-50 dark:hover:bg-slate-700"
                  >
                    <ChevronDown className="w-3 h-3" /> Voir les questions
                  </button>
                )}
              </div>
            )
          })}
        </div>

        {/* Colonne droite : reponse */}
        <div className="flex flex-col bg-white dark:bg-slate-800 rounded-md border border-slate-200 dark:border-slate-700 overflow-hidden">
          {loadingCode && !answer ? (
            <div className="flex-1 flex flex-col items-center justify-center text-center p-8">
              <Loader2 className="w-12 h-12 text-blue-500 animate-spin mb-4" />
              <p className="text-slate-500 dark:text-slate-400 text-sm">
                Recherche en cours...
              </p>
            </div>
          ) : answer ? (
            <div className="flex flex-col h-full">
              <div className="px-5 py-3 border-b border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900/40">
                <p className="text-xs uppercase tracking-wider text-blue-600 dark:text-blue-400 font-bold">
                  {answer.categorie ?? 'Réponse'}
                </p>
                <p className="text-sm font-semibold text-slate-900 dark:text-slate-100 mt-1">{answer.question}</p>
              </div>
              <div className="flex-1 overflow-y-auto p-5 space-y-4">
                <div className="rounded-md bg-slate-50 dark:bg-slate-900/40 border border-slate-200 dark:border-slate-700 p-4">
                  <pre className="whitespace-pre-wrap text-sm text-slate-800 dark:text-slate-200 font-sans leading-relaxed">
                    {answer.answer}
                  </pre>
                </div>

                {/* Bouton "Voir dans l'application" selon la catégorie */}
                {answer.categorie && CATEGORY_ROUTE[answer.categorie] && (
                  <button
                    onClick={() => navigate(CATEGORY_ROUTE[answer.categorie as string])}
                    className="w-full flex items-center justify-center gap-2 px-4 py-2.5 rounded-md bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium transition-colors shadow-sm"
                  >
                    <ExternalLink className="w-4 h-4" />
                    Voir dans le module {answer.categorie}
                  </button>
                )}
                {answer.data && answer.data.length > 0 && (
                  <div className="rounded-md border border-slate-200 dark:border-slate-700 overflow-hidden">
                    <div className="px-4 py-2 bg-slate-50 dark:bg-slate-900/40 border-b border-slate-200 dark:border-slate-700">
                      <p className="text-xs font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">
                        Détails ({answer.data.length} ligne{answer.data.length > 1 ? 's' : ''})
                      </p>
                    </div>
                    <div className="overflow-x-auto max-h-80">
                      <table className="w-full text-xs">
                        <thead className="bg-slate-50 dark:bg-slate-900/40 sticky top-0">
                          <tr>
                            {dataColumns.map(col => (
                              <th key={col} className="px-3 py-2 text-left text-xs font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">
                                {col}
                              </th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {answer.data.map((row, i) => (
                            <tr key={i} className="border-t border-slate-100 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-900/40">
                              {dataColumns.map(col => (
                                <td key={col} className="px-3 py-2 text-slate-700 dark:text-slate-300">
                                  {String(row[col] ?? '')}
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-center p-8">
              <MessageSquare className="w-16 h-16 text-slate-300 dark:text-slate-600 mb-4" />
              <p className="text-slate-500 dark:text-slate-400 text-sm">
                Sélectionnez une question pour afficher la réponse.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
