import { useEffect, useState } from 'react'
import { api } from '../api/client'

function Section({ title, items }) {
  return (
    <div className="panel" style={{ marginBottom: 14 }}>
      <h3>{title}</h3>
      <ul className="list-clean small">
        {(items || []).map((item, i) => <li key={i}>{item}</li>)}
      </ul>
    </div>
  )
}

export default function Interview() {
  const [plan, setPlan] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.interview().then(setPlan).catch((e) => setError(e.message))
  }, [])

  if (error) return <div className="error">{error}</div>
  if (!plan) return <div className="loading">Building interview plan…</div>

  return (
    <div>
      <header className="page-header">
        <div>
          <h2>Interview Planner</h2>
          <p>
            Primary research kit generated from AI findings — hypotheses to validate, not solutions to build.
          </p>
        </div>
      </header>

      <div className="panel" style={{ marginBottom: 14 }}>
        <h3>Target segments for recruitment</h3>
        <div className="meta-row">
          {(plan.target_segments || []).map((s) => (
            <span className="chip" key={s}>{s}</span>
          ))}
        </div>
      </div>

      <Section title="Top hypotheses" items={plan.top_hypotheses} />
      <Section title="Questions requiring validation" items={plan.questions_requiring_validation} />
      <Section title="Suggested interview questions" items={plan.suggested_interview_questions} />
      <Section title="Possible assumptions" items={plan.possible_assumptions} />
      <Section title="Risks" items={plan.risks} />
      <Section title="Unknowns" items={plan.unknowns} />
    </div>
  )
}
