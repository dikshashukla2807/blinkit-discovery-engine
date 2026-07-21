import { useEffect, useState } from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { api } from '../api/client'
import Metric from '../components/Metric'

const PIE_COLORS = ['#0d7a3f', '#c45c26', '#1f5f8b', '#6b7c72', '#a15c12']

function heatColor(v) {
  const t = Math.min(1, Math.max(0, v || 0))
  const g = Math.round(120 + t * 80)
  const r = Math.round(230 - t * 140)
  const b = Math.round(200 - t * 120)
  return `rgb(${r},${g},${b})`
}

export default function Overview() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.overview().then(setData).catch((e) => setError(e.message))
  }, [])

  if (error) return <div className="error">{error}. Is the API running?</div>
  if (!data) return <div className="loading">Loading research overview…</div>

  const sourceData = Object.entries(data.source_breakdown || {}).map(([name, value]) => ({ name, value }))
  const segments = data.user_segments || []
  const heatmap = data.confidence_heatmap || []
  const segmentNames = segments.slice(0, 8).map((s) => s.name)

  return (
    <div>
      <header className="page-header">
        <div>
          <h2>Overview</h2>
          <p>{data.business_goal}</p>
        </div>
      </header>

      <div className="grid-stats">
        <Metric label="Total Reviews" value={data.total_reviews?.toLocaleString?.() || data.total_reviews} />
        <Metric label="Themes" value={data.total_themes} />
        <Metric label="Opportunities" value={data.total_opportunities} />
        <Metric label="Segments" value={data.total_segments} />
      </div>

      <div className="panel-grid">
        <div className="panel">
          <h3>Top Problems</h3>
          {(data.top_problems || []).map((p) => (
            <div key={p.theme_id} style={{ marginBottom: 12 }}>
              <strong>{p.title}</strong>
              <div className="meta-row" style={{ marginTop: 6 }}>
                <span className="chip">freq {p.frequency}</span>
                <span className="chip warn">severity {p.severity}</span>
                <span className="chip muted">conf {p.confidence}</span>
              </div>
            </div>
          ))}
        </div>
        <div className="panel">
          <h3>Top Opportunities</h3>
          {(data.top_opportunities || []).map((o) => (
            <div key={o.opportunity_id} style={{ marginBottom: 12 }}>
              <div className="small">{o.statement}</div>
              <div className="meta-row" style={{ marginTop: 6 }}>
                <span className="chip info">{o.impact}</span>
                <span className="chip muted">conf {o.confidence}</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="panel-grid">
        <div className="panel">
          <h3>Source Mix</h3>
          <div style={{ width: '100%', height: 240 }}>
            <ResponsiveContainer>
              <PieChart>
                <Pie data={sourceData} dataKey="value" nameKey="name" outerRadius={90} label>
                  {sourceData.map((_, i) => (
                    <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="panel">
          <h3>Shopping Habit Insights</h3>
          <div style={{ width: '100%', height: 240 }}>
            <ResponsiveContainer>
              <BarChart data={data.shopping_habit_insights || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#d5e0d8" />
                <XAxis dataKey="label" tick={{ fontSize: 11 }} interval={0} angle={-12} textAnchor="end" height={70} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#0d7a3f" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="panel-grid">
        <div className="panel">
          <h3>Category Discovery Barriers</h3>
          {(data.category_discovery_barriers || []).map((b, i) => (
            <div key={i} className="small" style={{ marginBottom: 8 }}>
              <strong>{b.theme}</strong>
              <div className="muted">freq {b.frequency} · severity {b.severity} · conf {b.confidence}</div>
            </div>
          ))}
        </div>
        <div className="panel">
          <h3>User Segments</h3>
          <div style={{ width: '100%', height: 260 }}>
            <ResponsiveContainer>
              <BarChart data={segments.slice(0, 8)} layout="vertical" margin={{ left: 24 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#d5e0d8" />
                <XAxis type="number" />
                <YAxis type="category" dataKey="name" width={130} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="size" fill="#c45c26" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="panel full">
        <h3>Confidence Heatmap — Theme × Segment share</h3>
        <p className="section-note">Cell value = share of theme evidence attributed to that segment.</p>
        <div className="heatmap">
          <div className="heatmap-row">
            <div className="heatmap-label" />
            {segmentNames.map((n) => (
              <div key={n} className="heatmap-label" style={{ textAlign: 'center' }}>{n.split(' ')[0]}</div>
            ))}
          </div>
          {heatmap.map((row) => (
            <div className="heatmap-row" key={row.theme_id}>
              <div className="heatmap-label">{row.theme}</div>
              {segmentNames.map((n) => (
                <div
                  key={n}
                  className="heatmap-cell"
                  style={{ background: heatColor(row[n]), color: (row[n] || 0) > 0.35 ? '#fff' : '#14201a' }}
                  title={`${n}: ${row[n]}`}
                >
                  {row[n] ?? 0}
                </div>
              ))}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
