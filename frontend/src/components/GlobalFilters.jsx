import { useEffect, useState } from 'react'
import { api } from '../api/client'
import { useFilters } from '../context/FilterContext'

export default function GlobalFilters() {
  const { filters, update, reset } = useFilters()
  const [options, setOptions] = useState({ sources: [], sentiments: [], themes: [], segments: [] })

  useEffect(() => {
    api.filters().then(setOptions).catch(() => {})
  }, [])

  return (
    <div className="filters-bar">
      <label>
        Search
        <input
          className="search-wide"
          placeholder="Search reviews instantly…"
          value={filters.q}
          onChange={(e) => update('q', e.target.value)}
        />
      </label>
      <label>
        Source
        <select value={filters.source} onChange={(e) => update('source', e.target.value)}>
          <option value="">All</option>
          {options.sources.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
      </label>
      <label>
        Sentiment
        <select value={filters.sentiment} onChange={(e) => update('sentiment', e.target.value)}>
          <option value="">All</option>
          {options.sentiments.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
      </label>
      <label>
        Theme
        <select value={filters.theme} onChange={(e) => update('theme', e.target.value)}>
          <option value="">All</option>
          {options.themes.map((t) => (
            <option key={t.id} value={t.id}>{t.title}</option>
          ))}
        </select>
      </label>
      <label>
        Segment
        <select value={filters.segment} onChange={(e) => update('segment', e.target.value)}>
          <option value="">All</option>
          {options.segments.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
      </label>
      <label>
        Rating min
        <input
          type="number"
          min="1"
          max="5"
          value={filters.rating_min}
          onChange={(e) => update('rating_min', e.target.value)}
        />
      </label>
      <label>
        Rating max
        <input
          type="number"
          min="1"
          max="5"
          value={filters.rating_max}
          onChange={(e) => update('rating_max', e.target.value)}
        />
      </label>
      <label style={{ justifyContent: 'flex-end' }}>
        &nbsp;
        <button type="button" className="btn secondary" onClick={reset}>Reset</button>
      </label>
    </div>
  )
}
