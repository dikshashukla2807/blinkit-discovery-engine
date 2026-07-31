import { useState } from 'react'
import { api, isStaticApi } from '../api/client'

function downloadText(filename, content, type = 'text/markdown') {
  const blob = new Blob([content], { type })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

function openPrintableReport(markdown) {
  const html = `<!doctype html><html><head><meta charset="utf-8"/><title>Blinkit Discovery Report</title>
  <style>
    body{font-family:Georgia,serif;max-width:800px;margin:40px auto;padding:0 20px;color:#14201a;line-height:1.5}
    h1,h2,h3{font-weight:600} pre{white-space:pre-wrap;font-family:Georgia,serif}
    @media print{body{margin:0}}
  </style></head><body>
  <p><button onclick="window.print()">Print / Save as PDF</button></p>
  <pre>${markdown.replace(/[&<>]/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))}</pre>
  </body></html>`
  const w = window.open('', '_blank')
  if (w) {
    w.document.write(html)
    w.document.close()
  }
}

export default function Reports() {
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')

  async function onMarkdown() {
    if (!isStaticApi && api.reportMarkdownUrl()) {
      window.location.href = api.reportMarkdownUrl()
      return
    }
    try {
      setBusy('md')
      setError('')
      const md = await api.buildMarkdownReport()
      downloadText('blinkit_discovery_report.md', md)
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy('')
    }
  }

  async function onPdf() {
    if (!isStaticApi && api.reportPdfUrl()) {
      window.location.href = api.reportPdfUrl()
      return
    }
    try {
      setBusy('pdf')
      setError('')
      const md = await api.buildMarkdownReport()
      openPrintableReport(md)
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy('')
    }
  }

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
          {isStaticApi ? ' On Netlify, PDF opens a printable view you can save via the browser.' : ''}
        </p>
        {error ? <p className="error" style={{ padding: 0 }}>{error}</p> : null}
        <div className="btn-row" style={{ marginTop: 16 }}>
          <button type="button" className="btn" onClick={onMarkdown} disabled={!!busy}>
            {busy === 'md' ? 'Preparing…' : 'Download Markdown'}
          </button>
          <button type="button" className="btn secondary" onClick={onPdf} disabled={!!busy}>
            {busy === 'pdf' ? 'Preparing…' : 'Download PDF'}
          </button>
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
