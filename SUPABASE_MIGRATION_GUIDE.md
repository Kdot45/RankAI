# RankAI Supabase Migration Guide

## Overview
This guide walks you through migrating RankAI from in-memory SQLite to Supabase PostgreSQL.

## Prerequisites
- Supabase account (sign up at https://supabase.com)
- Access to RankAI backend code

## Step 1: Create Supabase Project

1. Go to https://database.new
2. Click "New Project"
3. Choose your organization
4. Enter project details:
   - Name: `RankAI`
   - Database Password: Choose a strong password (save this!)
   - Region: Choose closest to your users
5. Click "Create new project"
6. Wait for project to be created (2-3 minutes)

## Step 2: Get Project Credentials

1. In your Supabase dashboard, go to Settings > API
2. Copy the following values:
   - Project URL
   - Project API Key (anon/public key)
3. Go to Settings > Database
4. Copy the Connection String (URI format)

## Step 3: Set Up Database Schema

1. In Supabase dashboard, go to SQL Editor
2. Copy the contents of `backend/supabase_schema.sql`
3. Paste into SQL Editor and click "Run"
4. Verify all tables are created in the Table Editor

## Step 4: Update Environment Variables

1. Update `backend/.env` with your Supabase credentials:
```env
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your-anon-key
DATABASE_URL=postgresql://postgres:your-password@db.your-project-id.supabase.co:5432/postgres
SECRET_KEY=your-secret-key-here
```

## Step 5: Test Migration

1. Stop the current backend server
2. Start the backend server: `poetry run fastapi dev app/main.py`
3. Test the API endpoints:
   - Health check: `curl http://localhost:8000/healthz`
   - Register: `curl -X POST http://localhost:8000/auth/register -H "Content-Type: application/json" -d '{"email":"test@example.com","password":"password"}'`
   - Login: `curl -X POST http://localhost:8000/auth/login -H "Content-Type: application/json" -d '{"email":"demo@example.com","password":"password"}'`

## Step 6: Deploy Updated Backend

1. Deploy the updated backend with Supabase configuration
2. Update frontend environment variables if needed
3. Test the deployed application end-to-end

## Verification Checklist

- [ ] Supabase project created successfully
- [ ] Database schema created (8 tables)
- [ ] Environment variables configured
- [ ] Backend starts without errors
- [ ] Demo user can login
- [ ] New user registration works
- [ ] Website creation works
- [ ] Audit creation works
- [ ] Data persists across server restarts

## Troubleshooting

### Common Issues

1. **Connection Error**: Check SUPABASE_URL and SUPABASE_KEY are correct
2. **Authentication Error**: Verify RLS policies are set up correctly
3. **Schema Error**: Ensure all tables are created with proper foreign keys
4. **Demo Data Missing**: Check seed_data() method runs successfully

### Support

If you encounter issues:
1. Check Supabase logs in the dashboard
2. Check backend logs for error messages
3. Verify environment variables are loaded correctly
4. Test database connection manually

## Migration Benefits

- ✅ Persistent data storage (no more data loss on restart)
- ✅ Production-ready PostgreSQL database
- ✅ Built-in backups and monitoring
- ✅ Scalable infrastructure
- ✅ Real-time capabilities for future features
- ✅ Row-level security for data protection
