-- Quick fix for RLS issues during development
-- Run this in your Supabase SQL editor to temporarily disable RLS for testing

-- Disable RLS temporarily for development
ALTER TABLE public.data_sources DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.newsletter_drafts DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.style_training_data DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.email_analytics DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_feedback DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.crawl_logs DISABLE ROW LEVEL SECURITY;

-- Keep RLS enabled for users table for security
-- ALTER TABLE public.users DISABLE ROW LEVEL SECURITY;

