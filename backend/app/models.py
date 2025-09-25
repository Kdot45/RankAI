from datetime import datetime
from typing import Optional, List
from enum import Enum
from pydantic import BaseModel

class UserRole(str, Enum):
    ADMIN = "admin"
    CLIENT = "client"

class PlanType(str, Enum):
    STARTER = "starter"
    GROWTH = "growth"
    PRO = "pro"

class IndustryNiche(str, Enum):
    TRUCKING = "trucking"
    WELLNESS = "wellness"
    REAL_ESTATE = "real_estate"

class AuditStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

class User(BaseModel):
    id: Optional[int] = None
    email: str
    hashed_password: str
    role: UserRole = UserRole.CLIENT
    plan_type: PlanType = PlanType.STARTER
    industry_niche: Optional[IndustryNiche] = None
    stripe_customer_id: Optional[str] = None
    trial_ends_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    is_active: bool = True

class Website(BaseModel):
    id: Optional[int] = None
    user_id: int
    domain: str
    name: str
    industry_niche: IndustryNiche
    created_at: Optional[datetime] = None

class Audit(BaseModel):
    id: Optional[int] = None
    website_id: int
    user_id: int
    status: AuditStatus = AuditStatus.PENDING
    pages_audited: int = 0
    llm_visibility_score: Optional[float] = None
    optimization_suggestions: Optional[str] = None
    schema_markup_suggestions: Optional[str] = None
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

class CompetitorTracking(BaseModel):
    id: Optional[int] = None
    user_id: int
    website_id: int
    competitor_domain: str
    visibility_score: Optional[float] = None
    last_checked: Optional[datetime] = None
    created_at: Optional[datetime] = None

class AISearchRanking(BaseModel):
    id: Optional[int] = None
    website_id: int
    user_id: int
    query: str
    chatgpt_ranking: Optional[int] = None
    perplexity_ranking: Optional[int] = None
    gemini_ranking: Optional[int] = None
    created_at: Optional[datetime] = None

class Citation(BaseModel):
    id: Optional[int] = None
    website_id: int
    user_id: int
    source_type: str  # wikipedia, pr, blog, wikidata
    source_url: str
    citation_text: str
    relevance_score: Optional[float] = None
    created_at: Optional[datetime] = None

class ContentOptimization(BaseModel):
    id: Optional[int] = None
    website_id: int
    user_id: int
    page_url: str
    original_content: str
    optimized_content: str
    optimization_type: str  # ai_rewrite, faq_generation
    created_at: Optional[datetime] = None

class Report(BaseModel):
    id: Optional[int] = None
    user_id: int
    website_id: int
    report_type: str  # weekly, on_demand
    file_path: Optional[str] = None
    file_format: str  # pdf, csv
    created_at: Optional[datetime] = None

class UserCreate(BaseModel):
    email: str
    password: str
    role: UserRole = UserRole.CLIENT
    plan_type: PlanType = PlanType.STARTER
    industry_niche: Optional[IndustryNiche] = None

class UserLogin(BaseModel):
    email: str
    password: str

class WebsiteCreate(BaseModel):
    domain: str
    name: str
    industry_niche: IndustryNiche

class AuditCreate(BaseModel):
    website_id: int
    max_pages: Optional[int] = 5

class CompetitorCreate(BaseModel):
    website_id: int
    competitor_domain: str

class AISearchQuery(BaseModel):
    website_id: int
    query: str

class ContentOptimizationRequest(BaseModel):
    website_id: int
    page_url: str
    optimization_type: str

class ReportRequest(BaseModel):
    website_id: int
    report_type: str
    file_format: str
