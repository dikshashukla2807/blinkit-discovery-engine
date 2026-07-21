import { useEffect, useState } from 'react'
import { api } from '../api/client'

export default function Opportunities() {
  const [items, setItems] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    api.opportunities().then(setItems).catch((e) => setError(e.message))
  }, [])

  if (error) return <div className="error">{error}</div>
  if (!items.length) return <div className="loading">Discovering opportunities…</div>

  return (
    <div>
      <header className="page-header">
        <div>
          <h2>Opportunities</h2>
          <p>
            Product opportunities describe unmet conditions worth researching.
            This page intentionally contains <strong>no feature ideas</strong>.
          </p>
        </div>
      </header>
      <div className="card-grid">
        {items.map((o) => (
          <article className="card" key={o.opportunity_id}>
            <h3>{o.opportunity_statement}</h3>
            <div className="meta-row">
              <span className="chip">confidence {o.confidence_score}</span>
              <span className="chip warn">{o.estimated_impact}</span>
            </div>
            <p className="small"><strong>Why this exists:</strong> {o.why_it_exists}</p>
            <p className="small"><strong>Root cause:</strong> {o.root_cause}</p>
            <p className="small"><strong>Business value:</strong> {o.business_value}</p>
            <p className="small"><strong>Metric:</strong> {o.business_metric_affected}</p>
            <p className="small"><strong>Segments:</strong> {(o.affected_user_segment || []).join(', ')}</p>
            <div>
              <div className="muted small">Evidence</div>
              {(o.evidence || []).slice(0, 2).map((r, i) => (
                <div className="quote" key={r.review_id || i} style={{ marginTop: 6 }}>
                  “{r.text}”
                </div>
              ))}
            </div>
            <div>
              <div className="muted small">Research questions</div>
              <ul className="list-clean small">
                {(o.research_questions || []).map((q, i) => <li key={i}>{q}</li>)}
              </ul>
            </div>
          </article>
        ))}
      </div>
    </div>
  )
}
