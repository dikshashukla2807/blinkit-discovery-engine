import { api } from '../api/client'

export default function Reports() {
  return (
    <div>
      <header className="page-header">
        <div>
          <h2>Reports</h2>
          <p>
            Export an evidence-backed research brief for stakeholders. Includes executive summary,
            themes, opportunities, segments, barriers, habit analysis, and research questions.
          </p>
        </div>
      </header>
      <div className="panel">
        <h3>Download research pack</h3>
        <p className="small muted">
          Reports deliberately omit feature recommendations. Use them to brief leadership and prepare interviews.
        </p>
        <div className="btn-row" style={{ marginTop: 16 }}>
          <a className="btn" href={api.reportMarkdownUrl()}>Download Markdown</a>
          <a className="btn secondary" href={api.reportPdfUrl()}>Download PDF</a>
        </div>
        <ul className="list-clean small" style={{ marginTop: 18 }}>
          <li>Executive Summary</li>
          <li>Top Themes</li>
          <li>Top Opportunities</li>
          <li>User Segments</li>
          <li>Discovery Barriers</li>
          <li>Habit Analysis</li>
          <li>Research Questions</li>
        </ul>
      </div>
    </div>
  )
}
