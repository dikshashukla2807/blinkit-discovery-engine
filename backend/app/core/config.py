"""Application configuration."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
CLEANED_DIR = DATA_DIR / "cleaned"
PROCESSED_DIR = DATA_DIR / "processed"

PLAYSTORE_RAW = RAW_DIR / "playstore" / "reviews.json"
APPSTORE_RAW = RAW_DIR / "appstore" / "reviews.json"
REDDIT_RAW = RAW_DIR / "reddit" / "discussions.json"
NORMALIZED_RAW = RAW_DIR / "normalized_reviews.json"
CLEANED_PATH = CLEANED_DIR / "cleaned_reviews.json"
ANALYZED_PATH = PROCESSED_DIR / "analyzed_reviews.json"
THEMES_PATH = PROCESSED_DIR / "themes.json"
INSIGHTS_PATH = PROCESSED_DIR / "insights.json"
SEGMENTS_PATH = PROCESSED_DIR / "segments.json"
OPPORTUNITIES_PATH = PROCESSED_DIR / "opportunities.json"
QUESTIONS_PATH = PROCESSED_DIR / "product_questions.json"
INTERVIEW_PATH = PROCESSED_DIR / "interview_plan.json"
OVERVIEW_PATH = PROCESSED_DIR / "overview.json"
EMBEDDINGS_PATH = PROCESSED_DIR / "embeddings.npz"
CLUSTER_MODEL_PATH = PROCESSED_DIR / "cluster_model.joblib"

# Blinkit package identifiers for public collection
PLAYSTORE_APP_ID = "com.grofers.customerapp"
APPSTORE_APP_ID = "1436965925"
APPSTORE_COUNTRY = "in"

BUSINESS_METRIC = (
    "% of Monthly Active Customers who purchase from at least one NEW category / month"
)

CORS_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "https://*.vercel.app",
]
