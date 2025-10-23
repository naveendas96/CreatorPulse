-- CreatorPulse Database Schema
-- This file contains all the SQL commands to set up the database schema

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table (extends Supabase auth.users)
CREATE TABLE public.users (
    id UUID REFERENCES auth.users(id) PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    full_name TEXT,
    timezone TEXT DEFAULT 'UTC',
    delivery_hour INTEGER DEFAULT 8,
    delivery_minute INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Data sources table
CREATE TABLE public.data_sources (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES public.users(id) ON DELETE CASCADE,
    source_type TEXT NOT NULL CHECK (source_type IN ('twitter', 'youtube', 'rss')),
    source_name TEXT NOT NULL,
    source_url TEXT,
    source_id TEXT, -- Twitter handle, YouTube channel ID, etc.
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Content items table (crawled content)
CREATE TABLE public.content_items (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    source_id UUID REFERENCES public.data_sources(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    content TEXT,
    url TEXT,
    published_at TIMESTAMP WITH TIME ZONE,
    engagement_score INTEGER DEFAULT 0,
    is_trending BOOLEAN DEFAULT FALSE,
    crawled_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Newsletter drafts table
CREATE TABLE public.newsletter_drafts (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES public.users(id) ON DELETE CASCADE,
    draft_content TEXT NOT NULL,
    intro_text TEXT,
    curated_items JSONB DEFAULT '[]'::jsonb,
    trends_section TEXT,
    status TEXT DEFAULT 'draft' CHECK (status IN ('draft', 'approved', 'sent', 'rejected')),
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    reviewed_at TIMESTAMP WITH TIME ZONE,
    sent_at TIMESTAMP WITH TIME ZONE,
    feedback JSONB DEFAULT '{}'::jsonb
);

-- Style training data table
CREATE TABLE public.style_training_data (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES public.users(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    content_type TEXT DEFAULT 'newsletter' CHECK (content_type IN ('newsletter', 'post', 'article')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Email analytics table
CREATE TABLE public.email_analytics (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    newsletter_id UUID REFERENCES public.newsletter_drafts(id) ON DELETE CASCADE,
    user_id UUID REFERENCES public.users(id) ON DELETE CASCADE,
    sent_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    open_count INTEGER DEFAULT 0,
    click_count INTEGER DEFAULT 0,
    unsubscribe_count INTEGER DEFAULT 0,
    bounce_count INTEGER DEFAULT 0,
    resend_email_id TEXT,
    analytics_data JSONB DEFAULT '{}'::jsonb
);

-- User feedback table
CREATE TABLE public.user_feedback (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    newsletter_id UUID REFERENCES public.newsletter_drafts(id) ON DELETE CASCADE,
    user_id UUID REFERENCES public.users(id) ON DELETE CASCADE,
    feedback_type TEXT NOT NULL CHECK (feedback_type IN ('thumbs_up', 'thumbs_down', 'edit', 'comment')),
    content_block_id TEXT,
    feedback_text TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Crawl logs table
CREATE TABLE public.crawl_logs (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    source_id UUID REFERENCES public.data_sources(id) ON DELETE CASCADE,
    crawl_type TEXT NOT NULL CHECK (crawl_type IN ('scheduled', 'manual', 'test')),
    status TEXT NOT NULL CHECK (status IN ('success', 'failed', 'partial')),
    items_found INTEGER DEFAULT 0,
    error_message TEXT,
    crawled_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Create indexes for better performance
CREATE INDEX idx_data_sources_user_id ON public.data_sources(user_id);
CREATE INDEX idx_content_items_source_id ON public.content_items(source_id);
CREATE INDEX idx_content_items_published_at ON public.content_items(published_at);
CREATE INDEX idx_content_items_trending ON public.content_items(is_trending);
CREATE INDEX idx_newsletter_drafts_user_id ON public.newsletter_drafts(user_id);
CREATE INDEX idx_newsletter_drafts_status ON public.newsletter_drafts(status);
CREATE INDEX idx_newsletter_drafts_generated_at ON public.newsletter_drafts(generated_at);
CREATE INDEX idx_style_training_user_id ON public.style_training_data(user_id);
CREATE INDEX idx_email_analytics_user_id ON public.email_analytics(user_id);
CREATE INDEX idx_user_feedback_newsletter_id ON public.user_feedback(newsletter_id);
CREATE INDEX idx_crawl_logs_source_id ON public.crawl_logs(source_id);

-- Row Level Security (RLS) policies
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.data_sources ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.content_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.newsletter_drafts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.style_training_data ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.email_analytics ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_feedback ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.crawl_logs ENABLE ROW LEVEL SECURITY;

-- Users can only access their own data
CREATE POLICY "Users can view own profile" ON public.users
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON public.users
    FOR UPDATE USING (auth.uid() = id);

CREATE POLICY "Users can insert own profile" ON public.users
    FOR INSERT WITH CHECK (auth.uid() = id);

-- Data sources policies
CREATE POLICY "Users can manage own data sources" ON public.data_sources
    FOR ALL USING (auth.uid() = user_id);

-- Content items policies
CREATE POLICY "Users can view content from own sources" ON public.content_items
    FOR SELECT USING (
        source_id IN (
            SELECT id FROM public.data_sources WHERE user_id = auth.uid()
        )
    );

-- Newsletter drafts policies
CREATE POLICY "Users can manage own newsletter drafts" ON public.newsletter_drafts
    FOR ALL USING (auth.uid() = user_id);

-- Style training data policies
CREATE POLICY "Users can manage own style training data" ON public.style_training_data
    FOR ALL USING (auth.uid() = user_id);

-- Email analytics policies
CREATE POLICY "Users can view own email analytics" ON public.email_analytics
    FOR SELECT USING (auth.uid() = user_id);

-- User feedback policies
CREATE POLICY "Users can manage own feedback" ON public.user_feedback
    FOR ALL USING (auth.uid() = user_id);

-- Crawl logs policies
CREATE POLICY "Users can view crawl logs for own sources" ON public.crawl_logs
    FOR SELECT USING (
        source_id IN (
            SELECT id FROM public.data_sources WHERE user_id = auth.uid()
        )
    );

-- Functions for automatic timestamp updates
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers for updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON public.users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_data_sources_updated_at BEFORE UPDATE ON public.data_sources
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Function to automatically create user profile on signup
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.users (id, email, full_name)
    VALUES (NEW.id, NEW.email, NEW.raw_user_meta_data->>'full_name');
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Trigger to create user profile on signup
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();
