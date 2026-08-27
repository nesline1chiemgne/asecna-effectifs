import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  MessageSquare,
  X,
  ChevronDown,
  ChevronRight,
  Loader2,
  Clock,
  Headphones,
  Users,
  Palmtree,
  Plane,
  AlertTriangle,
  GraduationCap,
  Calendar,
  ExternalLink,
  ArrowLeft,
  LucideIcon,
} from 'lucide-react'
import { useAuth } from '../contexts/AuthContext'
import { chatbotService } from '../services/api'

// Route de destination selon la categorie de question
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

// -------- Types (miroir du backend) --------------------------------------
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

const CATEGORY_ICON: Record<string, LucideIcon> = {
  Effectifs:      Users,
  'Congés':       Palmtree,
  Conges:         Palmtree,
  Missions:       Plane,
  Alertes:        AlertTriangle,
  'Compétences':  GraduationCap,
  Competences:    GraduationCap,
  Planning:       Calendar,
}

/**
 * Bulle flottante en bas a droite - style corporate AdminLTE.
 */
export default function ChatBubble() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)
  const [categories, setCategories] = useState<Record<string, CategoryBlock>>({})
  const [expanded, setExpanded] = useState<Record<string, boolean>>({})
  const [loadingCatalog, setLoadingCatalog] = useState(false)
  const [loadingCode, setLoadingCode] = useState<string | null>(null)
  const [answer, setAnswer] = useState<AnswerData | null>(null)

  // Navigation vers la page correspondant a la categorie de la reponse
  const goToModule = () => {
    if (!answer?.categorie) return
    const route = CATEGORY_ROUTE[answer.categorie]
    if (!route) return
    setOpen(false)
    navigate(route)
  }

  useEffect(() => {
    if (!open || Object.keys(categories).length > 0) return
    setLoadingCatalog(true)
    chatbotService
      .getQuestions()
      .then((r) => {
        const cats = (r.data?.categories ?? {}) as Record<string, CategoryBlock>
        setCategories(cats)
        const first = Object.keys(cats)[0]
        if (first) setExpanded({ [first]: true })
      })
      .catch(() => { /* ignore */ })
      .finally(() => setLoadingCatalog(false))
  }, [open, categories])

  const toggle = (name: string) =>
    setExpanded((prev) => ({ ...prev, [name]: !prev[name] }))

  const ask = async (code: string) => {
    if (loadingCode) return
    // Vider immediatement l'ancienne reponse pour n'afficher que la nouvelle
    setAnswer(null)
    setLoadingCode(code)
    try {
      const r = await chatbotService.ask(code)
      setAnswer(r.data)
    } catch {
      setAnswer({
        code,
        question: '',
        categorie: null,
        answer: 'Erreur de communication avec le serveur. Réessayez plus tard.',
        data: [],
        timestamp: new Date().toISOString(),
      })
    } finally {
      setLoadingCode(null)
    }
  }

  return (
    <>
      {/* Panneau */}
      {open && (
        <div className="fixed bottom-24 right-6 z-50 w-[400px] max-w-[calc(100vw-3rem)] h-[600px] max-h-[calc(100vh-8rem)] flex flex-col bg-white dark:bg-slate-800 rounded-md shadow-2xl border border-slate-200 dark:border-slate-700 overflow-hidden animate-slide-up">
          {/* Header */}
          <div className="flex items-center justify-between p-4 bg-asecna-primary text-white">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-md bg-white/15 flex items-center justify-center">
                <Headphones className="w-5 h-5" />
              </div>
              <div>
                <p className="font-semibold text-sm">Tour de Contrôle</p>
                <p className="text-[11px] text-white/80 flex items-center gap-1">
                  <span className="w-1.5 h-1.5 bg-green-400 rounded-full" />
                  Menu guidé · {user?.prenom ?? 'chef'}
                </p>
              </div>
            </div>
            <button
              onClick={() => setOpen(false)}
              className="p-1.5 rounded hover:bg-white/15 transition-colors"
              aria-label="Fermer"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          {/* Corps */}
          <div className="flex-1 overflow-y-auto p-3 space-y-3 bg-slate-50 dark:bg-slate-900">
            {/* Loader pendant qu'une reponse arrive */}
            {loadingCode && !answer && (
              <div className="flex flex-col items-center justify-center py-10 text-center">
                <Loader2 className="w-8 h-8 text-blue-500 animate-spin mb-2" />
                <p className="text-xs text-slate-500 dark:text-slate-400">Recherche en cours...</p>
              </div>
            )}

            {answer && (
              <div className="rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 shadow-card">
                <div className="px-3 py-2 border-b border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900/40 flex items-start justify-between gap-2">
                  <div className="flex-1 min-w-0">
                    <p className="text-[10px] uppercase tracking-wider text-asecna-primary dark:text-blue-400 font-bold">
                      {answer.categorie ?? 'Réponse'}
                    </p>
                    <p className="text-xs font-semibold text-slate-900 dark:text-slate-100 leading-tight">
                      {answer.question}
                    </p>
                    <p className="text-[10px] text-slate-500 dark:text-slate-400 flex items-center gap-1 mt-1">
                      <Clock className="w-2.5 h-2.5" />
                      {new Date(answer.timestamp).toLocaleTimeString('fr-FR', {
                        hour: '2-digit',
                        minute: '2-digit',
                      })}
                    </p>
                  </div>
                  <button
                    onClick={() => setAnswer(null)}
                    className="flex-shrink-0 p-1 rounded hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-500 dark:text-slate-400"
                    title="Retour aux questions"
                  >
                    <ArrowLeft className="w-3.5 h-3.5" />
                  </button>
                </div>
                <pre className="p-3 whitespace-pre-wrap text-[11px] text-slate-800 dark:text-slate-200 font-sans leading-relaxed max-h-56 overflow-y-auto">
                  {answer.answer}
                </pre>
                {answer.categorie && CATEGORY_ROUTE[answer.categorie] && (
                  <div className="p-2 border-t border-slate-200 dark:border-slate-700">
                    <button
                      onClick={goToModule}
                      className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded bg-blue-600 hover:bg-blue-700 text-white text-xs font-medium transition-colors"
                    >
                      <ExternalLink className="w-3.5 h-3.5" />
                      Voir dans le module {answer.categorie}
                    </button>
                  </div>
                )}
              </div>
            )}

            {!answer && loadingCatalog && (
              <div className="flex items-center gap-2 text-xs text-slate-500 dark:text-slate-400 p-2">
                <Loader2 className="w-3.5 h-3.5 animate-spin" /> Chargement des questions…
              </div>
            )}

            {/* Categories cachees quand une reponse est affichee : on ne voit QUE la reponse */}
            {!answer && !loadingCatalog &&
              Object.entries(categories).map(([name, block]) => {
                const isOpen = !!expanded[name]
                const CatIcon = CATEGORY_ICON[name] ?? MessageSquare
                return (
                  <div
                    key={name}
                    className="rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 overflow-hidden"
                  >
                    <button
                      onClick={() => toggle(name)}
                      className="w-full flex items-center justify-between px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-700/40 transition-colors"
                    >
                      <span className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-slate-100">
                        <CatIcon className="w-4 h-4 text-asecna-primary dark:text-blue-400" />
                        {name}
                        <span className="text-[10px] text-slate-500 dark:text-slate-400 font-normal">
                          ({block.questions.length})
                        </span>
                      </span>
                      {isOpen ? (
                        <ChevronDown className="w-3.5 h-3.5 text-slate-400 dark:text-slate-500 dark:text-slate-400" />
                      ) : (
                        <ChevronRight className="w-3.5 h-3.5 text-slate-400 dark:text-slate-500 dark:text-slate-400" />
                      )}
                    </button>
                    {isOpen && (
                      <div className="border-t border-slate-200 dark:border-slate-700 divide-y divide-slate-100 dark:divide-slate-700/50">
                        {block.questions.map((q) => {
                          const isLoading = loadingCode === q.code
                          const isActive = answer?.code === q.code
                          return (
                            <button
                              key={q.code}
                              onClick={() => ask(q.code)}
                              disabled={!!loadingCode}
                              className={`w-full text-left px-3 py-2 text-[11px] leading-snug transition-colors ${
                                isActive
                                  ? 'bg-asecna-blue-light dark:bg-blue-900/30 text-asecna-primary dark:text-blue-300 border-l-4 border-asecna-primary dark:border-blue-400'
                                  : 'text-slate-800 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-700/40 border-l-4 border-transparent'
                              } disabled:opacity-50`}
                            >
                              <span className="flex items-center gap-1.5">
                                {isLoading && <Loader2 className="w-3 h-3 animate-spin flex-shrink-0" />}
                                <span>{q.question}</span>
                              </span>
                            </button>
                          )
                        })}
                      </div>
                    )}
                  </div>
                )
              })}
          </div>

          <div className="px-3 py-2 border-t border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-center">
            <p className="text-[10px] text-slate-500 dark:text-slate-400">
              Assistant guidé · 15 questions ASECNA
            </p>
          </div>
        </div>
      )}

      {/* Bouton flottant sobre */}
      <button
        onClick={() => setOpen((o) => !o)}
        className="fixed bottom-6 right-6 z-50 w-14 h-14 rounded-full bg-asecna-primary hover:bg-asecna-primary-hover text-white flex items-center justify-center shadow-lg transition-colors"
        aria-label="Ouvrir l'assistant"
        title="Assistant Tour de Contrôle"
      >
        {open ? <X className="w-6 h-6" /> : <MessageSquare className="w-6 h-6" />}
      </button>
    </>
  )
}
