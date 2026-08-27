import { useEffect, useState } from 'react'
import {
  BarChart3, Users, Clock, AlertTriangle, RefreshCw,
  ChevronLeft, ChevronRight, Printer, CalendarDays,
  TrendingUp, TrendingDown,
} from 'lucide-react'
import { api } from '../services/api'
import { PageHeader, Card, Btn } from '../components/ui'

// ─── Types ────────────────────────────────────────────────────────────────────
interface Period {
  lundi: string; dimanche: string; semaine: number; annee: number
  offset: number; label: string
}
interface Kpis {
  agents_total: number
  heures_effectuees: number
  heures_theoriques: number
  taux_charge_pct: number
  jours_absence: number
  presents_moyen: number
}
interface AgentRow {
  id: number; agent: string; matricule: string; regime: string
  theoriques: number; effectuees: number; absences_heures: number
}
interface PresenceRow { date: string; label: string; presents: number; absents: number; total: number }
interface AbsenceType { type: string; nombre: number; color: string }
interface HeatRow { agent: string; row: number[] }
interface TrendPoint { label: string; semaine: number; annee: number; heures: number }

interface WeeklyReport {
  period: Period
  kpis: Kpis
  agents: AgentRow[]
  presence_par_jour: PresenceRow[]
  absences_par_type: AbsenceType[]
  heatmap: { jours: string[]; rows: HeatRow[] }
  tendance: TrendPoint[]
}

// ─── Page ─────────────────────────────────────────────────────────────────────
export default function AnalyticsPage() {
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [offset, setOffset] = useState(0)
  const [report, setReport] = useState<WeeklyReport | null>(null)

  const load = async (weekOffset: number) => {
    setLoading(true); setError(null)
    try {
      const { data } = await api.get<WeeklyReport>(
        `/heures/analytics/rapport-hebdo/?week_offset=${weekOffset}`,
      )
      setReport(data)
    } catch (e: any) {
      setError(e?.response?.data?.detail || 'Impossible de charger le rapport.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load(offset) /* eslint-disable-line */ }, [offset])

  const previous = () => setOffset(o => Math.max(-52, o - 1))
  const next = () => setOffset(o => Math.min(4, o + 1))
  const current = () => setOffset(0)
  const print = () => window.print()

  return (
    <div className="p-6 lg:p-8 max-w-7xl mx-auto space-y-6 print:p-0">
      <div className="print:hidden">
        <PageHeader
          title="Rapports hebdomadaires"
          subtitle="Vue synthétique de l'activité de l'unité — CNS Douala"
          action={
            <div className="flex gap-2">
              <Btn variant="secondary" size="sm" onClick={() => load(offset)}>
                <RefreshCw className="w-4 h-4" /> Actualiser
              </Btn>
              <Btn variant="primary" size="sm" onClick={print}>
                <Printer className="w-4 h-4" /> Exporter PDF
              </Btn>
            </div>
          }
        />
      </div>

      {/* ═══ SELECTEUR DE SEMAINE ═══ */}
      <WeekSelector
        period={report?.period}
        onPrev={previous} onNext={next} onToday={current}
        canPrev={offset > -52} canNext={offset < 4}
      />

      {error && (
        <div className="p-4 rounded-md bg-red-50 border border-red-200 text-red-800">
          {error}
        </div>
      )}

      {loading && !report && (
        <div className="text-slate-500 text-sm">Chargement du rapport…</div>
      )}

      {report && (
        <>
          {/* ═══ KPIs ═══ */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <GradientKpi
              icon={Users} gradient="from-blue-600 to-indigo-600"
              label="Effectif géré" value={report.kpis.agents_total}
              hint={`${report.kpis.presents_moyen} présents / jour en moy.`}
            />
            <GradientKpi
              icon={Clock} gradient="from-emerald-500 to-teal-600"
              label="Heures effectuées"
              value={`${report.kpis.heures_effectuees}h`}
              hint={`sur ${report.kpis.heures_theoriques}h théoriques`}
            />
            <GradientKpi
              icon={BarChart3} gradient="from-amber-500 to-orange-600"
              label="Taux de charge"
              value={`${report.kpis.taux_charge_pct}%`}
              hint={report.kpis.taux_charge_pct >= 90 ? 'Effectif optimal'
                : report.kpis.taux_charge_pct >= 60 ? 'Charge modérée'
                : 'Sous-charge — alertes'}
            />
            <GradientKpi
              icon={AlertTriangle} gradient="from-rose-500 to-red-600"
              label="Jours d'absence"
              value={report.kpis.jours_absence}
              hint="tous types confondus"
            />
          </div>

          {/* ═══ Graphiques principaux ═══ */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <Card className="p-5 lg:col-span-2">
              <ChartTitle
                title="Charge par agent"
                subtitle="Heures effectuées vs. théoriques cette semaine"
              />
              <ChargeBars data={report.agents} />
            </Card>

            <Card className="p-5">
              <ChartTitle
                title="Répartition des absences"
                subtitle="par catégorie (jours)"
              />
              <DonutChart data={report.absences_par_type} />
              <div className="mt-4 space-y-1">
                {report.absences_par_type.map(a => (
                  <div key={a.type} className="flex items-center justify-between text-sm">
                    <span className="flex items-center gap-2">
                      <span className="w-3 h-3 rounded-sm" style={{ background: a.color }} />
                      <span className="text-slate-600 dark:text-slate-300">{a.type}</span>
                    </span>
                    <span className="font-semibold text-slate-900 dark:text-slate-100">
                      {a.nombre} j
                    </span>
                  </div>
                ))}
              </div>
            </Card>
          </div>

          {/* ═══ Presence courbe + Tendance ═══ */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card className="p-5">
              <ChartTitle
                title="Présences quotidiennes"
                subtitle="Nombre d'agents présents jour par jour"
              />
              <LineChart data={report.presence_par_jour} maxHint={report.kpis.agents_total} />
            </Card>

            <Card className="p-5">
              <ChartTitle
                title="Tendance sur 8 semaines"
                subtitle="Heures totales effectuées"
              />
              <TrendChart data={report.tendance} />
            </Card>
          </div>

          {/* ═══ Heatmap agents x jours ═══ */}
          <Card className="p-5">
            <ChartTitle
              title="Présence détaillée"
              subtitle="Matrice agents × jours de la semaine (vert = présent, rouge = absent)"
            />
            <Heatmap data={report.heatmap} />
          </Card>

          {/* ═══ Tableau détaillé ═══ */}
          <Card className="p-5">
            <ChartTitle
              title="Détail par agent"
              subtitle="Ventilation des heures et absences"
            />
            <AgentsTable rows={report.agents} />
          </Card>

          {/* Footer PDF */}
          <div className="hidden print:block text-center text-xs text-slate-500 border-t pt-3">
            Rapport hebdomadaire ASECNA — Unité CNS Douala — Généré le {new Date().toLocaleDateString('fr-FR')}
          </div>
        </>
      )}
    </div>
  )
}

// ─── Sélecteur de semaine ────────────────────────────────────────────────────
function WeekSelector({
  period, onPrev, onNext, onToday, canPrev, canNext,
}: {
  period?: Period; onPrev: () => void; onNext: () => void; onToday: () => void
  canPrev: boolean; canNext: boolean
}) {
  const label = period?.label ?? '—'
  const num = period?.semaine ?? '—'
  return (
    <div className="flex items-center justify-between p-4 rounded-lg bg-gradient-to-r from-slate-50 to-white dark:from-slate-800 dark:to-slate-800/70 border border-slate-200 dark:border-slate-700">
      <button
        onClick={onPrev} disabled={!canPrev}
        className="p-2 rounded-md hover:bg-slate-100 dark:hover:bg-slate-700 disabled:opacity-40 print:hidden"
        aria-label="Semaine précédente"
      >
        <ChevronLeft className="w-5 h-5" />
      </button>

      <div className="flex flex-col items-center text-center">
        <div className="flex items-center gap-2 text-slate-500 dark:text-slate-400 text-xs uppercase tracking-wider">
          <CalendarDays className="w-4 h-4" />
          <span>Semaine {num}</span>
          {period?.offset === 0 && (
            <span className="px-2 py-0.5 rounded-full bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300 text-xs font-semibold">
              en cours
            </span>
          )}
        </div>
        <h2 className="text-lg lg:text-xl font-semibold text-slate-900 dark:text-white mt-1">
          {label}
        </h2>
        {period?.offset !== 0 && (
          <button
            onClick={onToday}
            className="mt-2 text-xs text-blue-600 dark:text-blue-400 hover:underline print:hidden"
          >
            Revenir à la semaine courante
          </button>
        )}
      </div>

      <button
        onClick={onNext} disabled={!canNext}
        className="p-2 rounded-md hover:bg-slate-100 dark:hover:bg-slate-700 disabled:opacity-40 print:hidden"
        aria-label="Semaine suivante"
      >
        <ChevronRight className="w-5 h-5" />
      </button>
    </div>
  )
}

// ─── KPI carte dégradée ──────────────────────────────────────────────────────
function GradientKpi({
  icon: Icon, gradient, label, value, hint,
}: {
  icon: React.ElementType; gradient: string; label: string
  value: string | number; hint?: string
}) {
  return (
    <div className={`p-5 rounded-lg text-white shadow-md bg-gradient-to-br ${gradient}`}>
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs uppercase tracking-wider opacity-90 font-semibold">{label}</p>
          <p className="text-3xl font-bold mt-1 leading-none">{value}</p>
          {hint && <p className="text-xs mt-2 opacity-80">{hint}</p>}
        </div>
        <div className="w-11 h-11 rounded-md bg-white/20 flex items-center justify-center">
          <Icon className="w-5 h-5" />
        </div>
      </div>
    </div>
  )
}

// ─── Titre de graphique ──────────────────────────────────────────────────────
function ChartTitle({ title, subtitle }: { title: string; subtitle?: string }) {
  return (
    <div className="mb-4">
      <h3 className="text-sm font-semibold text-slate-900 dark:text-white uppercase tracking-wider">
        {title}
      </h3>
      {subtitle && (
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{subtitle}</p>
      )}
    </div>
  )
}

// ─── Barres horizontales : charge par agent ─────────────────────────────────
function ChargeBars({ data }: { data: AgentRow[] }) {
  if (!data.length) return <Empty />
  return (
    <div className="space-y-2.5">
      {data.map(a => {
        const pct = a.theoriques > 0 ? (a.effectuees / a.theoriques) * 100 : 0
        const color = pct >= 90 ? '#10B981' : pct >= 60 ? '#F59E0B' : '#EF4444'
        return (
          <div key={a.id}
               className="grid grid-cols-[180px_1fr_100px] items-center gap-3 text-sm">
            <div className="truncate">
              <p className="text-slate-800 dark:text-slate-100 font-medium truncate">
                {a.agent}
              </p>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                {a.matricule} · {a.regime === 'BUREAU' ? 'Bureau' : 'Quart'}
              </p>
            </div>
            <div className="h-7 rounded-md bg-slate-100 dark:bg-slate-700 overflow-hidden relative">
              <div
                className="h-full flex items-center pl-3 text-xs text-white font-semibold transition-all"
                style={{ width: `${Math.min(100, pct)}%`, background: color }}
              >
                {a.effectuees}h
              </div>
              {pct > 100 && (
                <span className="absolute right-2 top-1/2 -translate-y-1/2 text-xs text-slate-600 dark:text-slate-300">
                  +{Math.round(pct - 100)}%
                </span>
              )}
            </div>
            <span className="text-slate-500 dark:text-slate-400 text-right tabular-nums">
              {a.effectuees}/{a.theoriques}h
            </span>
          </div>
        )
      })}
    </div>
  )
}

// ─── Donut chart SVG ────────────────────────────────────────────────────────
function DonutChart({ data }: { data: AbsenceType[] }) {
  const total = data.reduce((s, d) => s + d.nombre, 0)
  if (total === 0) {
    return (
      <div className="flex items-center justify-center h-40 text-sm text-slate-500">
        Aucune absence cette semaine
      </div>
    )
  }
  const R = 60, W = 20, CX = 80, CY = 80
  let acc = 0
  return (
    <div className="flex justify-center">
      <svg viewBox="0 0 160 160" width="160" height="160">
        {data.map((d, i) => {
          const frac = d.nombre / total
          const start = acc
          acc += frac
          const end = acc
          const path = arcPath(CX, CY, R, W, start, end)
          return <path key={i} d={path} fill={d.color} />
        })}
        <text x={CX} y={CY - 4} textAnchor="middle"
              className="fill-slate-900 dark:fill-white text-xl font-bold">
          {total}
        </text>
        <text x={CX} y={CY + 14} textAnchor="middle"
              className="fill-slate-500 text-[10px] uppercase tracking-wider">
          jours
        </text>
      </svg>
    </div>
  )
}

function arcPath(cx: number, cy: number, r: number, w: number, s: number, e: number) {
  const a1 = 2 * Math.PI * s - Math.PI / 2
  const a2 = 2 * Math.PI * e - Math.PI / 2
  const large = (e - s) > 0.5 ? 1 : 0
  const x1 = cx + r * Math.cos(a1), y1 = cy + r * Math.sin(a1)
  const x2 = cx + r * Math.cos(a2), y2 = cy + r * Math.sin(a2)
  const ri = r - w
  const x3 = cx + ri * Math.cos(a2), y3 = cy + ri * Math.sin(a2)
  const x4 = cx + ri * Math.cos(a1), y4 = cy + ri * Math.sin(a1)
  return `M ${x1} ${y1} A ${r} ${r} 0 ${large} 1 ${x2} ${y2} L ${x3} ${y3} A ${ri} ${ri} 0 ${large} 0 ${x4} ${y4} Z`
}

// ─── Line chart présence ────────────────────────────────────────────────────
function LineChart({ data, maxHint }: { data: PresenceRow[]; maxHint: number }) {
  if (!data.length) return <Empty />
  const W = 500, H = 200, P = 30
  const max = Math.max(maxHint, ...data.map(d => d.total))
  const pts = data.map((d, i) => {
    const x = P + (i * (W - 2 * P)) / (data.length - 1 || 1)
    const y = H - P - (d.presents / max) * (H - 2 * P)
    return { x, y, d }
  })
  const path = pts.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ')
  const area = `${path} L ${pts.at(-1)!.x} ${H - P} L ${pts[0].x} ${H - P} Z`
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-52">
      {/* grid */}
      {[0, 0.25, 0.5, 0.75, 1].map(f => {
        const y = H - P - f * (H - 2 * P)
        return <line key={f} x1={P} y1={y} x2={W - P} y2={y}
                     stroke="currentColor" className="text-slate-200 dark:text-slate-700"
                     strokeDasharray="2 3" />
      })}
      {/* area */}
      <path d={area} fill="url(#gradLine)" opacity="0.3" />
      <defs>
        <linearGradient id="gradLine" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#10B981" stopOpacity="0.7" />
          <stop offset="1" stopColor="#10B981" stopOpacity="0.05" />
        </linearGradient>
      </defs>
      <path d={path} stroke="#10B981" strokeWidth="2.5" fill="none" strokeLinecap="round" strokeLinejoin="round" />
      {pts.map((p, i) => (
        <g key={i}>
          <circle cx={p.x} cy={p.y} r="4" fill="white" stroke="#10B981" strokeWidth="2" />
          <text x={p.x} y={p.y - 10} textAnchor="middle"
                className="fill-slate-700 dark:fill-slate-200 text-[10px] font-semibold">
            {p.d.presents}
          </text>
          <text x={p.x} y={H - 8} textAnchor="middle"
                className="fill-slate-500 text-[10px]">
            {p.d.label}
          </text>
        </g>
      ))}
    </svg>
  )
}

// ─── Trend chart ────────────────────────────────────────────────────────────
function TrendChart({ data }: { data: TrendPoint[] }) {
  if (!data.length) return <Empty />
  const first = data[0].heures, last = data.at(-1)!.heures
  const delta = last - first
  const up = delta >= 0
  const W = 500, H = 200, P = 30
  const max = Math.max(1, ...data.map(d => d.heures))
  const min = Math.min(...data.map(d => d.heures))
  const range = max - min || 1
  const pts = data.map((d, i) => {
    const x = P + (i * (W - 2 * P)) / (data.length - 1 || 1)
    const y = H - P - ((d.heures - min) / range) * (H - 2 * P)
    return { x, y, d }
  })
  const path = pts.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ')
  return (
    <div>
      <div className="flex items-baseline justify-between mb-2">
        <div>
          <span className="text-2xl font-bold text-slate-900 dark:text-white tabular-nums">
            {last}h
          </span>
          <span className="ml-2 text-xs text-slate-500">semaine courante</span>
        </div>
        <span className={`inline-flex items-center gap-1 text-sm font-semibold ${up ? 'text-green-600' : 'text-red-600'}`}>
          {up ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
          {delta >= 0 ? '+' : ''}{delta}h sur 8 sem.
        </span>
      </div>
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-40">
        {[0, 0.5, 1].map(f => {
          const y = H - P - f * (H - 2 * P)
          return <line key={f} x1={P} y1={y} x2={W - P} y2={y}
                       stroke="currentColor" className="text-slate-200 dark:text-slate-700"
                       strokeDasharray="2 3" />
        })}
        <path d={path} stroke="#0D47A1" strokeWidth="2.5" fill="none"
              strokeLinecap="round" strokeLinejoin="round" />
        {pts.map((p, i) => (
          <g key={i}>
            <circle cx={p.x} cy={p.y} r={i === pts.length - 1 ? 5 : 3}
                    fill={i === pts.length - 1 ? '#0D47A1' : 'white'}
                    stroke="#0D47A1" strokeWidth="2" />
            <text x={p.x} y={H - 8} textAnchor="middle"
                  className="fill-slate-500 text-[10px]">
              {p.d.label}
            </text>
          </g>
        ))}
      </svg>
    </div>
  )
}

// ─── Heatmap agents × jours ─────────────────────────────────────────────────
function Heatmap({ data }: { data: { jours: string[]; rows: HeatRow[] } }) {
  if (!data.rows.length) return <Empty />
  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse">
        <thead>
          <tr>
            <th className="text-left text-xs uppercase tracking-wider text-slate-500 py-2 pr-4 font-semibold">
              Agent
            </th>
            {data.jours.map(j => (
              <th key={j} className="text-center text-xs uppercase tracking-wider text-slate-500 py-2 px-2 font-semibold">
                {j}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.rows.map((r, i) => (
            <tr key={i}>
              <td className="text-sm text-slate-800 dark:text-slate-100 py-1.5 pr-4 font-medium">
                {r.agent}
              </td>
              {r.row.map((v, j) => (
                <td key={j} className="py-1 px-1">
                  <div className="h-7 w-full rounded"
                       title={v === 1 ? 'Présent' : 'Absent'}
                       style={{
                         background: v === 1 ? '#10B98122' : '#EF444422',
                         border: `1px solid ${v === 1 ? '#10B98166' : '#EF444466'}`,
                       }}>
                    <div className="w-full h-full flex items-center justify-center">
                      <span className={`w-2.5 h-2.5 rounded-full ${v === 1 ? 'bg-green-500' : 'bg-red-500'}`} />
                    </div>
                  </div>
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

// ─── Table détaillée ────────────────────────────────────────────────────────
function AgentsTable({ rows }: { rows: AgentRow[] }) {
  if (!rows.length) return <Empty />
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="text-left text-xs uppercase tracking-wider text-slate-500 dark:text-slate-400 border-b border-slate-200 dark:border-slate-700">
            <th className="py-2 pr-4 font-semibold">Agent</th>
            <th className="py-2 px-2 font-semibold">Matricule</th>
            <th className="py-2 px-2 font-semibold">Régime</th>
            <th className="py-2 px-2 font-semibold text-right">Théoriques</th>
            <th className="py-2 px-2 font-semibold text-right">Effectuées</th>
            <th className="py-2 px-2 font-semibold text-right">Absences (h)</th>
            <th className="py-2 pl-2 font-semibold text-right">Écart</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(a => {
            const ecart = a.effectuees - a.theoriques
            const pct = a.theoriques > 0 ? Math.round((a.effectuees / a.theoriques) * 100) : 0
            const color = pct >= 90 ? 'text-green-600' : pct >= 60 ? 'text-amber-600' : 'text-red-600'
            return (
              <tr key={a.id} className="border-b border-slate-100 dark:border-slate-700/50">
                <td className="py-2 pr-4 text-slate-800 dark:text-slate-100 font-medium">{a.agent}</td>
                <td className="py-2 px-2 text-slate-500 dark:text-slate-400">{a.matricule}</td>
                <td className="py-2 px-2 text-slate-500 dark:text-slate-400">
                  {a.regime === 'BUREAU' ? 'Bureau' : 'Quart'}
                </td>
                <td className="py-2 px-2 text-right tabular-nums text-slate-500 dark:text-slate-400">{a.theoriques}</td>
                <td className={`py-2 px-2 text-right tabular-nums font-semibold ${color}`}>{a.effectuees}</td>
                <td className="py-2 px-2 text-right tabular-nums text-slate-500 dark:text-slate-400">{a.absences_heures}</td>
                <td className={`py-2 pl-2 text-right tabular-nums font-semibold ${ecart >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                  {ecart >= 0 ? '+' : ''}{ecart}h
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

function Empty() {
  return (
    <div className="flex items-center justify-center h-40 text-sm text-slate-500 dark:text-slate-400">
      Aucune donnée pour cette semaine.
    </div>
  )
}
