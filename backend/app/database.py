import os
from typing import List, Optional
from datetime import datetime, timedelta
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

class SupabaseDatabase:
    def __init__(self):
        url = os.environ.get("SUPABASE_URL")
        key = os.environ.get("SUPABASE_KEY")
        if not url or not key:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in environment variables")
        self.client: Client = create_client(url, key)
        self.seed_data()


    def seed_data(self):
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        hashed_password = pwd_context.hash("password")
        
        existing_admin = self.client.table("users").select("*").eq("email", "admin@rankai.ai").execute()
        if not existing_admin.data:
            trial_end = datetime.now() + timedelta(days=7)
            
            admin_result = self.client.table("users").insert({
                "email": "admin@rankai.ai",
                "hashed_password": hashed_password,
                "role": "admin",
                "plan_type": "pro",
                "trial_ends_at": None
            }).execute()
            
            demo_result = self.client.table("users").insert({
                "email": "demo@example.com",
                "hashed_password": hashed_password,
                "role": "client",
                "plan_type": "starter",
                "industry_niche": "trucking",
                "trial_ends_at": trial_end.isoformat()
            }).execute()
            
            if demo_result.data:
                demo_user_id = demo_result.data[0]["id"]
                self.client.table("websites").insert({
                    "user_id": demo_user_id,
                    "domain": "example-trucking.com",
                    "name": "Example Trucking Co",
                    "industry_niche": "trucking"
                }).execute()

    def create_user(self, user, hashed_password: str):
        trial_end = datetime.now() + timedelta(days=7)
        
        result = self.client.table("users").insert({
            "email": user.email,
            "hashed_password": hashed_password,
            "role": user.role,
            "plan_type": user.plan_type,
            "industry_niche": user.industry_niche,
            "trial_ends_at": trial_end.isoformat()
        }).execute()
        
        if result.data:
            return result.data[0]
        return None

    def get_user_by_email(self, email: str):
        result = self.client.table("users").select("*").eq("email", email).execute()
        
        if result.data:
            return result.data[0]
        return None

    def get_user_by_id(self, user_id: int):
        result = self.client.table("users").select("*").eq("id", user_id).execute()
        
        if result.data:
            return result.data[0]
        return None

    def create_website(self, user_id: int, website):
        result = self.client.table("websites").insert({
            "user_id": user_id,
            "domain": website.domain,
            "name": website.name,
            "industry_niche": website.industry_niche
        }).execute()
        
        if result.data:
            return result.data[0]
        return None

    def get_website_by_id(self, website_id: int):
        result = self.client.table("websites").select("*").eq("id", website_id).execute()
        
        if result.data:
            return result.data[0]
        return None

    def get_user_websites(self, user_id: int):
        result = self.client.table("websites").select("*").eq("user_id", user_id).execute()
        
        return result.data if result.data else []

    def create_audit(self, user_id: int, audit):
        result = self.client.table("audits").insert({
            "website_id": audit.website_id,
            "user_id": user_id,
            "status": "pending"
        }).execute()
        
        if result.data:
            return result.data[0]
        return None

    def get_audit_by_id(self, audit_id: int):
        result = self.client.table("audits").select("*").eq("id", audit_id).execute()
        
        if result.data:
            return result.data[0]
        return None

    def get_user_audits(self, user_id: int):
        result = self.client.table("audits").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
        
        return result.data if result.data else []

    def update_audit(self, audit_id: int, **kwargs):
        for key, value in kwargs.items():
            if isinstance(value, datetime):
                kwargs[key] = value.isoformat()
        
        self.client.table("audits").update(kwargs).eq("id", audit_id).execute()

db = SupabaseDatabase()
