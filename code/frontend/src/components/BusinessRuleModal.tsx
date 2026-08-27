/**
 * Modale professionnelle pour afficher les regles metier ASECNA
 * (conge deja pris, chevauchement, quota depasse, action interdite...).
 *
 * Utilisation :
 *   showBusinessRule({
 *     type: 'blocked' | 'quota' | 'conflict' | 'forbidden' | 'info',
 *     title: 'Congé annuel déjà pris',
 *     message: '...',
 *     details: '...' (optionnel),
 *   })
 *
 * A monter une fois dans App.tsx :  <BusinessRuleModal />
 */
import { useEffect, useState } from 'react'
import {
  AlertTriangle, ShieldAlert, CalendarX2, Ban, Info as InfoIcon, X,
} from 'lucide-react'

export type BusinessRuleType = 'blocked' | 'quota' | 'conflict' | 'forbidden' | 'info'

export interface BusinessRulePayload {
  type: BusinessRuleType
  title: string
  message: string
  details?: string
  actionLabel?: string
  onAction?: () => void
}

const EVENT_NAME = 'asecna:businessRule'

/** Déclenche l'ouverture de la modale depuis n'importe où dans l'app. */
export function showBusinessRule(payload: BusinessRulePayload) {
  window.dispatchEvent(new CustomEvent<BusinessRulePayload>(EVENT_NAME, { detail: payload }))
}

/** Composant modale — à monter une seule fois au niveau App. */
export default function BusinessRuleModal() {
  const [payload, setPayload] = useState<BusinessRulePayload | null>(null)

  useEffect(() => {
    const handler = (e: Event) => setPayload((e as CustomEvent<BusinessRulePayload>).detail)
    window.addEventListener(EVENT_NAME, handler)
    return () => window.removeEventListener(EVENT_NAME, handler)
  }, [])

  useEffect(() => {
    if (!payload) return
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') setPayload(null) }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [payload])

  if (!payload) return null

  const cfg = STYLE[payload.type]

  return (
    <div className="fixed inset-0 z-[1000] flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-fadeIn"
         onClick={() => setPayload(null)}>
      <div
        onClick={e => e.stopPropagation()}
        className="w-full max-w-md bg-white dark:bg-slate-800 rounded-xl shadow-2xl overflow-hidden animate-scaleIn"
        role="dialog" aria-modal="true"
      >
        {/* Header dégradé */}
        <div className={`h-2 bg-gradient-to-r ${cfg.headerGradient}`} />

        <div className="p-6">
          {/* Icone + type */}
          <div className="flex items-start justify-between mb-4">
            <div className="flex items-center gap-3">
              <div className={`w-12 h-12 rounded-full flex items-center justify-center ${cfg.iconBg}`}>
                <cfg.Icon className={`w-6 h-6 ${cfg.iconColor}`} />
              </div>
              <div>
                <span className={`inline-block text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded ${cfg.badgeBg} ${cfg.badgeText}`}>
                  {cfg.label}
                </span>
                <h3 className="text-lg font-semibold text-slate-900 dark:text-white leading-tight mt-1">
                  {payload.title}
                </h3>
              </div>
            </div>
            <button
              onClick={() => setPayload(null)}
              className="p-1 rounded-md hover:bg-slate-100 dark:hover:bg-slate-700 text-slate-400 hover:text-slate-600"
              aria-label="Fermer"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Message principal */}
          <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
            {payload.message}
          </p>

          {/* Justification / détails */}
          {payload.details && (
            <div className={`mt-4 p-3 rounded-md border-l-4 ${cfg.detailBorder} ${cfg.detailBg}`}>
              <p className="text-xs uppercase tracking-wider font-semibold text-slate-500 dark:text-slate-400 mb-1">
                Justification
              </p>
              <p className="text-sm text-slate-700 dark:text-slate-200">
                {payload.details}
              </p>
            </div>
          )}

          {/* Actions */}
          <div className="mt-6 flex justify-end gap-2">
            {payload.actionLabel && payload.onAction && (
              <button
                onClick={() => { payload.onAction!(); setPayload(null) }}
                className={`px-4 py-2 rounded-md text-sm font-semibold text-white ${cfg.actionBg}`}
              >
                {payload.actionLabel}
              </button>
            )}
            <button
              onClick={() => setPayload(null)}
              className="px-4 py-2 rounded-md text-sm font-semibold border border-slate-300 dark:border-slate-600 text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-700"
            >
              J'ai compris
            </button>
          </div>
        </div>
      </div>

      {/* Animations Tailwind arbitrary (via style tag pour supporter sans plugin) */}
      <style>{`
        @keyframes fadeIn { from { opacity: 0 } to { opacity: 1 } }
        @keyframes scaleIn { from { opacity: 0; transform: translateY(8px) scale(.96) } to { opacity: 1; transform: translateY(0) scale(1) } }
        .animate-fadeIn { animation: fadeIn .15s ease-out }
        .animate-scaleIn { animation: scaleIn .2s cubic-bezier(.34,1.56,.64,1) }
      `}</style>
    </div>
  )
}

// ─── Styles par type ─────────────────────────────────────────────────────────
const STYLE: Record<BusinessRuleType, {
  Icon: React.ElementType
  label: string
  headerGradient: string
  iconBg: string; iconColor: string
  badgeBg: string; badgeText: string
  detailBorder: string; detailBg: string
  actionBg: string
}> = {
  blocked: {
    Icon: CalendarX2,
    label: 'Congé déjà pris',
    headerGradient: 'from-rose-500 to-red-600',
    iconBg: 'bg-rose-100 dark:bg-rose-900/30',
    iconColor: 'text-rose-600 dark:text-rose-400',
    badgeBg: 'bg-rose-100 dark:bg-rose-900/40',
    badgeText: 'text-rose-700 dark:text-rose-300',
    detailBorder: 'border-rose-400',
    detailBg: 'bg-rose-50 dark:bg-rose-900/10',
    actionBg: 'bg-rose-600 hover:bg-rose-700',
  },
  quota: {
    Icon: AlertTriangle,
    label: 'Quota dépassé',
    headerGradient: 'from-amber-500 to-orange-600',
    iconBg: 'bg-amber-100 dark:bg-amber-900/30',
    iconColor: 'text-amber-600 dark:text-amber-400',
    badgeBg: 'bg-amber-100 dark:bg-amber-900/40',
    badgeText: 'text-amber-700 dark:text-amber-300',
    detailBorder: 'border-amber-400',
    detailBg: 'bg-amber-50 dark:bg-amber-900/10',
    actionBg: 'bg-amber-600 hover:bg-amber-700',
  },
  conflict: {
    Icon: ShieldAlert,
    label: 'Conflit d\'effectif',
    headerGradient: 'from-orange-500 to-red-500',
    iconBg: 'bg-orange-100 dark:bg-orange-900/30',
    iconColor: 'text-orange-600 dark:text-orange-400',
    badgeBg: 'bg-orange-100 dark:bg-orange-900/40',
    badgeText: 'text-orange-700 dark:text-orange-300',
    detailBorder: 'border-orange-400',
    detailBg: 'bg-orange-50 dark:bg-orange-900/10',
    actionBg: 'bg-orange-600 hover:bg-orange-700',
  },
  forbidden: {
    Icon: Ban,
    label: 'Action impossible',
    headerGradient: 'from-slate-600 to-slate-800',
    iconBg: 'bg-slate-100 dark:bg-slate-700',
    iconColor: 'text-slate-700 dark:text-slate-300',
    badgeBg: 'bg-slate-200 dark:bg-slate-700',
    badgeText: 'text-slate-700 dark:text-slate-200',
    detailBorder: 'border-slate-400',
    detailBg: 'bg-slate-50 dark:bg-slate-900/40',
    actionBg: 'bg-slate-700 hover:bg-slate-800',
  },
  info: {
    Icon: InfoIcon,
    label: 'Information',
    headerGradient: 'from-blue-500 to-indigo-600',
    iconBg: 'bg-blue-100 dark:bg-blue-900/30',
    iconColor: 'text-blue-600 dark:text-blue-400',
    badgeBg: 'bg-blue-100 dark:bg-blue-900/40',
    badgeText: 'text-blue-700 dark:text-blue-300',
    detailBorder: 'border-blue-400',
    detailBg: 'bg-blue-50 dark:bg-blue-900/10',
    actionBg: 'bg-blue-600 hover:bg-blue-700',
  },
}
