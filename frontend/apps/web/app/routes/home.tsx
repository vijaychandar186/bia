import { useEffect, useState } from "react"
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts"

import { Badge } from "@workspace/ui/components/badge"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@workspace/ui/components/card"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@workspace/ui/components/table"

import type { Route } from "./+types/home"

const API_BASE = import.meta.env.VITE_API_BASE ?? ""

type TreatmentPeriod = {
  start: string
  end: string
  duration_days: number
}

type SummaryRow = {
  Group: string
  Period: string
  "Mean Revenue ($)": number
}

type TimeseriesPoint = {
  date: string
  treatment: number
  control: number
}

type RegressionStats = {
  coef: number
  pvalue: number
  r_squared: number
  n_obs: number
}

type Regressions = {
  treatment_effect: RegressionStats
  randomization_check: RegressionStats
  effectiveness_log: RegressionStats
  effectiveness_level: RegressionStats
}

type LoaderData = {
  period: TreatmentPeriod
  summaryRows: SummaryRow[]
  timeseries: { data: TimeseriesPoint[]; treatment_window: { start: string; end: string } }
  regressions: Regressions
  error: string | null
}

export async function clientLoader(): Promise<LoaderData> {
  try {
    const [periodRes, summaryRes, tsRes, regRes] = await Promise.all([
      fetch(`${API_BASE}/api/treatment-period`),
      fetch(`${API_BASE}/api/summary`),
      fetch(`${API_BASE}/api/revenue-timeseries`),
      fetch(`${API_BASE}/api/regressions`),
    ])
    const period: TreatmentPeriod = await periodRes.json()
    const summaryData: { rows: SummaryRow[] } = await summaryRes.json()
    const tsData: {
      dates: string[]
      treatment: number[]
      control: number[]
      treatment_window: { start: string; end: string }
    } = await tsRes.json()
    const regressionsData: Regressions = await regRes.json()

    const timeseriesData: TimeseriesPoint[] = tsData.dates.map((date, i) => ({
      date,
      treatment: tsData.treatment[i],
      control: tsData.control[i],
    }))

    return {
      period,
      summaryRows: summaryData.rows,
      timeseries: { data: timeseriesData, treatment_window: tsData.treatment_window },
      regressions: regressionsData,
      error: null,
    }
  } catch {
    return {
      period: { start: "–", end: "–", duration_days: 0 },
      summaryRows: [],
      timeseries: { data: [], treatment_window: { start: "", end: "" } },
      regressions: {
        treatment_effect: { coef: 0, pvalue: 0, r_squared: 0, n_obs: 0 },
        randomization_check: { coef: 0, pvalue: 0, r_squared: 0, n_obs: 0 },
        effectiveness_log: { coef: 0, pvalue: 0, r_squared: 0, n_obs: 0 },
        effectiveness_level: { coef: 0, pvalue: 0, r_squared: 0, n_obs: 0 },
      },
      error: "API unavailable — start the Python server with: uv run uvicorn api:app --reload",
    }
  }
}

function pvalBadge(p: number) {
  if (p < 0.001) return <Badge className="bg-green-100 text-green-800 text-xs">p &lt; 0.001</Badge>
  if (p < 0.05) return <Badge className="bg-yellow-100 text-yellow-800 text-xs">p = {p.toFixed(3)}</Badge>
  return <Badge variant="outline" className="text-xs">p = {p.toFixed(3)} (n.s.)</Badge>
}

function StatCard({
  title,
  value,
  subtitle,
}: {
  title: string
  value: string
  subtitle?: string
}) {
  return (
    <Card>
      <CardContent className="pt-6">
        <p className="text-sm text-muted-foreground">{title}</p>
        <p className="text-2xl font-semibold mt-1">{value}</p>
        {subtitle && <p className="text-xs text-muted-foreground mt-1">{subtitle}</p>}
      </CardContent>
    </Card>
  )
}

function RegressionCard({
  title,
  description,
  stats,
  coefLabel,
  pctScale,
}: {
  title: string
  description: string
  stats: RegressionStats
  coefLabel: string
  pctScale?: boolean
}) {
  const pctChange = pctScale ? (Math.exp(stats.coef) - 1) * 100 : null

  return (
    <Card>
      <CardHeader className="pb-2">
        <CardTitle className="text-base">{title}</CardTitle>
        <CardDescription className="text-xs">{description}</CardDescription>
      </CardHeader>
      <CardContent className="space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-sm text-muted-foreground">{coefLabel}</span>
          <span className="font-mono text-sm font-medium">{stats.coef.toFixed(4)}</span>
        </div>
        {pctChange !== null && (
          <div className="flex items-center justify-between">
            <span className="text-sm text-muted-foreground">Approx. % change</span>
            <span className={`font-mono text-sm font-medium ${pctChange < 0 ? "text-red-600" : "text-green-600"}`}>
              {pctChange > 0 ? "+" : ""}{pctChange.toFixed(2)}%
            </span>
          </div>
        )}
        <div className="flex items-center justify-between">
          <span className="text-sm text-muted-foreground">Significance</span>
          {pvalBadge(stats.pvalue)}
        </div>
        <div className="flex items-center justify-between">
          <span className="text-sm text-muted-foreground">R²</span>
          <span className="font-mono text-sm">{stats.r_squared.toFixed(4)}</span>
        </div>
        <div className="flex items-center justify-between">
          <span className="text-sm text-muted-foreground">Observations</span>
          <span className="font-mono text-sm">{stats.n_obs.toLocaleString()}</span>
        </div>
      </CardContent>
    </Card>
  )
}

const chartFmt = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 })

function useIsMobile() {
  const [isMobile, setIsMobile] = useState(false)
  useEffect(() => {
    const check = () => setIsMobile(window.innerWidth < 640)
    check()
    window.addEventListener("resize", check)
    return () => window.removeEventListener("resize", check)
  }, [])
  return isMobile
}

export default function Home({ loaderData }: Route.ComponentProps) {
  const { period, summaryRows, timeseries, regressions, error } = loaderData
  const isMobile = useIsMobile()

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b">
        <div className="max-w-7xl mx-auto px-6 py-5">
          <h1 className="text-2xl font-semibold">eBay Advertising Effectiveness</h1>
          <p className="text-sm text-muted-foreground mt-1">
            Difference-in-Differences analysis across Designated Market Areas · 2012
          </p>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8 space-y-8">
        {error && (
          <div className="rounded-md bg-yellow-50 border border-yellow-200 px-4 py-3 text-sm text-yellow-800">
            ⚠ {error}
          </div>
        )}

        {/* Stat strip */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <StatCard
            title="Treatment window"
            value={period.duration_days ? `${period.duration_days} days` : "–"}
            subtitle={period.start !== "–" ? `${period.start} → ${period.end}` : undefined}
          />
          <StatCard
            title="Ad pause effect (log model)"
            value={
              regressions.effectiveness_log.coef
                ? `${((Math.exp(regressions.effectiveness_log.coef) - 1) * 100).toFixed(2)}%`
                : "–"
            }
            subtitle="Revenue change vs. control (post-treatment)"
          />
          <StatCard
            title="Randomisation check"
            value={regressions.randomization_check.pvalue > 0.05 ? "Confirmed ✓" : "Imbalance detected"}
            subtitle={`p = ${regressions.randomization_check.pvalue.toFixed(3)} (pre-treatment balance)`}
          />
        </div>

        {/* Time series chart */}
        <Card>
          <CardHeader>
            <CardTitle>Average Daily Revenue by Group</CardTitle>
            <CardDescription>
              Blue shaded area = treatment period (ads paused in treatment DMAs)
            </CardDescription>
          </CardHeader>
          <CardContent>
            {timeseries.data.length > 0 ? (
              <ResponsiveContainer width="100%" height={isMobile ? 260 : 320}>
                <LineChart
                  data={timeseries.data}
                  margin={{ top: 4, right: 8, bottom: isMobile ? 32 : 4, left: isMobile ? 0 : 16 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                  <XAxis
                    dataKey="date"
                    tickFormatter={(d: string) => d.slice(5)}
                    tick={{ fontSize: isMobile ? 10 : 11, textAnchor: "end" }}
                    angle={-40}
                    height={isMobile ? 48 : 36}
                    interval={Math.floor(timeseries.data.length / (isMobile ? 5 : 8))}
                  />
                  <YAxis
                    tickFormatter={(v) =>
                      isMobile
                        ? `$${(Number(v) / 1000).toFixed(0)}k`
                        : chartFmt.format(Number(v))
                    }
                    tick={{ fontSize: isMobile ? 10 : 11 }}
                    width={isMobile ? 44 : 72}
                  />
                  <Tooltip
                    formatter={(v) => chartFmt.format(Number(v))}
                    labelFormatter={(d) => `Date: ${d}`}
                    contentStyle={{ fontSize: 12 }}
                  />
                  <Legend wrapperStyle={{ fontSize: 12 }} />
                  {timeseries.treatment_window.start && (
                    <>
                      <ReferenceLine
                        x={timeseries.treatment_window.start}
                        stroke="#60a5fa"
                        strokeDasharray="4 2"
                        label={
                          isMobile
                            ? undefined
                            : { value: "Pause start", fontSize: 10, fill: "#60a5fa" }
                        }
                      />
                      <ReferenceLine
                        x={timeseries.treatment_window.end}
                        stroke="#60a5fa"
                        strokeDasharray="4 2"
                        label={
                          isMobile
                            ? undefined
                            : { value: "Pause end", fontSize: 10, fill: "#60a5fa" }
                        }
                      />
                    </>
                  )}
                  <Line
                    type="monotone"
                    dataKey="treatment"
                    name="Treatment Group"
                    stroke="#ef4444"
                    dot={false}
                    strokeWidth={1.5}
                  />
                  <Line
                    type="monotone"
                    dataKey="control"
                    name="Control Group"
                    stroke="#1e293b"
                    dot={false}
                    strokeWidth={1.5}
                  />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <p className="text-sm text-muted-foreground py-16 text-center">No data — start the API server</p>
            )}
          </CardContent>
        </Card>

        {/* Revenue summary table */}
        <Card>
          <CardHeader>
            <CardTitle>Mean Revenue by Group × Period</CardTitle>
            <CardDescription>
              All four experimental cells — the basis for difference-in-differences estimation
            </CardDescription>
          </CardHeader>
          <CardContent>
            {summaryRows.length > 0 ? (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Group</TableHead>
                    <TableHead>Period</TableHead>
                    <TableHead className="text-right">Mean Daily Revenue</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {summaryRows.map((row, i) => (
                    <TableRow key={i}>
                      <TableCell className="font-medium">{row.Group}</TableCell>
                      <TableCell>{row.Period}</TableCell>
                      <TableCell className="text-right font-mono">
                        {chartFmt.format(row["Mean Revenue ($)"])}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            ) : (
              <p className="text-sm text-muted-foreground py-4 text-center">No data — start the API server</p>
            )}
          </CardContent>
        </Card>

        {/* Regression results */}
        <section>
          <h2 className="text-lg font-semibold mb-4">Regression Results</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <RegressionCard
              title="Part C — Treatment Effect"
              description="log(revenue) ~ period | treatment group only"
              stats={regressions.treatment_effect}
              coefLabel="Period coefficient"
              pctScale
            />
            <RegressionCard
              title="Part D — Randomisation Check"
              description="log(revenue) ~ group | pre-treatment only"
              stats={regressions.randomization_check}
              coefLabel="Group coefficient"
              pctScale
            />
            <RegressionCard
              title="Part E — Ad Effectiveness (log)"
              description="log(revenue) ~ group | post-treatment only"
              stats={regressions.effectiveness_log}
              coefLabel="Group coefficient"
              pctScale
            />
            <RegressionCard
              title="Part F — Ad Effectiveness (level)"
              description="revenue ~ group | post-treatment only"
              stats={regressions.effectiveness_level}
              coefLabel="Group coefficient ($/DMA/day)"
            />
          </div>
        </section>

        <footer className="text-xs text-muted-foreground border-t pt-4">
          Data: eBay DMA advertising campaign, 2012 · Analysis: OLS via statsmodels · UI: shadcn/ui + recharts
        </footer>
      </main>
    </div>
  )
}
