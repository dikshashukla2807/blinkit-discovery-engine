const API_BASE = import.meta.env.VITE_API_BASE || ''

async function request(path) {
  const res = await fetch(`${API_BASE}${path}`)
  if (!res.ok) {
    throw new Error(`API ${path} failed: ${res.status}`)
  }
  return res.json()
}

export const api = {
  overview: () => request('/api/overview'),
  themes: (params = {}) => {
    const q = new URLSearchParams(params).toString()
    return request(`/api/themes${q ? `?${q}` : ''}`)
  },
  insights: () => request('/api/insights'),
  questions: () => request('/api/insights/questions'),
  segments: () => request('/api/segments'),
  opportunities: () => request('/api/opportunities'),
  interview: () => request('/api/interview'),
  filters: () => request('/api/evidence/filters'),
  evidence: (params = {}) => {
    const cleaned = Object.fromEntries(
      Object.entries(params).filter(([, v]) => v !== '' && v !== null && v !== undefined),
    )
    const q = new URLSearchParams(cleaned).toString()
    return request(`/api/evidence${q ? `?${q}` : ''}`)
  },
  reportMarkdownUrl: () => `${API_BASE}/api/reports/markdown`,
  reportPdfUrl: () => `${API_BASE}/api/reports/pdf`,
}
