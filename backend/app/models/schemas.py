"""Shared data schemas for the Discovery Engine."""
from __future__ import annotations

from typing import Any, Optional
from pydantic import BaseModel, Field


class ReviewRecord(BaseModel):
    source: str
    review_id: str
    username: Optional[str] = None
    rating: Optional[float] = None
    review_text: str
    review_date: Optional[str] = None
    url: Optional[str] = None
    app_version: Optional[str] = None


class CleanedReview(ReviewRecord):
    original_text: str
    language: str = "en"
    was_translated: bool = False
    cleaned_text: str


class AnalyzedReview(CleanedReview):
    sentiment: str
    emotion: str
    urgency: str
    shopping_intent: str
    mentioned_products: list[str] = Field(default_factory=list)
    mentioned_categories: list[str] = Field(default_factory=list)
    delivery_mentions: bool = False
    price_mentions: bool = False
    discovery_mentions: bool = False
    recommendation_mentions: bool = False
    search_mentions: bool = False
    trust_mentions: bool = False
    habit_phrases: list[str] = Field(default_factory=list)
    inferred_segments: list[str] = Field(default_factory=list)
    cluster_id: Optional[int] = None
    theme_id: Optional[str] = None


class ThemeCard(BaseModel):
    theme_id: str
    title: str
    frequency: int
    severity: float
    confidence: float
    evidence_count: int
    root_causes: list[str]
    representative_reviews: list[dict[str, Any]]
    problem_keywords: list[str] = Field(default_factory=list)


class InsightCard(BaseModel):
    insight_id: str
    theme_id: str
    title: str
    what_is_happening: str
    why_it_is_happening: str
    who_experiences_it: list[str]
    evidence: list[dict[str, Any]]
    contradictions: list[str]
    business_impact: str
    research_gaps: list[str]
    problem_summary: str
    evidence_count: int
    frequency: int
    severity: float
    confidence: float
    affected_segments: list[str]
    possible_root_causes: list[str]
    questions_requiring_validation: list[str]
    contradicting_evidence: list[dict[str, Any]]


class SegmentCard(BaseModel):
    segment_id: str
    name: str
    size: int
    top_frustrations: list[str]
    discovery_behaviour: str
    shopping_behaviour: str
    pain_points: list[str]
    opportunities: list[str]
    willingness_to_experiment: str
    evidence_reviews: list[dict[str, Any]] = Field(default_factory=list)


class OpportunityCard(BaseModel):
    opportunity_id: str
    opportunity_statement: str
    why_it_exists: str
    evidence: list[dict[str, Any]]
    affected_user_segment: list[str]
    business_metric_affected: str
    estimated_impact: str
    confidence_score: float
    research_questions: list[str]
    root_cause: str
    business_value: str


class ProductQuestionAnswer(BaseModel):
    question_id: str
    question: str
    answer: str
    supporting_reviews: list[dict[str, Any]]
    confidence: float
    related_themes: list[str]
    open_gaps: list[str]


class InterviewPlan(BaseModel):
    top_hypotheses: list[str]
    questions_requiring_validation: list[str]
    suggested_interview_questions: list[str]
    possible_assumptions: list[str]
    risks: list[str]
    unknowns: list[str]
    target_segments: list[str]


class FilterParams(BaseModel):
    source: Optional[str] = None
    rating_min: Optional[float] = None
    rating_max: Optional[float] = None
    theme: Optional[str] = None
    segment: Optional[str] = None
    sentiment: Optional[str] = None
    q: Optional[str] = None
    limit: int = 50
    offset: int = 0
