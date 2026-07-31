# Blinkit Product Discovery Engine

Internal AI-powered **PM research platform** for Blinkit’s Growth Product Team.

This is **not** a customer-facing product, chatbot, or review summarizer.  
It helps Product Managers discover **user problems** and **growth opportunities** from large-scale public feedback **before proposing any solution**.

**Business metric focus**

> Increase the % of Monthly Active Customers who purchase from at least one **NEW CATEGORY** every month  
> (e.g. Grocery → Pet Care, Snacks → Personal Care, Household → Baby Products)

---

## What PMs can learn

When you open the dashboard you should be able to answer:

1. Why users are not exploring new categories  
2. Which user segment to focus research on  
3. Which opportunity deserves further validation  
4. Which assumptions need interviews  
5. What problem is worth solving  

**The product never recommends features.**

Every insight is framed as:

- What is happening?  
- Why is it happening?  
- How do we know?  
- Which users experience it?  
- What evidence supports / contradicts it?  
- What still needs interviews?  
- What business metric is affected?  
- How confident are we?

---

## Architecture

```
blinkit-discovery-engine/
├── backend/
│   ├── app/                 # FastAPI application
│   │   ├── api/routes/      # Overview, Themes, Insights, Segments, Opportunities,
│   │   │                    # Evidence, Interview, Reports
│   │   ├── models/          # Pydantic schemas
│   │   ├── services/        # Artifact loaders + filters
│   │   └── core/            # Config paths
│   ├── pipeline/            # Modular data + AI workflow
│   │   ├── collect/         # Play Store, App Store, Reddit, seed corpus
│   │   ├── clean/           # Dedupe, spam, language, translation
│   │   ├── analyze/         # Signals + embeddings + problem clustering
│   │   ├── themes/          # Dynamic theme discovery
│   │   ├── insights/        # Insight cards + 8 product questions
│   │   ├── segments/        # Segment inference
│   │   ├── opportunities/   # Opportunity cards (no solutions)
│   │   ├── interview/       # Interview planner
│   │   ├── overview.py
│   │   └── run_pipeline.py
│   └── data/
│       ├── raw/             # Source-separated raw datasets
│       ├── cleaned/
│       └── processed/       # Themes, insights, opportunities, etc.
├── frontend/                # React + Vite + Recharts dashboard
├── api/index.py             # Vercel serverless entry
├── vercel.json
└── README.md
```

**Stack:** Python · FastAPI · React · Vite · Recharts · Vercel

---

## Data pipeline

### Step 1 — Collection
Collectors gather public discussions from:

1. Google Play Store (`com.grofers.customerapp`)  
2. Apple App Store (Blinkit)  
3. Reddit (public search / optional PRAW credentials)

Raw files are stored separately under `backend/data/raw/{playstore,appstore,reddit}/`, then normalized to:

| Field | Description |
|---|---|
| source | playstore / appstore / reddit |
| review_id | stable id |
| username | if public |
| rating | if available |
| review_text | body |
| review_date | ISO / source date |
| url | source reference |
| app_version | if available |

If live scrapers return low volume (rate limits / network), the pipeline augments with a **research seed corpus (~3–5k)** grounded in quick-commerce category-discovery patterns so the PM tool remains usable offline.

### Step 2 — Cleaning
- Remove duplicates, spam, empty reviews  
- Strip emojis / HTML  
- Normalize punctuation  
- Detect language  
- Translate non-English → English while preserving `original_text`

Output: `backend/data/cleaned/cleaned_reviews.json`

### Step 3 — AI analysis (per review)
Extracts: sentiment, emotion, urgency, shopping intent, products/categories, delivery/price/discovery/recommendation/search/trust flags, habit phrases, inferred segments.

Then builds **problem-biased TF-IDF embeddings** and clusters by **problem**, not sentiment.

### Step 4 — Theme discovery
Themes are named dynamically from cluster keywords + dominant research signals (not a hardcoded taxonomy).

### Step 5 — Insights
For each theme: problem summary, evidence, severity, confidence, segments, root causes, business impact, validation questions, contradicting evidence. **No feature ideas.**

### Step 6 — Product questions
Answers the 8 assignment questions with **cited supporting reviews**.

### Step 7 — Segments
Infers cohorts (Students, Parents, Pet Owners, Budget-conscious, etc.) from language.

### Step 8 — Opportunities
States opportunity spaces / unmet conditions + evidence + metric impact + research questions. **Never solutions.**

### Step 9 — Interview planner
Hypotheses, validation questions, interview script, assumptions, risks, unknowns.

### Step 10 — Dashboard
Internal research UI with filters (source, rating, theme, segment, sentiment, search) and report export (Markdown + PDF).

---

## Local setup

### 1. Backend

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

# Runtime API deps (also used by Netlify/Vercel — no scipy)
pip install -r requirements.txt

# Full data + AI pipeline (includes scipy / scikit-learn — use Python 3.11 or 3.12)
pip install -r requirements-pipeline.txt
python -m pipeline.run_pipeline --target 4000
```

> **Deploy note:** Root `requirements.txt` is intentionally slim (no `scipy`).  
> Netlify was failing on Python 3.14 because SciPy has no wheels there and needs a Fortran compiler.  
> `netlify.toml` pins `PYTHON_VERSION=3.12`. Heavy ML deps stay in `backend/requirements-pipeline.txt` (local/CI only).


Live collection (optional):

```bash
python -m pipeline.run_pipeline --live --target 4000
```

Optional Reddit API env vars for PRAW: `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`.

Start API:

```bash
uvicorn app.main:app --reload --port 8000
```

Health check: [http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health)

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). Vite proxies `/api` → FastAPI.

---

## Dashboard navigation

| Page | Purpose |
|---|---|
| Overview | Totals, top problems/opportunities, barriers, habits, segments, confidence heatmap |
| Themes | Frequency, severity, confidence, root causes, representative reviews |
| Insights | What/why/who/evidence/contradictions/impact/gaps + 8 product Q&A |
| Segments | Frustrations, discovery & shopping behaviour, opportunity signals |
| Opportunities | Opportunity statements with evidence — **no features** |
| Evidence Explorer | Instant search + filters over the corpus |
| Interview Planner | Hypotheses & interview kit |
| Reports | Download Markdown / PDF |

---

## How Product Managers should use this tool

1. **Start on Overview** — absorb the metric, top problems, and barriers to new-category purchase.  
2. **Open Themes / Insights** — understand mechanisms (habit, trust, search, price, awareness…).  
3. **Check Segments** — decide who to recruit for interviews (especially “High/Medium willingness”).  
4. **Rank Opportunities** by confidence × estimated impact — still no solutions.  
5. **Use Interview Planner** to validate assumptions before any roadmap conversation.  
6. **Export Reports** to share an evidence pack with stakeholders.  
7. **Only after interviews** should the team move into solution exploration (outside this tool).

---

## Deployment (Netlify — recommended for the dashboard)

Netlify hosts the **static SPA**. There is no FastAPI process on Netlify, so the UI reads precomputed JSON from `/data/*.json`.

1. Commit `backend/data/processed/*.json` (run the pipeline locally first).  
2. Push to GitHub and import the repo in Netlify.  
3. Build settings come from `netlify.toml`:
   - syncs artifacts → `frontend/public/data`
   - sets `VITE_STATIC_API=true`
   - publishes `frontend/dist`
4. Redeploy. Overview / Themes / Evidence should load without `/api` 404s.

Local static preview (same mode as Netlify):

```bash
cd frontend
npm run sync-data
npm run dev:static
```

## Deployment (Vercel — optional API)

1. Push this repo to GitHub.  
2. Import into Vercel.  
3. Ensure `backend/data/processed/*.json` is present in the repo (run the pipeline before deploy).  
4. Set Root as repository root (`vercel.json` builds `frontend/` and routes `/api` to `api/index.py`).  
5. Do **not** set `VITE_STATIC_API` if you want the live FastAPI routes.

> Note: Heavy ML artifacts (`embeddings.npz`, `cluster_model.joblib`) are optional at runtime; the API serves precomputed JSON insights.

---

## AI workflow (summary)

```
Raw sources → Normalize → Clean/Translate → Signal extraction
 → Problem embeddings → Cluster → Dynamic themes
 → Insights + Product Q&A → Segments → Opportunities
 → Interview plan → Overview → Dashboard / Reports
```

Clustering documents are intentionally **problem-boosted** (discovery, trust, habit, price, search…) so themes reflect *why category expansion fails*, not star-rating polarity.

---

## Future improvements

- Wire internal order / category-penetration analytics beside public feedback  
- Optional LLM re-ranking of theme titles & opportunity statements (with human review)  
- Multilingual translation via managed API for full non-English coverage  
- Dark-store geo assortment overlays  
- Interview note capture → re-score confidence on opportunities  
- Role-based access for Growth / Category / Research teams  

---

## License / usage

Internal educational / Product Management Graduate Program project inspired by Blinkit’s growth metric.  
Not an official Blinkit product. Use public data responsibly and respect platform Terms of Service.
#   b l i n k i t - d i s c o v e r y - e n g i n e 
 
 