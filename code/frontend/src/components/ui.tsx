// Composants partages - Design corporate (style AdminLTE / Bootstrap 5).
// Support light + dark.

import { ReactNode } from 'react'

// ─── Badge statut ─────────────────────────────────────────────────────────────
type BadgeVariant = 'green' | 'amber' | 'red' | 'blue' | 'gray' | 'purple'
const BADGE_STYLES: Record<BadgeVariant, string> = {
  green:  'bg-green-100 text-green-800 border border-green-200 dark:bg-green-900/30 dark:text-green-300 dark:border-green-800',
  amber:  'bg-amber-100 text-amber-800 border border-amber-200 dark:bg-amber-900/30 dark:text-amber-300 dark:border-amber-800',
  red:    'bg-red-100 text-red-800 border border-red-200 dark:bg-red-900/30 dark:text-red-300 dark:border-red-800',
  blue:   'bg-blue-100 text-blue-800 border border-blue-200 dark:bg-blue-900/30 dark:text-blue-300 dark:border-blue-800',
  gray:   'bg-slate-100 dark:bg-slate-700 text-slate-700 dark:text-slate-200 border border-slate-200 dark:bg-slate-700/40 dark:text-slate-200 dark:border-slate-600',
  purple: 'bg-purple-100 text-purple-800 border border-purple-200 dark:bg-purple-900/30 dark:text-purple-300 dark:border-purple-800',
}
export function Badge({ label, variant = 'gray' }: { label: string; variant?: BadgeVariant }) {
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-semibold ${BADGE_STYLES[variant]}`}>
      {label}
    </span>
  )
}

// ─── Stat Card (KPI) ──────────────────────────────────────────────────────────
export function StatCard({
  label, value, icon: Icon, color = 'blue', trend,
}: {
  label: string
  value: number | string
  icon: React.ElementType
  color?: 'green' | 'amber' | 'red' | 'blue' | 'purple'
  trend?: { value: string; up: boolean }
}) {
  const iconBg: Record<string, string> = {
    green:  'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400',
    amber:  'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400',
    red:    'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400',
    blue:   'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400',
    purple: 'bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400',
  }
  return (
    <div className="flex items-center gap-4 p-5 rounded-md bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 shadow-card hover:shadow-card-hover transition-shadow">
      <div className={`w-14 h-14 rounded-md flex items-center justify-center flex-shrink-0 ${iconBg[color]}`}>
        <Icon className="w-7 h-7" />
      </div>
      <div className="min-w-0">
        <p className="text-xs uppercase tracking-wide text-slate-500 dark:text-slate-400 font-semibold">{label}</p>
        <p className="text-2xl font-bold text-slate-900 dark:text-slate-100 mt-0.5 leading-tight">{value}</p>
        {trend && (
          <p className={`text-xs mt-0.5 font-medium ${trend.up ? 'text-green-700 dark:text-green-400' : 'text-red-700 dark:text-red-400'}`}>
            {trend.up ? '+' : '-'} {trend.value}
          </p>
        )}
      </div>
    </div>
  )
}

// ─── SmallBox AdminLTE ───────────────────────────────────────────────────────
// Grande carte colorée avec chiffre + label + icone + footer cliquable
export function SmallBox({
  value, label, icon: Icon, color = 'blue', footerLabel = "Plus d'infos", onClick,
}: {
  value: number | string
  label: string
  icon: React.ElementType
  color?: 'blue' | 'green' | 'yellow' | 'red' | 'cyan' | 'purple'
  footerLabel?: string
  onClick?: () => void
}) {
  const palette: Record<string, string> = {
    blue:   'bg-blue-500 text-white',
    green:  'bg-green-600 text-white',
    yellow: 'bg-yellow-400 text-slate-900 dark:text-white',
    red:    'bg-red-500 text-white',
    cyan:   'bg-cyan-500 text-white',
    purple: 'bg-purple-500 text-white',
  }
  const isYellow = color === 'yellow'
  return (
    <div className={`rounded-md overflow-hidden shadow-card ${palette[color]}`}>
      <div className="relative p-5">
        <div className="pr-16">
          <p className="text-4xl font-bold leading-none">{value}</p>
          <p className={`mt-2 text-sm font-medium ${isYellow ? 'text-slate-900 dark:text-white/80' : 'text-white/90'}`}>{label}</p>
        </div>
        <Icon
          className={`absolute right-4 top-1/2 -translate-y-1/2 w-16 h-16 ${isYellow ? 'text-slate-900 dark:text-white/30' : 'text-white/40'}`}
        />
      </div>
      <button
        type="button"
        onClick={onClick}
        className={`w-full flex items-center justify-between px-4 py-2 text-xs font-medium bg-black/10 hover:bg-black/20 transition-colors ${
          isYellow ? 'text-slate-900 dark:text-white' : 'text-white'
        }`}
      >
        <span>{footerLabel}</span>
        <span aria-hidden>&rarr;</span>
      </button>
    </div>
  )
}

// ─── Page Header ──────────────────────────────────────────────────────────────
export function PageHeader({
  title, subtitle, action,
}: { title: string; subtitle?: string; action?: ReactNode }) {
  return (
    <div className="flex items-start justify-between mb-6 pb-4 border-b border-slate-200 dark:border-slate-700 animate-fadeIn">
      <div>
        {subtitle && (
          <p className="text-xs text-slate-500 dark:text-slate-400 uppercase tracking-wider font-semibold mb-1">
            {subtitle}
          </p>
        )}
        <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-100">{title}</h1>
      </div>
      {action && <div className="flex-shrink-0">{action}</div>}
    </div>
  )
}

// ─── Empty State ──────────────────────────────────────────────────────────────
export function EmptyState({ icon: Icon, title, subtitle }: { icon: React.ElementType; title: string; subtitle?: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      <div className="p-4 rounded-full bg-slate-100 dark:bg-slate-700 mb-4">
        <Icon className="w-8 h-8 text-slate-500 dark:text-slate-400" />
      </div>
      <p className="text-slate-900 dark:text-slate-100 font-semibold text-base">{title}</p>
      {subtitle && <p className="text-slate-500 dark:text-slate-400 text-sm mt-1 max-w-md">{subtitle}</p>}
    </div>
  )
}

// ─── Skeleton ─────────────────────────────────────────────────────────────────
export function Skeleton({ className = '' }: { className?: string }) {
  return <div className={`animate-pulse bg-slate-200 dark:bg-slate-700 rounded ${className}`} />
}

// ─── Table ────────────────────────────────────────────────────────────────────
export function Table({
  headers, children, loading,
}: { headers: string[]; children: ReactNode; loading?: boolean }) {
  return (
    <div className="overflow-x-auto rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 shadow-card">
      <table className="w-full text-sm">
        <thead className="bg-slate-50 dark:bg-slate-900/40 sticky top-0">
          <tr className="border-b border-slate-200 dark:border-slate-700">
            {headers.map(h => (
              <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {loading
            ? Array.from({ length: 5 }).map((_, i) => (
                <tr key={i} className="border-b border-slate-100 dark:border-slate-700/50">
                  {headers.map(h => (
                    <td key={h} className="px-4 py-3">
                      <Skeleton className="h-4 w-full" />
                    </td>
                  ))}
                </tr>
              ))
            : children}
        </tbody>
      </table>
    </div>
  )
}

// ─── Card ────────────────────────────────────────────────────────────────────
export function Card({ children, className = '' }: { children: ReactNode; className?: string }) {
  return (
    <div className={`bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-md shadow-card ${className}`}>
      {children}
    </div>
  )
}

// ─── Bouton ──────────────────────────────────────────────────────────────────
type BtnVariant = 'primary' | 'secondary' | 'danger' | 'ghost' | 'success'
export function Btn({
  children, onClick, variant = 'primary', disabled, size = 'md', className = '', type = 'button',
}: {
  children: ReactNode
  onClick?: () => void
  variant?: BtnVariant
  disabled?: boolean
  size?: 'sm' | 'md' | 'lg'
  className?: string
  type?: 'button' | 'submit'
}) {
  const base = 'inline-flex items-center gap-2 font-medium rounded-md transition-colors disabled:opacity-60 disabled:cursor-not-allowed border'
  const sizes = { sm: 'px-3 py-1.5 text-xs', md: 'px-4 py-2 text-sm', lg: 'px-5 py-2.5 text-base' }
  const variants: Record<BtnVariant, string> = {
    primary:   'bg-asecna-primary hover:bg-asecna-primary-hover text-white border-asecna-primary',
    secondary: 'bg-white dark:bg-slate-700 hover:bg-slate-50 dark:hover:bg-slate-600 text-slate-900 dark:text-slate-100 border-slate-200 dark:border-slate-600',
    danger:    'bg-red-600 hover:bg-red-700 text-white border-red-600',
    ghost:     'bg-transparent hover:bg-slate-100 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 border-transparent',
    success:   'bg-green-600 hover:bg-green-700 text-white border-green-600',
  }
  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      className={`${base} ${sizes[size]} ${variants[variant]} ${className}`}
    >
      {children}
    </button>
  )
}

// --- Input --------------------------------------------------------------------
export function Input({
  value, onChange, type = 'text', placeholder, required, disabled, className = '', label,
}: {
  value: string
  onChange: (v: string) => void
  type?: string
  placeholder?: string
  required?: boolean
  disabled?: boolean
  className?: string
  label?: string
}) {
  const input = (
    <input
      type={type}
      value={value}
      onChange={(e) => onChange(e.target.value)}
      placeholder={placeholder}
      required={required}
      disabled={disabled}
      className={`w-full px-3 py-2 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-900 dark:text-slate-100 placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:ring-2 focus:ring-blue-500/40 focus:border-blue-500 outline-none text-sm disabled:opacity-60 ${className}`}
    />
  )
  if (!label) return input
  return (
    <label className="block space-y-1">
      <span className="block text-xs font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">{label}</span>
      {input}
    </label>
  )
}

// --- Textarea -----------------------------------------------------------------
export function Textarea({
  value, onChange, placeholder, rows = 3, className = '', label,
}: {
  value: string
  onChange: (v: string) => void
  placeholder?: string
  rows?: number
  className?: string
  label?: string
}) {
  const el = (
    <textarea
      value={value}
      onChange={(e) => onChange(e.target.value)}
      placeholder={placeholder}
      rows={rows}
      className={`w-full px-3 py-2 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-900 dark:text-slate-100 placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:ring-2 focus:ring-blue-500/40 focus:border-blue-500 outline-none text-sm resize-y ${className}`}
    />
  )
  if (!label) return el
  return (
    <label className="block space-y-1">
      <span className="block text-xs font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">{label}</span>
      {el}
    </label>
  )
}

// --- Select -------------------------------------------------------------------
export function Select({
  value, onChange, options, placeholder, className = '', label, children,
}: {
  value: string
  onChange: (v: string) => void
  options?: { value: string; label: string }[]
  placeholder?: string
  className?: string
  label?: string
  children?: ReactNode
}) {
  const el = (
    <select
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className={`w-full px-3 py-2 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-blue-500/40 focus:border-blue-500 outline-none text-sm ${className}`}
    >
      {placeholder && <option value="">{placeholder}</option>}
      {options && options.map((o) => (
        <option key={o.value} value={o.value}>{o.label}</option>
      ))}
      {children}
    </select>
  )
  if (!label) return el
  return (
    <label className="block space-y-1">
      <span className="block text-xs font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">{label}</span>
      {el}
    </label>
  )
}

// --- Modal --------------------------------------------------------------------
export function Modal({
  open, onClose, title, children, footer,
}: {
  open: boolean
  onClose: () => void
  title: string
  children: ReactNode
  footer?: ReactNode
}) {
  if (!open) return null
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50" onClick={onClose}>
      <div
        className="bg-white dark:bg-slate-800 rounded-md shadow-lg border border-slate-200 dark:border-slate-700 max-w-lg w-full max-h-[90vh] overflow-hidden flex flex-col"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="px-5 py-3 border-b border-slate-200 dark:border-slate-700 flex items-center justify-between">
          <h3 className="text-base font-semibold text-slate-900 dark:text-slate-100">{title}</h3>
          <button
            type="button"
            onClick={onClose}
            className="text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 text-xl leading-none"
          >
            &times;
          </button>
        </div>
        <div className="p-5 overflow-y-auto flex-1">{children}</div>
        {footer && (
          <div className="px-5 py-3 border-t border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900/40 flex justify-end gap-2">
            {footer}
          </div>
        )}
      </div>
    </div>
  )
}

// --- ProgressBar --------------------------------------------------------------
export function ProgressBar({
  value, max = 100, color = 'blue', showLabel = false,
}: {
  value: number
  max?: number
  color?: 'blue' | 'green' | 'yellow' | 'red'
  showLabel?: boolean
}) {
  const pct = Math.min(100, Math.max(0, (value / max) * 100))
  const palette: Record<string, string> = {
    blue:   'bg-blue-500',
    green:  'bg-green-500',
    yellow: 'bg-yellow-400',
    red:    'bg-red-500',
  }
  return (
    <div className="w-full">
      <div className="w-full h-2 bg-slate-200 dark:bg-slate-700 rounded-full overflow-hidden">
        <div
          className={`h-full ${palette[color]} transition-all`}
          style={{ width: `${pct}%` }}
        />
      </div>
      {showLabel && (
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">{Math.round(pct)}%</p>
      )}
    </div>
  )
}
