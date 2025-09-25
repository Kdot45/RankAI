CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    hashed_password TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'client',
    plan_type TEXT NOT NULL DEFAULT 'starter',
    industry_niche TEXT,
    stripe_customer_id TEXT,
    trial_ends_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS websites (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id),
    domain TEXT NOT NULL,
    name TEXT NOT NULL,
    industry_niche TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS audits (
    id BIGSERIAL PRIMARY KEY,
    website_id BIGINT NOT NULL REFERENCES websites(id),
    user_id BIGINT NOT NULL REFERENCES users(id),
    status TEXT NOT NULL DEFAULT 'pending',
    pages_audited INTEGER DEFAULT 0,
    llm_visibility_score REAL,
    optimization_suggestions TEXT,
    schema_markup_suggestions TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS competitor_tracking (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id),
    website_id BIGINT NOT NULL REFERENCES websites(id),
    competitor_domain TEXT NOT NULL,
    visibility_score REAL,
    last_checked TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS ai_search_rankings (
    id BIGSERIAL PRIMARY KEY,
    website_id BIGINT NOT NULL REFERENCES websites(id),
    user_id BIGINT NOT NULL REFERENCES users(id),
    query TEXT NOT NULL,
    chatgpt_ranking INTEGER,
    perplexity_ranking INTEGER,
    gemini_ranking INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS citations (
    id BIGSERIAL PRIMARY KEY,
    website_id BIGINT NOT NULL REFERENCES websites(id),
    user_id BIGINT NOT NULL REFERENCES users(id),
    source_type TEXT NOT NULL,
    source_url TEXT NOT NULL,
    citation_text TEXT NOT NULL,
    relevance_score REAL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS content_optimization (
    id BIGSERIAL PRIMARY KEY,
    website_id BIGINT NOT NULL REFERENCES websites(id),
    user_id BIGINT NOT NULL REFERENCES users(id),
    page_url TEXT NOT NULL,
    original_content TEXT NOT NULL,
    optimized_content TEXT NOT NULL,
    optimization_type TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS reports (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id),
    website_id BIGINT NOT NULL REFERENCES websites(id),
    report_type TEXT NOT NULL,
    file_path TEXT,
    file_format TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE websites ENABLE ROW LEVEL SECURITY;
ALTER TABLE audits ENABLE ROW LEVEL SECURITY;
ALTER TABLE competitor_tracking ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_search_rankings ENABLE ROW LEVEL SECURITY;
ALTER TABLE citations ENABLE ROW LEVEL SECURITY;
ALTER TABLE content_optimization ENABLE ROW LEVEL SECURITY;
ALTER TABLE reports ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Enable all operations for authenticated users" ON users FOR ALL USING (true);
CREATE POLICY "Enable all operations for authenticated users" ON websites FOR ALL USING (true);
CREATE POLICY "Enable all operations for authenticated users" ON audits FOR ALL USING (true);
CREATE POLICY "Enable all operations for authenticated users" ON competitor_tracking FOR ALL USING (true);
CREATE POLICY "Enable all operations for authenticated users" ON ai_search_rankings FOR ALL USING (true);
CREATE POLICY "Enable all operations for authenticated users" ON citations FOR ALL USING (true);
CREATE POLICY "Enable all operations for authenticated users" ON content_optimization FOR ALL USING (true);
CREATE POLICY "Enable all operations for authenticated users" ON reports FOR ALL USING (true);
