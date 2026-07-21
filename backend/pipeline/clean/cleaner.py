"""Data cleaning: dedupe, spam, empty, emoji/HTML cleanup, language, translation."""
from __future__ import annotations

import html
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

import emoji

from app.core.config import CLEANED_PATH, NORMALIZED_RAW

SPAM_PATTERNS = [
    re.compile(r"(.)\1{5,}"),
    re.compile(r"https?://\S+", re.I),
    re.compile(r"\b(whatsapp|crypto|forex|earn money|click here)\b", re.I),
    re.compile(r"^[\W\d_]+$"),
]

PUNCT_RE = re.compile(r"[!]{2,}")
MULTI_SPACE = re.compile(r"\s+")
HTML_TAG = re.compile(r"<[^>]+>")

# Lightweight phrase dictionary for common Hindi review fragments in this corpus
HI_PHRASE_MAP = {
    "main hamesha same grocery order karta hoon": "I always place the same grocery order",
    "naye categories dekhne ka time nahi milta": "I don't get time to look at new categories",
    "pet care section mein brands kam hain": "there are few brands in the pet care section",
    "trust nahi hota order karne ka": "I don't feel enough trust to place an order",
}


def strip_html(text: str) -> str:
    text = html.unescape(text or "")
    return HTML_TAG.sub(" ", text)


def strip_emojis(text: str) -> str:
    return emoji.replace_emoji(text or "", replace=" ")


def normalize_punctuation(text: str) -> str:
    text = PUNCT_RE.sub("!", text)
    text = text.replace("??", "?").replace("..", ".")
    return MULTI_SPACE.sub(" ", text).strip()


def is_spam(text: str) -> bool:
    if len(text) < 12:
        return True
    tokens = text.lower().split()
    if len(tokens) <= 2 and len(text) < 25:
        return True
    # Exact low-signal junk
    if re.fullmatch(r"[\W\d_]+", text or ""):
        return True
    lower = text.lower()
    if re.search(r"\b(whatsapp|crypto|forex|earn money|click here)\b", lower):
        return True
    if re.search(r"(.)\1{5,}", text) and len(tokens) < 8:
        return True
    # Short link-only posts
    if re.search(r"https?://\S+", text, re.I) and len(tokens) < 8:
        return True
    # repeated token spam
    if tokens:
        most = Counter(tokens).most_common(1)[0][1]
        if most / len(tokens) > 0.7 and len(tokens) > 6:
            return True
    return False


def detect_language(text: str) -> str:
    try:
        from langdetect import detect

        return detect(text)
    except Exception:  # noqa: BLE001
        # heuristic for Devanagari / Hinglish markers in our seed set
        if re.search(r"[\u0900-\u097F]", text):
            return "hi"
        lower = text.lower()
        if any(w in lower for w in ("nahi", "hamesha", "karta", "mein", "hoon")):
            return "hi"
        return "en"


def translate_to_english(text: str, language: str) -> tuple[str, bool]:
    """Preserve original; return English translation when non-English.

    Uses phrase map + optional deep-translator if installed. Falls back to original.
    """
    if language == "en":
        return text, False

    lower = text.lower()
    translated = text
    replaced = False
    for src, eng in HI_PHRASE_MAP.items():
        if src in lower:
            # case-insensitive replace
            pattern = re.compile(re.escape(src), re.I)
            translated = pattern.sub(eng, translated)
            replaced = True

    if not replaced:
        try:
            from deep_translator import GoogleTranslator  # type: ignore

            translated = GoogleTranslator(source="auto", target="en").translate(text)
            replaced = bool(translated and translated != text)
        except Exception:  # noqa: BLE001
            # Keep original if translation unavailable; mark as not translated
            return text, False

    return translated, replaced


def clean_text(text: str) -> str:
    text = strip_html(text)
    text = strip_emojis(text)
    text = normalize_punctuation(text)
    return text


def clean_reviews(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen_hashes: set[str] = set()
    cleaned: list[dict[str, Any]] = []

    for rec in records:
        original = rec.get("review_text") or ""
        text = clean_text(original)
        if not text or is_spam(text):
            continue
        key = re.sub(r"\W+", "", text.lower())
        if key in seen_hashes:
            continue
        seen_hashes.add(key)

        lang = detect_language(text)
        english, was_translated = translate_to_english(text, lang)
        cleaned.append(
            {
                "source": rec.get("source"),
                "review_id": rec.get("review_id"),
                "username": rec.get("username"),
                "rating": rec.get("rating"),
                "review_text": english,
                "original_text": original,
                "review_date": rec.get("review_date"),
                "url": rec.get("url"),
                "app_version": rec.get("app_version"),
                "language": lang,
                "was_translated": was_translated,
                "cleaned_text": english,
            }
        )
    return cleaned


def run_cleaning(input_path: Path | None = None, output_path: Path | None = None) -> list[dict[str, Any]]:
    inp = input_path or NORMALIZED_RAW
    out = output_path or CLEANED_PATH
    records = json.loads(inp.read_text(encoding="utf-8"))
    cleaned = clean_reviews(records)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(cleaned, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[clean] {len(records)} -> {len(cleaned)} reviews saved to {out}")
    return cleaned
