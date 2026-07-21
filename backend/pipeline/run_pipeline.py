"""
End-to-end Discovery Engine pipeline.

Usage (from backend/):
  python -m pipeline.run_pipeline
  python -m pipeline.run_pipeline --live --target 4000
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Allow `python -m pipeline.run_pipeline` from backend/
BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.config import NORMALIZED_RAW  # noqa: E402
from pipeline.analyze.embeddings import run_analysis  # noqa: E402
from pipeline.clean.cleaner import run_cleaning  # noqa: E402
from pipeline.collect.appstore import collect_appstore_reviews  # noqa: E402
from pipeline.collect.playstore import collect_playstore_reviews  # noqa: E402
from pipeline.collect.reddit import collect_reddit_discussions  # noqa: E402
from pipeline.collect.seed_generator import save_seed_raw  # noqa: E402
from pipeline.insights.generator import run_insights  # noqa: E402
from pipeline.insights.product_questions import run_product_questions  # noqa: E402
from pipeline.interview.planner import run_interview_planner  # noqa: E402
from pipeline.opportunities.discover import run_opportunities  # noqa: E402
from pipeline.overview import run_overview  # noqa: E402
from pipeline.segments.discover import run_segments  # noqa: E402
from pipeline.themes.discover import run_theme_discovery  # noqa: E402


def collect_data(live: bool, target: int) -> list[dict]:
    if live:
        print("[collect] Attempting live collection from Play Store, App Store, Reddit...")
        play = collect_playstore_reviews(count=min(2000, target // 2))
        app = collect_appstore_reviews(count=min(1200, target // 3))
        reddit = collect_reddit_discussions(count=min(1500, target // 3))
        combined = play + app + reddit
        print(f"[collect] Live collected {len(combined)} records")
        if len(combined) < 500:
            print("[collect] Live volume low — augmenting with research seed corpus")
            seed = save_seed_raw(target=target)
            # Prefer live IDs when overlapping text; otherwise merge
            seen = {r["review_id"] for r in combined}
            for r in seed:
                if r["review_id"] not in seen:
                    combined.append(r)
            combined = combined[: max(target, len(combined))]
        NORMALIZED_RAW.parent.mkdir(parents=True, exist_ok=True)
        # Strip private keys
        normalized = [{k: v for k, v in r.items() if not str(k).startswith("_")} for r in combined]
        NORMALIZED_RAW.write_text(json.dumps(normalized, indent=2, ensure_ascii=False), encoding="utf-8")
        return normalized

    print(f"[collect] Generating offline research corpus (target={target})")
    return save_seed_raw(target=target)


def run_all(live: bool = False, target: int = 4000, n_clusters: int = 14) -> None:
    collect_data(live=live, target=target)
    run_cleaning()
    run_analysis(n_clusters=n_clusters)
    run_theme_discovery()
    run_insights()
    run_segments()
    run_opportunities()
    run_product_questions()
    run_interview_planner()
    run_overview()
    print("\nPipeline complete. Processed artifacts are in backend/data/processed/")


def main() -> None:
    parser = argparse.ArgumentParser(description="Blinkit Product Discovery Engine pipeline")
    parser.add_argument("--live", action="store_true", help="Attempt live public data collection")
    parser.add_argument("--target", type=int, default=4000, help="Target review count (3000-5000)")
    parser.add_argument("--clusters", type=int, default=14, help="Max problem clusters / themes")
    args = parser.parse_args()
    target = max(3000, min(5000, args.target))
    run_all(live=args.live, target=target, n_clusters=args.clusters)


if __name__ == "__main__":
    main()
