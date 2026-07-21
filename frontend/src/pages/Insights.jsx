import { useEffect, useState } from 'react'
import { api } from '../api/client'

export default function Insights() {
  const [insights, setInsights] = useState([])
  const [questions, setQuestions] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([api.insights(), api.questions()])
      .then(([i, q]) => {
        setInsights(i)
        setQuestions(q)
      })
      .catch((e) => setError(e.message))
  }, [])

  if (error) return <div className="error">{error}</div>
  if (!insights.length) return <div className="loading">Loading insights…</div>

  return (
    <div>
      <header className="page-header">
        <div>
          <h2>Insights</h2>
          <p>
            Each insight answers what / why / who / evidence / contradictions / business impact / research gaps —
            without jumping to solutions.
          </p>
        </div>
      </header>

      <div className="panel" style={{ marginBottom: 16 }}>
        <h3>Assignment Product Questions</h3>
        {questions.map((q) => (
          <div key={q.question_id} style={{ marginBottom: 18 }}>
            <strong>{q.question}</strong>
            <p className="small">{q.answer}</p>
            <div className="meta-row">
              <span className="chip">confidence {q.confidence}</span>
            </div>
            <div className="muted small" style={{ marginTop: 8 }}>Supporting reviews</div>
            {(q.supporting_reviews || []).slice(0, 2).map((r) => (
              <div className="quote" key={r.review_id} style={{ marginTop: 6 }}>
                “{r.text}” <span className="muted">({r.source})</span>
              </div>
            ))}
          </div>
        ))}
      </div>

      <div className="card-grid">
        {insights.map((ins) => (
          <article className="card" key={ins.insight_id}>
            <h3>{ins.title}</h3>
            <div className="meta-row">
              <span className="chip warn">severity {ins.severity}</span>
              <span className="chip muted">conf {ins.confidence}</span>
              <span className="chip">n={ins.evidence_count}</span>
            </div>
            <p className="small"><strong>What is happening?</strong> {ins.what_is_happening}</p>
            <p className="small"><strong>Why?</strong> {ins.why_it_is_happening}</p>
            <p className="small"><strong>Who?</strong> {(ins.who_experiences_it || []).join(', ')}</p>
            <p className="small"><strong>Business impact?</strong> {ins.business_impact}</p>
            <div>
              <div className="muted small">Evidence</div>
              {(ins.evidence || []).slice(0, 2).map((r) => (
                <div className="quote" key={r.review_id} style={{ marginTop: 6 }}>“{r.text}”</div>
              ))}
            </div>
            <div>
              <div className="muted small">Contradictions</div>
              <ul className="list-clean small">
                {(ins.contradictions || []).map((c, i) => <li key={i}>{c}</li>)}
              </ul>
            </div>
            <div>
              <div className="muted small">Research gaps</div>
              <ul className="list-clean small">
                {(ins.research_gaps || []).map((c, i) => <li key={i}>{c}</li>)}
              </ul>
            </div>
          </article>
        ))}
      </div>
    </div>
  )
}
