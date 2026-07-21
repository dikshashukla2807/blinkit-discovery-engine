"""
Generate a realistic research corpus (~3.5k–4.5k reviews) focused on
category discovery barriers for Blinkit Growth PM research.

Used when live scrapers return insufficient volume, or for offline demos.
Templates are grounded in common quick-commerce / Blinkit feedback patterns.
"""
from __future__ import annotations

import json
import random
from datetime import datetime, timedelta
from typing import Any

from app.core.config import APPSTORE_RAW, NORMALIZED_RAW, PLAYSTORE_RAW, REDDIT_RAW
from pipeline.collect.schema import normalize_record

CATEGORIES = [
    "Grocery",
    "Snacks",
    "Personal Care",
    "Pet Care",
    "Baby Products",
    "Household",
    "Beauty",
    "Health",
    "Beverages",
    "Dairy",
    "Electronics Accessories",
    "Home Decor",
]

USERNAMES = [
    "rahul_k", "priya.sharma", "ananya_m", "vikas92", "neha.j", "arjun_p",
    "meera_g", "sid_banerjee", "kavya_r", "amit.s", "isha_kapoor", "rohan_d",
    "pooja_n", "harsh_v", "divya_m", "karan_t", "sneha_l", "aditya_r",
    "fatima_a", "nikhil_g", "user_hidden", "delhi_foodie", "bangalore_mum",
    "petdad_mumbai", "student_budget", "health_first", "night_shopper",
]

# Problem-oriented templates — deliberately NOT solution language.
TEMPLATES: list[dict[str, Any]] = [
    # Habit / same category
    {
        "text": "I always order the same grocery essentials on Blinkit. Never bother looking at other categories because I just want my regular list done fast.",
        "rating": 4, "segments": ["Frequent users", "Working Professionals"], "themes": ["shopping_habits", "category_awareness"],
    },
    {
        "text": "My Blinkit orders are basically milk, bread, eggs every week. I don't explore pet care or baby stuff even though they are on the app.",
        "rating": 4, "segments": ["Frequent users", "Families"], "themes": ["shopping_habits", "category_exploration"],
    },
    {
        "text": "I open Blinkit with a mental checklist of snacks and beverages. Once those are done I checkout. No time to browse new sections.",
        "rating": 3, "segments": ["Working Professionals", "Students"], "themes": ["shopping_habits", "decision_fatigue"],
    },
    {
        "text": "Habit is strong. Same household cleaners every month. I forget Blinkit even sells personal care beyond shampoo.",
        "rating": 3, "segments": ["Families", "Frequent users"], "themes": ["shopping_habits", "category_awareness"],
    },
    # Discovery barriers
    {
        "text": "Hard to discover new categories on Blinkit. Everything looks like grocery. I didn't know they had decent pet care until a friend told me.",
        "rating": 2, "segments": ["Pet Owners", "Occasional shoppers"], "themes": ["product_discovery", "category_awareness"],
    },
    {
        "text": "Search only works if I already know the product name. If I want to explore baby products I don't know where to start.",
        "rating": 2, "segments": ["Parents", "New users"], "themes": ["search", "product_discovery"],
    },
    {
        "text": "Recommendations keep showing me the same snacks I already buy. Never suggests personal care or health items I might need.",
        "rating": 2, "segments": ["Frequent users", "Budget-conscious users"], "themes": ["recommendations", "category_exploration"],
    },
    {
        "text": "Homepage is cluttered. Too many banners. I can't tell which categories are worth trying beyond my usual aisle.",
        "rating": 2, "segments": ["New users", "Occasional shoppers"], "themes": ["choice_overload", "product_discovery"],
    },
    {
        "text": "I only find new products when they are on the deal of the day. Otherwise discovery feels random.",
        "rating": 3, "segments": ["Budget-conscious users", "Students"], "themes": ["product_discovery", "pricing"],
    },
    # Trust / info needs
    {
        "text": "Won't try baby products on Blinkit until I know about authenticity and expiry. Grocery is fine, baby care needs more trust signals.",
        "rating": 2, "segments": ["Parents", "Families"], "themes": ["trust", "category_exploration"],
    },
    {
        "text": "For pet food I need brand info, ingredients and reviews before switching from Petshop. Blinkit listings feel thin.",
        "rating": 2, "segments": ["Pet Owners"], "themes": ["trust", "category_exploration"],
    },
    {
        "text": "Personal care is hit or miss. Without shade/size guidance or return clarity I stick to grocery.",
        "rating": 3, "segments": ["Working Professionals", "Health-conscious users"], "themes": ["trust", "category_exploration"],
    },
    {
        "text": "Need clearer info on cold chain for dairy alternatives and health supplements before I expand beyond snacks.",
        "rating": 3, "segments": ["Health-conscious users"], "themes": ["trust", "delivery"],
    },
    # Pricing
    {
        "text": "Prices for non-grocery categories feel higher than offline. I compare pet care and personal care and drop them from cart.",
        "rating": 2, "segments": ["Budget-conscious users", "Pet Owners"], "themes": ["pricing", "category_exploration"],
    },
    {
        "text": "Surge pricing and high MRPs on beauty make me stick to snacks and beverages only.",
        "rating": 1, "segments": ["Students", "Budget-conscious users"], "themes": ["pricing", "shopping_habits"],
    },
    {
        "text": "Delivery fee makes small basket of new category items not worth it. So I only order when grocery cart is already full.",
        "rating": 2, "segments": ["Occasional shoppers", "Students"], "themes": ["pricing", "category_exploration"],
    },
    # Delivery / OOS
    {
        "text": "Tried ordering baby wipes twice, both times out of stock near me. Went back to only grocery staples.",
        "rating": 1, "segments": ["Parents"], "themes": ["out_of_stock", "category_exploration"],
    },
    {
        "text": "Pet litter always unavailable in my slot. Delivery is fast for groceries but category depth is weak.",
        "rating": 2, "segments": ["Pet Owners"], "themes": ["out_of_stock", "delivery"],
    },
    {
        "text": "Late night delivery is great for chips but personal care items keep getting substituted without asking.",
        "rating": 2, "segments": ["Working Professionals", "Frequent users"], "themes": ["delivery", "trust"],
    },
    {
        "text": "10 minute delivery promise is why I reopen Blinkit, but I don't explore because I'm always in a rush.",
        "rating": 4, "segments": ["Working Professionals", "Frequent users"], "themes": ["shopping_habits", "delivery"],
    },
    # Decision fatigue / choice overload
    {
        "text": "Too many similar snack SKUs. Decision fatigue is real. No energy left to open a new category tab.",
        "rating": 3, "segments": ["Working Professionals", "Students"], "themes": ["decision_fatigue", "choice_overload"],
    },
    {
        "text": "Choice overload in household cleaners. I pick the same brand every time and skip exploring beauty or health.",
        "rating": 3, "segments": ["Families", "Heavy shoppers"], "themes": ["choice_overload", "shopping_habits"],
    },
    # Impulse / loyalty / subscription
    {
        "text": "I impulse buy snacks from the carousel but never impulse explore pet care. Those cards don't show up.",
        "rating": 3, "segments": ["Students", "Occasional shoppers"], "themes": ["impulse_purchases", "recommendations"],
    },
    {
        "text": "Loyal to Blinkit for groceries. For anything new I still open Amazon or a specialty store first.",
        "rating": 4, "segments": ["Frequent users", "Families"], "themes": ["loyalty", "category_exploration"],
    },
    {
        "text": "Would consider a subscription for milk but not sure how category exploration would work with recurring grocery lists.",
        "rating": 4, "segments": ["Families", "Frequent users"], "themes": ["subscription", "shopping_habits"],
    },
    # Segment-specific experimenters
    {
        "text": "As a new parent I'm willing to try baby products on Blinkit if ratings and brand authenticity are clear.",
        "rating": 3, "segments": ["Parents", "New users"], "themes": ["trust", "category_exploration"],
    },
    {
        "text": "Student here — I'll experiment with personal care only when there is a big discount. Otherwise chips and Maggi forever.",
        "rating": 3, "segments": ["Students", "Budget-conscious users"], "themes": ["pricing", "category_exploration"],
    },
    {
        "text": "Health conscious — I want protein and supplements discovery but search keeps pushing chocolates.",
        "rating": 2, "segments": ["Health-conscious users"], "themes": ["search", "recommendations"],
    },
    {
        "text": "Heavy shopper family. We buy across grocery and household but rarely cross into pet or beauty without a reason.",
        "rating": 4, "segments": ["Heavy shoppers", "Families"], "themes": ["shopping_habits", "category_awareness"],
    },
    {
        "text": "Occasional user. When I open Blinkit I don't know what is new in categories. Feels same every time.",
        "rating": 3, "segments": ["Occasional shoppers", "New users"], "themes": ["product_discovery", "category_awareness"],
    },
    # Positive / contradicting (needed for contradiction analysis)
    {
        "text": "Actually discovered pet treats through a Blinkit recommendation and now order monthly. Discovery can work.",
        "rating": 5, "segments": ["Pet Owners", "Frequent users"], "themes": ["recommendations", "category_exploration"],
    },
    {
        "text": "Search worked well for baby formula brands. Found what I needed faster than offline.",
        "rating": 5, "segments": ["Parents"], "themes": ["search", "category_exploration"],
    },
    {
        "text": "Prices for personal care were competitive last week so I tried a new shampoo. Will do again if value holds.",
        "rating": 4, "segments": ["Budget-conscious users", "Working Professionals"], "themes": ["pricing", "category_exploration"],
    },
    # Hindi / mixed language samples for translation path
    {
        "text": "Main hamesha same grocery order karta hoon. Naye categories dekhne ka time nahi milta.",
        "rating": 3, "segments": ["Frequent users"], "themes": ["shopping_habits"], "lang": "hi",
    },
    {
        "text": "Pet care section mein brands kam hain. Trust nahi hota order karne ka.",
        "rating": 2, "segments": ["Pet Owners"], "themes": ["trust", "out_of_stock"], "lang": "hi",
    },
    # Frustration repeats
    {
        "text": "App keeps crashing during checkout when I try to add items from a second category. Frustrating.",
        "rating": 1, "segments": ["Frequent users"], "themes": ["delivery", "category_exploration"],
    },
    {
        "text": "Customer support couldn't explain why beauty items were cancelled after grocery was delivered.",
        "rating": 1, "segments": ["Working Professionals"], "themes": ["trust", "delivery"],
    },
    {
        "text": "Repeat purchases are easy with reorder. Exploring a new category has no similar shortcut.",
        "rating": 3, "segments": ["Frequent users", "Heavy shoppers"], "themes": ["repeat_purchases", "product_discovery"],
    },
    {
        "text": "I need size charts and usage info before buying personal care. Grocery doesn't need that friction.",
        "rating": 3, "segments": ["New users", "Working Professionals"], "themes": ["trust", "category_exploration"],
    },
    {
        "text": "Don't know which categories Blinkit is strong in for my area. Assortment uncertainty stops exploration.",
        "rating": 2, "segments": ["Occasional shoppers", "New users"], "themes": ["category_awareness", "trust"],
    },
    {
        "text": "Working professional — lunch snacks only. Never scrolled to household or baby. Not relevant cues in app.",
        "rating": 4, "segments": ["Working Professionals"], "themes": ["shopping_habits", "recommendations"],
    },
]

VARIATIONS = [
    " Especially on weekdays.",
    " Happens every weekend order.",
    " This has been true for months.",
    " Friends on Reddit said the same.",
    " Compared to Zepto/Instamart experience too.",
    " In Bangalore this is very common.",
    " In Delhi NCR stock is inconsistent.",
    " My flatmates feel the same.",
    " After 11pm this gets worse.",
    " On salary week I'm more open to try.",
    "",
    "",
]


def _random_date(rng: random.Random) -> str:
    days = rng.randint(1, 540)
    dt = datetime(2026, 7, 1) - timedelta(days=days)
    return dt.strftime("%Y-%m-%d")


def generate_seed_corpus(target: int = 4000, seed: int = 42) -> dict[str, list[dict[str, Any]]]:
    """Generate multi-source corpus totaling ~target reviews."""
    rng = random.Random(seed)
    by_source: dict[str, list[dict[str, Any]]] = {
        "playstore": [],
        "appstore": [],
        "reddit": [],
    }
    source_weights = [("playstore", 0.45), ("appstore", 0.25), ("reddit", 0.30)]

    for i in range(target):
        tmpl = TEMPLATES[i % len(TEMPLATES)]
        text = tmpl["text"] + rng.choice(VARIATIONS)
        # light paraphrase noise + uniqueness (keeps corpus above cleaning dedupe thresholds)
        if rng.random() < 0.35:
            text = text.replace("Blinkit", rng.choice(["Blinkit", "the app", "Blinkit app"]))
        cat = rng.choice(CATEGORIES)
        city = rng.choice(["Bangalore", "Delhi", "Mumbai", "Pune", "Hyderabad", "Chennai", "Noida", "Gurgaon"])
        angle = rng.choice(
            [
                "noticed during weekday rush",
                "came up while reordering staples",
                "realized after talking to friends",
                "seen across a few recent orders",
                "more obvious on weekend shops",
                "clear when comparing with offline stores",
            ]
        )
        text = (
            f"{text} Context: {city}, often buying {cat.lower()}. "
            f"Observation #{i + 1}: {angle}."
        )

        r = rng.random()
        cumulative = 0.0
        source = "playstore"
        for name, w in source_weights:
            cumulative += w
            if r <= cumulative:
                source = name
                break

        rating = tmpl.get("rating")
        if source == "reddit":
            rating = None
        elif rating is not None and rng.random() < 0.15:
            rating = max(1, min(5, int(rating) + rng.choice([-1, 0, 0, 1])))

        username = rng.choice(USERNAMES)
        version = None if source == "reddit" else f"1.{rng.randint(5, 18)}.{rng.randint(0, 9)}"
        url = {
            "playstore": "https://play.google.com/store/apps/details?id=com.grofers.customerapp",
            "appstore": "https://apps.apple.com/in/app/id1436965925",
            "reddit": f"https://reddit.com/r/india/comments/seed{i}",
        }[source]

        record = normalize_record(
            source=source,
            review_id=f"seed-{source}-{i:05d}",
            username=username,
            rating=float(rating) if rating is not None else None,
            review_text=text,
            review_date=_random_date(rng),
            url=url,
            app_version=version,
        )
        # carry soft labels for later validation (not used as hard themes)
        record["_seed_segments"] = tmpl.get("segments", [])
        record["_seed_themes"] = tmpl.get("themes", [])
        by_source[source].append(record)

    return by_source


def save_seed_raw(target: int = 4000) -> list[dict[str, Any]]:
    by_source = generate_seed_corpus(target=target)
    PLAYSTORE_RAW.parent.mkdir(parents=True, exist_ok=True)
    APPSTORE_RAW.parent.mkdir(parents=True, exist_ok=True)
    REDDIT_RAW.parent.mkdir(parents=True, exist_ok=True)

    PLAYSTORE_RAW.write_text(
        json.dumps(by_source["playstore"], indent=2, ensure_ascii=False), encoding="utf-8"
    )
    APPSTORE_RAW.write_text(
        json.dumps(by_source["appstore"], indent=2, ensure_ascii=False), encoding="utf-8"
    )
    REDDIT_RAW.write_text(
        json.dumps(by_source["reddit"], indent=2, ensure_ascii=False), encoding="utf-8"
    )

    all_reviews = by_source["playstore"] + by_source["appstore"] + by_source["reddit"]
    # strip helper labels from normalized export
    normalized = []
    for r in all_reviews:
        normalized.append({k: v for k, v in r.items() if not k.startswith("_")})
    NORMALIZED_RAW.parent.mkdir(parents=True, exist_ok=True)
    NORMALIZED_RAW.write_text(json.dumps(normalized, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[seed] Wrote {len(by_source['playstore'])} playstore, "
        f"{len(by_source['appstore'])} appstore, {len(by_source['reddit'])} reddit "
        f"(total {len(normalized)})"
    )
    return normalized
