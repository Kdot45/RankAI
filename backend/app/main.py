from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from datetime import timedelta
from typing import List, Optional
import asyncio
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

from .database import db
from .auth import (
    get_password_hash, 
    create_access_token, 
    authenticate_user, 
    get_current_user, 
    get_admin_user, 
    check_plan_limits,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from .services import (
    audit_service,
    competitor_service,
    ai_search_service,
    citation_service,
    content_service
)

class UserCreate(BaseModel):
    email: str
    password: str
    role: str = "client"
    plan_type: str = "starter"
    industry_niche: Optional[str] = None

class UserLogin(BaseModel):
    email: str
    password: str

class WebsiteCreate(BaseModel):
    domain: str
    name: str
    industry_niche: str

class AuditCreate(BaseModel):
    website_id: int
    max_pages: int = 5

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

app = FastAPI(title="RankAI API", description="AI Ranking Optimization Platform")

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.post("/auth/register")
async def register(user: UserCreate):
    existing_user = db.get_user_by_email(user.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    hashed_password = get_password_hash(user.password)
    new_user = db.create_user(user, hashed_password)
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": new_user.get("email")}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": new_user.get("id"),
            "email": new_user.get("email"),
            "role": new_user.get("role"),
            "plan_type": new_user.get("plan_type"),
            "industry_niche": new_user.get("industry_niche")
        }
    }

@app.post("/auth/login")
async def login(user_login: UserLogin):
    user = authenticate_user(user_login.email, user_login.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.get("email")}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.get("id"),
            "email": user.get("email"),
            "role": user.get("role"),
            "plan_type": user.get("plan_type"),
            "industry_niche": user.get("industry_niche")
        }
    }

@app.get("/auth/me")
async def get_current_user_info(current_user = Depends(get_current_user)):
    return {
        "id": current_user.get("id"),
        "email": current_user.get("email"),
        "role": current_user.get("role"),
        "plan_type": current_user.get("plan_type"),
        "industry_niche": current_user.get("industry_niche"),
        "trial_ends_at": current_user.get("trial_ends_at")
    }

@app.post("/websites")
async def create_website(
    website: WebsiteCreate,
    current_user = Depends(get_current_user)
):
    new_website = db.create_website(current_user.get("id"), website)
    return new_website

@app.get("/websites")
async def get_websites(current_user = Depends(get_current_user)):
    websites = db.get_user_websites(current_user.get("id"))
    return websites

@app.get("/websites/{website_id}")
async def get_website(
    website_id: int,
    current_user = Depends(get_current_user)
):
    website = db.get_website_by_id(website_id)
    if not website or website.get("user_id") != current_user.get("id"):
        raise HTTPException(status_code=404, detail="Website not found")
    return website

@app.post("/audits")
async def create_audit(
    audit_request: AuditCreate,
    current_user = Depends(get_current_user)
):
    user_audits = db.get_user_audits(current_user.get("id"))
    if not check_plan_limits(current_user, "pages_audit", len(user_audits)):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Audit limit reached for your plan"
        )
    
    website = db.get_website_by_id(audit_request.website_id)
    if not website or website.get("user_id") != current_user.get("id"):
        raise HTTPException(status_code=404, detail="Website not found")
    
    audit = db.create_audit(current_user.get("id"), audit_request)
    
    max_pages = audit_request.max_pages or 5
    if current_user.get("plan_type") == "starter":
        max_pages = min(max_pages, 5)
    elif current_user.get("plan_type") == "growth":
        max_pages = min(max_pages, 50)
    
    asyncio.create_task(audit_service.audit_website(audit.id, max_pages))
    
    return audit

@app.get("/audits")
async def get_audits(current_user = Depends(get_current_user)):
    audits = db.get_user_audits(current_user.get("id"))
    return audits

@app.get("/audits/{audit_id}")
async def get_audit(
    audit_id: int,
    current_user = Depends(get_current_user)
):
    audit = db.get_audit_by_id(audit_id)
    if not audit or audit.get("user_id") != current_user.get("id"):
        raise HTTPException(status_code=404, detail="Audit not found")
    return audit

@app.post("/competitors")
async def add_competitor(
    competitor: CompetitorCreate,
    current_user = Depends(get_current_user)
):
    result = db.client.table("competitor_tracking").select("*", count="exact").eq("user_id", current_user.get("id")).execute()
    competitor_count = result.count
    
    if not check_plan_limits(current_user, "competitors", competitor_count):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Competitor tracking limit reached for your plan"
        )
    
    website = db.get_website_by_id(competitor.website_id)
    if not website or website.get("user_id") != current_user.get("id"):
        raise HTTPException(status_code=404, detail="Website not found")
    
    result = await competitor_service.analyze_competitor(
        current_user.get("id"), competitor.website_id, competitor.competitor_domain
    )
    return result

@app.get("/competitors")
async def get_competitors(current_user = Depends(get_current_user)):
    result = db.client.table("competitor_tracking").select("*").eq("user_id", current_user.get("id")).order("created_at", desc=True).execute()
    
    return result.data if result.data else []

@app.post("/ai-search")
async def simulate_ai_search(
    search_query: AISearchQuery,
    current_user = Depends(get_current_user)
):
    website = db.get_website_by_id(search_query.website_id)
    if not website or website.get("user_id") != current_user.get("id"):
        raise HTTPException(status_code=404, detail="Website not found")
    
    result = await ai_search_service.simulate_ai_search(
        current_user.get("id"), search_query.website_id, search_query.query
    )
    return result

@app.get("/ai-search/{website_id}")
async def get_ai_search_rankings(
    website_id: int,
    current_user = Depends(get_current_user)
):
    website = db.get_website_by_id(website_id)
    if not website or website.get("user_id") != current_user.get("id"):
        raise HTTPException(status_code=404, detail="Website not found")
    
    result = db.client.table("ai_search_rankings").select("*").eq("website_id", website_id).eq("user_id", current_user.get("id")).order("created_at", desc=True).execute()
    
    return result.data if result.data else []

@app.post("/citations/{website_id}")
async def find_citations(
    website_id: int,
    current_user = Depends(get_current_user)
):
    if current_user.get("plan_type") != "pro":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Citation finder is only available for Pro plan"
        )
    
    website = db.get_website_by_id(website_id)
    if not website or website.get("user_id") != current_user.get("id"):
        raise HTTPException(status_code=404, detail="Website not found")
    
    citations = await citation_service.find_citations(
        current_user.get("id"), website_id, website.domain
    )
    return citations

@app.get("/citations/{website_id}")
async def get_citations(
    website_id: int,
    current_user = Depends(get_current_user)
):
    website = db.get_website_by_id(website_id)
    if not website or website.get("user_id") != current_user.get("id"):
        raise HTTPException(status_code=404, detail="Website not found")
    
    result = db.client.table("citations").select("*").eq("website_id", website_id).eq("user_id", current_user.get("id")).order("relevance_score", desc=True).execute()
    
    return result.data if result.data else []

@app.post("/content-optimization")
async def optimize_content(
    optimization_request: ContentOptimizationRequest,
    current_user = Depends(get_current_user)
):
    if current_user.get("plan_type") == "starter":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Content optimization is only available for Growth and Pro plans"
        )
    
    website = db.get_website_by_id(optimization_request.website_id)
    if not website or website.get("user_id") != current_user.get("id"):
        raise HTTPException(status_code=404, detail="Website not found")
    
    result = await content_service.optimize_content(
        current_user.get("id"),
        optimization_request.website_id,
        optimization_request.page_url,
        optimization_request.optimization_type
    )
    return result

@app.get("/content-optimization/{website_id}")
async def get_content_optimizations(
    website_id: int,
    current_user = Depends(get_current_user)
):
    website = db.get_website_by_id(website_id)
    if not website or website.get("user_id") != current_user.get("id"):
        raise HTTPException(status_code=404, detail="Website not found")
    
    result = db.client.table("content_optimization").select("*").eq("website_id", website_id).eq("user_id", current_user.get("id")).order("created_at", desc=True).execute()
    
    return result.data if result.data else []

@app.post("/reports")
async def generate_report(
    report_request: ReportRequest,
    current_user = Depends(get_current_user)
):
    website = db.get_website_by_id(report_request.website_id)
    if not website or website.get("user_id") != current_user.get("id"):
        raise HTTPException(status_code=404, detail="Website not found")
    
    result = db.client.table("reports").insert({
        "user_id": current_user.get("id"),
        "website_id": report_request.website_id,
        "report_type": report_request.report_type,
        "file_format": report_request.file_format,
        "file_path": f"/reports/{website.get('domain')}_{report_request.report_type}.{report_request.file_format}"
    }).execute()
    
    report_id = result.data[0]["id"] if result.data else None
    
    return {
        "report_id": report_id,
        "status": "generated",
        "download_url": f"/reports/download/{report_id}"
    }

@app.get("/reports")
async def get_reports(current_user = Depends(get_current_user)):
    result = db.client.table("reports").select("*").eq("user_id", current_user.get("id")).order("created_at", desc=True).execute()
    
    return result.data if result.data else []

@app.get("/admin/users")
async def get_all_users(admin_user = Depends(get_admin_user)):
    result = db.client.table("users").select("id, email, role, plan_type, industry_niche, created_at, is_active").execute()
    
    return result.data if result.data else []

@app.get("/admin/stats")
async def get_platform_stats(admin_user = Depends(get_admin_user)):
    users_result = db.client.table("users").select("plan_type").execute()
    plan_stats = {}
    if users_result.data:
        for user in users_result.data:
            plan_type = user.get("plan_type", "starter")
            plan_stats[plan_type] = plan_stats.get(plan_type, 0) + 1
    
    audits_result = db.client.table("audits").select("*", count="exact").execute()
    total_audits = audits_result.count
    
    websites_result = db.client.table("websites").select("*", count="exact").execute()
    total_websites = websites_result.count
    
    return {
        "plan_distribution": plan_stats,
        "total_audits": total_audits,
        "total_websites": total_websites
    }
