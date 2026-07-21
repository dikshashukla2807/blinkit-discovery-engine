import { useEffect, useState } from 'react'
import { api } from '../api/client'
import { useFilters } from '../context/FilterContext'

export default function Themes() {
  const { filters } = useFilters()
  const [themes, setThemes] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    const params = {}
    if (filters.segment) params.segment = filters.segment
    if (filters.q) params.q = filters.q
    api.themes(params).then(setThemes).catch((e) => setError(e.message))
  }, [filters.segment, filters.q])

  if (error) return <div className="error">{error}</div>
  if (!themes.length) return <div className="loading">Discovering themes…</div>

  return (
    <div>
      <header className="page-header">
        <div>
          <h2>Themes</h2>
          <p>Dynamically clustered problem themes — not hardcoded labels, not sentiment buckets.</p>
        </div>
      </header>
      <div className="card-grid">
        {themes.map((t) => (
          <article className="card" key={t.theme_id}>
            <h3>{t.title}</h3>
            <div className="meta-row">
              <span className="chip">freq {t.frequency}</span>
              <span className="chip warn">severity {t.severity}</span>
              <span className="chip muted">confidence {t.confidence}</span>
              <span className="chip info">evidence {t.evidence_count}</span>
            </div>
            <div>
              <div className="label-ish muted small">Root causes</div>
              <ul className="list-clean small">
                {(t.root_causes || []).map((r, i) => <li key={i}>{r}</li>)}
              </ul>
            </div>
            <div>
              <div className="muted small">Representative reviews</div>
              {(t.representative_reviews || []).slice(0, 3).map((r) => (
                <div className="quote" key={r.review_id} style={{ marginTop: 8 }}>
                  “{r.text}”
                  <div className="muted" style={{ marginTop: 4 }}>
                    {r.source} · rating {r.rating ?? 'n/a'}
                  </div>
                </div>
              ))}
            </div>
          </article>
        ))}
      </div>
    </div>
  )
}
