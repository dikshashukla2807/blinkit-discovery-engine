const API_BASE = import.meta.env.VITE_API_BASE || ''
// On Netlify there is no FastAPI process — serve precomputed JSON from /data/*
const USE_STATIC =
  import.meta.env.VITE_STATIC_API === 'true' ||
  import.meta.env.VITE_STATIC_API === '1'

let reviewsCache = null

async function request(path) {
  const res = await fetch(`${API_BASE}${path}`)
  if (!res.ok) {
    throw new Error(`API ${path} failed: ${res.status}`)
  }
  return res.json()
}

async function loadStatic(name) {
  const res = await fetch(`/data/${name}.json`)
  if (!res.ok) {
    throw new Error(`Static data /data/${name}.json failed: ${res.status}`)
  }
  return res.json()
}

async function getReviews() {
  if (!reviewsCache) {
    reviewsCache = await loadStatic('reviews')
  }
  return reviewsCache
}

function filterReviews(reviews, params = {}) {
  let out = reviews
  const {
    source,
    sentiment,
    theme,
    segment,
    rating_min,
    rating_max,
    q,
  } = params

  if (source) {
    const s = String(source).toLowerCase()
    out = out.filter((r) => (r.source || '').toLowerCase() === s)
  }
  if (sentiment) {
    const s = String(sentiment).toLowerCase()
    out = out.filter((r) => (r.sentiment || '').toLowerCase() === s)
  }
  if (theme) {
    const t = String(theme).toLowerCase()
    out = out.filter(
      (r) => r.theme_id === theme || (r.theme_id || '').toLowerCase().includes(t),
    )
  }
  if (segment) {
    const sl = String(segment).toLowerCase()
    out = out.filter((r) =>
      (r.inferred_segments || []).some((s) => (s || '').toLowerCase().includes(sl)),
    )
  }
  if (rating_min !== undefined && rating_min !== '') {
    const min = Number(rating_min)
    out = out.filter((r) => r.rating != null && Number(r.rating) >= min)
  }
  if (rating_max !== undefined && rating_max !== '') {
    const max = Number(rating_max)
    out = out.filter((r) => r.rating != null && Number(r.rating) <= max)
  }
  if (q) {
    const ql = String(q).toLowerCase()
    out = out.filter(
      (r) =>
        (r.cleaned_text || '').toLowerCase().includes(ql) ||
        (r.original_text || '').toLowerCase().includes(ql) ||
        (r.username || '').toLowerCase().includes(ql),
    )
  }
  return out
}

function mapEvidenceItem(r) {
  return {
    review_id: r.review_id,
    source: r.source,
    username: r.username,
    rating: r.rating,
    review_date: r.review_date,
    text: r.cleaned_text,
    original_text: r.original_text,
    language: r.language,
    was_translated: r.was_translated,
    sentiment: r.sentiment,
    emotion: r.emotion,
    urgency: r.urgency,
    shopping_intent: r.shopping_intent,
    mentioned_categories: r.mentioned_categories,
    inferred_segments: r.inferred_segments,
    theme_id: r.theme_id,
    url: r.url,
    habit_phrases: r.habit_phrases,
    discovery_mentions: r.discovery_mentions,
    trust_mentions: r.trust_mentions,
    price_mentions: r.price_mentions,
    search_mentions: r.search_mentions,
    recommendation_mentions: r.recommendation_mentions,
  }
}

const staticApi = {
  overview: () => loadStatic('overview'),
  themes: async (params = {}) => {
    let themes = await loadStatic('themes')
    if (params.q) {
      const ql = String(params.q).toLowerCase()
      themes = themes.filter((t) => (t.title || '').toLowerCase().includes(ql))
    }
    if (params.segment) {
      const reviews = await getReviews()
      const sl = String(params.segment).toLowerCase()
      const themeIds = new Set(
        reviews
          .filter((r) =>
            (r.inferred_segments || []).some((s) => (s || '').toLowerCase().includes(sl)),
          )
          .map((r) => r.theme_id),
      )
      themes = themes.filter((t) => themeIds.has(t.theme_id))
    }
    return themes
  },
  insights: () => loadStatic('insights'),
  questions: () => loadStatic('questions'),
  segments: () => loadStatic('segments'),
  opportunities: () => loadStatic('opportunities'),
  interview: () => loadStatic('interview'),
  filters: () => loadStatic('filters'),
  evidence: async (params = {}) => {
    const reviews = await getReviews()
    const filtered = filterReviews(reviews, params)
    const limit = Number(params.limit || 50)
    const offset = Number(params.offset || 0)
    const page = filtered.slice(offset, offset + limit)
    return {
      total: filtered.length,
      offset,
      limit,
      items: page.map(mapEvidenceItem),
    }
  },
  async buildMarkdownReport() {
    const [overview, themes, opportunities, segments, questions, interview] = await Promise.all([
      loadStatic('overview'),
      loadStatic('themes'),
      loadStatic('opportunities'),
      loadStatic('segments'),
      loadStatic('questions'),
      loadStatic('interview'),
    ])
    const lines = [
      '# Blinkit Growth — Product Discovery Engine Report',
      '',
      `_Generated ${new Date().toISOString()}_`,
      '',
      '## Executive Summary',
      '',
      `Synthesized **${overview.total_reviews || 0}** reviews into **${overview.total_themes || 0}** themes and **${overview.total_opportunities || 0}** opportunities.`,
      '',
      `**Business goal:** ${overview.business_goal || ''}`,
      '',
      '### Top problems',
      ...(overview.top_problems || []).map(
        (p) => `- **${p.title}** — freq ${p.frequency}, severity ${p.severity}, confidence ${p.confidence}`,
      ),
      '',
      '### Top opportunities',
      ...(overview.top_opportunities || []).map(
        (o) => `- ${o.statement} _(confidence ${o.confidence})_`,
      ),
      '',
      '## Top Themes',
      '',
    ]
    for (const t of (themes || []).slice(0, 8)) {
      lines.push(
        `### ${t.title}`,
        `- Frequency: ${t.frequency}`,
        `- Severity: ${t.severity}`,
        `- Confidence: ${t.confidence}`,
        `- Root causes: ${(t.root_causes || []).join('; ')}`,
        '',
      )
    }
    lines.push('## Top Opportunities', '')
    for (const o of (opportunities || []).slice(0, 8)) {
      lines.push(
        `### ${o.opportunity_statement}`,
        `- Why: ${o.why_it_exists}`,
        `- Root cause: ${o.root_cause}`,
        `- Segments: ${(o.affected_user_segment || []).join(', ')}`,
        `- Confidence: ${o.confidence_score}`,
        '',
      )
    }
    lines.push('## User Segments', '')
    for (const s of segments || []) {
      lines.push(
        `### ${s.name} (n=${s.size})`,
        `- Willingness: ${s.willingness_to_experiment}`,
        `- Discovery: ${s.discovery_behaviour}`,
        `- Shopping: ${s.shopping_behaviour}`,
        '',
      )
    }
    lines.push('## Product Questions', '')
    for (const q of questions || []) {
      lines.push(`### ${q.question}`, q.answer || '', '')
    }
    lines.push('## Research Questions', '')
    for (const item of interview.questions_requiring_validation || []) {
      lines.push(`- ${item}`)
    }
    lines.push('', '---', '_Internal use only — Blinkit Growth Product Team_', '')
    return lines.join('\n')
  },
  reportMarkdownUrl: () => null,
  reportPdfUrl: () => null,
}

const liveApi = {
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
  buildMarkdownReport: async () => {
    const res = await fetch(`${API_BASE}/api/reports/markdown`)
    if (!res.ok) throw new Error('Markdown report failed')
    return res.text()
  },
  reportMarkdownUrl: () => `${API_BASE}/api/reports/markdown`,
  reportPdfUrl: () => `${API_BASE}/api/reports/pdf`,
}

export const api = USE_STATIC ? staticApi : liveApi
export const isStaticApi = USE_STATIC
