import { useEffect, useState } from 'react'
import { api } from '../api/client'
import { useFilters } from '../context/FilterContext'

export default function Evidence() {
  const { filters } = useFilters()
  const [data, setData] = useState({ total: 0, items: [] })
  const [error, setError] = useState('')
  const [offset, setOffset] = useState(0)
  const limit = 40

  useEffect(() => {
    setOffset(0)
  }, [filters])

  useEffect(() => {
    const params = {
      source: filters.source || undefined,
      sentiment: filters.sentiment || undefined,
      theme: filters.theme || undefined,
      segment: filters.segment || undefined,
      rating_min: filters.rating_min || undefined,
      rating_max: filters.rating_max || undefined,
      q: filters.q || undefined,
      limit,
      offset,
    }
    api.evidence(params).then(setData).catch((e) => setError(e.message))
  }, [filters, offset])

  if (error) return <div className="error">{error}</div>

  return (
    <div>
      <header className="page-header">
        <div>
          <h2>Evidence Explorer</h2>
          <p>Search and filter the underlying review corpus. Every insight should be traceable here.</p>
        </div>
      </header>
      <div className="panel">
        <div className="muted small" style={{ marginBottom: 10 }}>
          Showing {data.items.length} of {data.total} matching reviews
        </div>
        <div className="table-wrap">
          <table className="evidence">
            <thead>
              <tr>
                <th>Source</th>
                <th>Rating</th>
                <th>Sentiment</th>
                <th>Segments</th>
                <th>Signals</th>
                <th>Review</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((r) => (
                <tr key={r.review_id}>
                  <td>{r.source}</td>
                  <td>{r.rating ?? '—'}</td>
                  <td>{r.sentiment}</td>
                  <td className="small">{(r.inferred_segments || []).join(', ')}</td>
                  <td className="small">
                    {[
                      r.discovery_mentions && 'discovery',
                      r.trust_mentions && 'trust',
                      r.price_mentions && 'price',
                      r.search_mentions && 'search',
                      r.recommendation_mentions && 'recs',
                      (r.habit_phrases || []).length > 0 && 'habit',
                    ]
                      .filter(Boolean)
                      .join(', ') || '—'}
                  </td>
                  <td className="small">{r.text}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="btn-row" style={{ marginTop: 14 }}>
          <button
            type="button"
            className="btn secondary"
            disabled={offset === 0}
            onClick={() => setOffset(Math.max(0, offset - limit))}
          >
            Previous
          </button>
          <button
            type="button"
            className="btn secondary"
            disabled={offset + limit >= data.total}
            onClick={() => setOffset(offset + limit)}
          >
            Next
          </button>
        </div>
      </div>
    </div>
  )
}
