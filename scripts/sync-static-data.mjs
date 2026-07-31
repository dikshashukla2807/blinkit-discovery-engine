/**
 * Copy pipeline artifacts into frontend/public/data for Netlify static hosting.
 * Run before `vite build` on Netlify (see netlify.toml).
 */
import { copyFileSync, mkdirSync, existsSync, writeFileSync, readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const srcDir = join(root, 'backend', 'data', 'processed')
const destDir = join(root, 'frontend', 'public', 'data')

const files = [
  'overview.json',
  'themes.json',
  'insights.json',
  'segments.json',
  'opportunities.json',
  'product_questions.json',
  'interview_plan.json',
  'analyzed_reviews.json',
]

if (!existsSync(srcDir)) {
  console.error(`[sync-static-data] Missing ${srcDir}. Run the pipeline first.`)
  process.exit(1)
}

mkdirSync(destDir, { recursive: true })

for (const name of files) {
  const from = join(srcDir, name)
  if (!existsSync(from)) {
    console.error(`[sync-static-data] Missing artifact: ${from}`)
    process.exit(1)
  }
  copyFileSync(from, join(destDir, name))
  console.log(`[sync-static-data] copied ${name}`)
}

// Convenience alias used by the static API client
copyFileSync(join(srcDir, 'interview_plan.json'), join(destDir, 'interview.json'))
copyFileSync(join(srcDir, 'product_questions.json'), join(destDir, 'questions.json'))
copyFileSync(join(srcDir, 'analyzed_reviews.json'), join(destDir, 'reviews.json'))

// Lightweight filter metadata so Evidence page can boot without parsing 7MB twice
const reviews = JSON.parse(readFileSync(join(destDir, 'reviews.json'), 'utf8'))
const themes = JSON.parse(readFileSync(join(destDir, 'themes.json'), 'utf8'))
const segments = JSON.parse(readFileSync(join(destDir, 'segments.json'), 'utf8'))
const filters = {
  sources: [...new Set(reviews.map((r) => r.source).filter(Boolean))].sort(),
  sentiments: [...new Set(reviews.map((r) => r.sentiment).filter(Boolean))].sort(),
  themes: themes.map((t) => ({ id: t.theme_id, title: t.title })),
  segments: segments.map((s) => s.name),
}
writeFileSync(join(destDir, 'filters.json'), JSON.stringify(filters, null, 2))
console.log(`[sync-static-data] wrote filters.json (${reviews.length} reviews)`)
console.log('[sync-static-data] done')
