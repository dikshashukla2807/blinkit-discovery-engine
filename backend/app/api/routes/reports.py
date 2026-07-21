"""Generate downloadable Markdown and PDF research reports."""
from __future__ import annotations

from datetime import datetime
from io import BytesIO

from fastapi import APIRouter
from fastapi.responses import Response, StreamingResponse

from app.core.config import BUSINESS_METRIC
from app.services.data_loader import load_all

router = APIRouter(prefix="/api/reports", tags=["reports"])


def build_markdown_report() -> str:
    data = load_all()
    overview = data["overview"]
    themes = data["themes"][:8]
    opps = data["opportunities"][:8]
    segments = data["segments"]
    questions = data["questions"]
    interview = data["interview"]
    habits = overview.get("shopping_habit_insights") or []
    barriers = overview.get("category_discovery_barriers") or []

    lines = [
        "# Blinkit Growth — Product Discovery Engine Report",
        "",
        f"_Generated {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}_",
        "",
        "## Executive Summary",
        "",
        f"This internal research report synthesizes **{overview.get('total_reviews', 0)}** public "
        f"user discussions into **{overview.get('total_themes', 0)}** problem themes and "
        f"**{overview.get('total_opportunities', 0)}** product opportunities.",
        "",
        f"**Business metric in focus:** {BUSINESS_METRIC}",
        "",
        "The engine does **not** recommend features. It surfaces problems, evidence, segments, "
        "opportunities, and interview-ready hypotheses for the Growth Product team.",
        "",
        "### Top problems",
    ]
    for t in overview.get("top_problems") or []:
        lines.append(
            f"- **{t['title']}** — freq {t['frequency']}, severity {t['severity']}, "
            f"confidence {t['confidence']}"
        )

    lines += ["", "### Top opportunities"]
    for o in overview.get("top_opportunities") or []:
        lines.append(f"- {o['statement']} _(confidence {o['confidence']})_")

    lines += ["", "## Top Themes", ""]
    for t in themes:
        lines += [
            f"### {t['title']}",
            f"- Frequency: {t['frequency']}",
            f"- Severity: {t['severity']}",
            f"- Confidence: {t['confidence']}",
            f"- Root causes: {'; '.join(t.get('root_causes') or [])}",
            "",
        ]

    lines += ["## Top Opportunities", ""]
    for o in opps:
        lines += [
            f"### {o['opportunity_statement']}",
            f"- Why it exists: {o['why_it_exists']}",
            f"- Root cause: {o['root_cause']}",
            f"- Segments: {', '.join(o.get('affected_user_segment') or [])}",
            f"- Business value: {o['business_value']}",
            f"- Estimated impact: {o['estimated_impact']}",
            f"- Confidence: {o['confidence_score']}",
            f"- Research questions: {'; '.join(o.get('research_questions') or [])}",
            "",
        ]

    lines += ["## User Segments", ""]
    for s in segments:
        lines += [
            f"### {s['name']} (n={s['size']})",
            f"- Willingness to experiment: {s['willingness_to_experiment']}",
            f"- Discovery behaviour: {s['discovery_behaviour']}",
            f"- Shopping behaviour: {s['shopping_behaviour']}",
            f"- Top frustrations: {'; '.join(s.get('top_frustrations') or [])}",
            "",
        ]

    lines += ["## Category Discovery Barriers", ""]
    for b in barriers:
        lines.append(
            f"- {b.get('theme')} — freq {b.get('frequency')}, severity {b.get('severity')}"
        )

    lines += ["", "## Habit Analysis", ""]
    for h in habits:
        lines.append(f"- {h.get('label')}: {h.get('value')} (share {h.get('share')})")

    lines += ["", "## Product Questions (Evidence-backed)", ""]
    for q in questions:
        lines += [
            f"### {q['question']}",
            q.get("answer") or "",
            f"_Confidence: {q.get('confidence')}_",
            "",
            "Supporting reviews:",
        ]
        for r in (q.get("supporting_reviews") or [])[:3]:
            lines.append(f"- ({r.get('source')}) {r.get('text')}")
        lines.append("")

    lines += ["## Research Questions for Interviews", ""]
    for item in interview.get("questions_requiring_validation") or []:
        lines.append(f"- {item}")
    lines += ["", "### Suggested interview questions", ""]
    for item in interview.get("suggested_interview_questions") or []:
        lines.append(f"- {item}")

    lines += ["", "---", "_Internal use only — Blinkit Growth Product Team_", ""]
    return "\n".join(lines)


def build_pdf_report() -> bytes:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

    data = load_all()
    overview = data["overview"]
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    def add(text: str, style: str = "BodyText") -> None:
        story.append(Paragraph(text.replace("\n", "<br/>"), styles[style]))
        story.append(Spacer(1, 6))

    add("Blinkit Growth — Product Discovery Engine Report", "Title")
    add(f"Generated {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", "Normal")
    add("Executive Summary", "Heading1")
    add(
        f"Synthesized {overview.get('total_reviews', 0)} reviews into "
        f"{overview.get('total_themes', 0)} themes and "
        f"{overview.get('total_opportunities', 0)} opportunities. "
        f"Metric focus: {BUSINESS_METRIC}. No feature recommendations are included."
    )

    add("Top Themes", "Heading1")
    for t in data["themes"][:6]:
        add(t["title"], "Heading2")
        add(
            f"Frequency {t['frequency']} | Severity {t['severity']} | Confidence {t['confidence']}. "
            f"Root causes: {'; '.join(t.get('root_causes') or [])}"
        )

    add("Top Opportunities", "Heading1")
    for o in data["opportunities"][:6]:
        add(o["opportunity_statement"], "Heading2")
        add(
            f"Why: {o['why_it_exists']} | Impact: {o['estimated_impact']} | "
            f"Confidence: {o['confidence_score']}"
        )

    add("User Segments", "Heading1")
    for s in data["segments"][:8]:
        add(
            f"<b>{s['name']}</b> (n={s['size']}) — willingness {s['willingness_to_experiment']}. "
            f"{s['shopping_behaviour']}"
        )

    add("Discovery Barriers & Habits", "Heading1")
    for b in (overview.get("category_discovery_barriers") or [])[:6]:
        add(f"{b.get('theme')} (freq {b.get('frequency')})")
    for h in overview.get("shopping_habit_insights") or []:
        add(f"{h.get('label')}: {h.get('value')} (share {h.get('share')})")

    add("Research Questions", "Heading1")
    for item in (data["interview"].get("questions_requiring_validation") or [])[:10]:
        add(f"• {item}")

    add("Internal use only — Blinkit Growth Product Team")
    doc.build(story)
    return buf.getvalue()


@router.get("/markdown")
def report_markdown():
    content = build_markdown_report()
    return Response(
        content=content,
        media_type="text/markdown",
        headers={"Content-Disposition": "attachment; filename=blinkit_discovery_report.md"},
    )


@router.get("/pdf")
def report_pdf():
    pdf = build_pdf_report()
    return StreamingResponse(
        BytesIO(pdf),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=blinkit_discovery_report.pdf"},
    )
