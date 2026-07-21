import { useEffect, useState } from 'react'
import { api } from '../api/client'
import { useFilters } from '../context/FilterContext'

export default function Segments() {
  const { filters } = useFilters()
  const [segments, setSegments] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    api.segments().then(setSegments).catch((e) => setError(e.message))
  }, [])

  if (error) return <div className="error">{error}</div>
  if (!segments.length) return <div className="loading">Inferring segments…</div>

  const visible = filters.segment
    ? segments.filter((s) => s.name.toLowerCase().includes(filters.segment.toLowerCase()))
    : segments

  return (
    <div>
      <header className="page-header">
        <div>
          <h2>Segments</h2>
          <p>Segments inferred from review language — for targeting interviews, not for feature specs.</p>
        </div>
      </header>
      <div className="card-grid">
        {visible.map((s) => (
          <article className="card" key={s.segment_id}>
            <h3>{s.name}</h3>
            <div className="meta-row">
              <span className="chip">n={s.size}</span>
              <span className="chip info">experiment: {s.willingness_to_experiment}</span>
            </div>
            <p className="small"><strong>Discovery behaviour:</strong> {s.discovery_behaviour}</p>
            <p className="small"><strong>Shopping behaviour:</strong> {s.shopping_behaviour}</p>
            <div>
              <div className="muted small">Top frustrations / pain points</div>
              <ul className="list-clean small">
                {(s.top_frustrations || []).map((f, i) => <li key={i}>{f}</li>)}
              </ul>
            </div>
            <div>
              <div className="muted small">Opportunity signals (research, not solutions)</div>
              <ul className="list-clean small">
                {(s.opportunities || []).map((o, i) => <li key={i}>{o}</li>)}
              </ul>
            </div>
            {(s.evidence_reviews || []).slice(0, 2).map((r) => (
              <div className="quote" key={r.review_id}>“{r.text}”</div>
            ))}
          </article>
        ))}
      </div>
    </div>
  )
}
