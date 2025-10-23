# Fix Row Level Security (RLS) Error

## 🚫 The Problem
You're getting this error: `new row violates row-level security policy for table "data_sources"`

This happens because Supabase has Row Level Security (RLS) enabled, which blocks access when using the admin bypass.

## ✅ Quick Fix (Development)

### Option 1: Run SQL in Supabase Dashboard
1. Go to your Supabase project dashboard
2. Navigate to **SQL Editor**
3. Run this SQL:

```sql
-- Disable RLS temporarily for development
ALTER TABLE public.data_sources DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.newsletter_drafts DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.style_training_data DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.email_analytics DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_feedback DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.crawl_logs DISABLE ROW LEVEL SECURITY;
```

### Option 2: Use the SQL File
The SQL commands are also saved in `database/disable_rls_dev.sql` - you can copy and paste from there.

## 🔒 Production Solution (Optional)

If you want to keep RLS enabled for security, use the more complex fix in `database/fix_rls_policies.sql` which creates proper policies that work with both authenticated users and admin bypass.

## 🚀 After Running the Fix

1. **Refresh your browser** at `http://localhost:8502`
2. **Use the admin bypass** again:
   - Check "🔧 Admin Bypass (Testing Only)"
   - Click "🚀 Login as Admin"
3. **All features should now work:**
   - ✅ Add Twitter sources
   - ✅ Add YouTube sources  
   - ✅ Add RSS feeds
   - ✅ Generate newsletter drafts
   - ✅ View analytics

## 📝 What This Does

- **Disables RLS** on the main tables temporarily
- **Keeps security** on the users table
- **Allows admin bypass** to work properly
- **Safe for development** - you can re-enable RLS later

## 🔄 Re-enabling RLS Later

When you're ready for production, you can re-enable RLS:

```sql
-- Re-enable RLS for production
ALTER TABLE public.data_sources ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.newsletter_drafts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.style_training_data ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.email_analytics ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_feedback ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.crawl_logs ENABLE ROW LEVEL SECURITY;
```

Then implement proper authentication instead of using the admin bypass.

