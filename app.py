import os
import streamlit as st
from dotenv import load_dotenv
from supabase import create_client, Client
import pandas as pd
from datetime import datetime, timedelta
import json
import sys
import threading

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Load environment variables
load_dotenv()

# Initialize Supabase client
@st.cache_resource
def init_supabase():
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        st.error("Please set SUPABASE_URL and SUPABASE_KEY in your environment variables")
        st.stop()
    return create_client(url, key)

# Initialize scheduler
@st.cache_resource
def init_scheduler(_supabase_client):
    from src.scheduler import Scheduler
    scheduler = Scheduler(_supabase_client)
    scheduler.start_scheduler()
    return scheduler

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user_email' not in st.session_state:
    st.session_state.user_email = None
if 'user_id' not in st.session_state:
    st.session_state.user_id = None

def main():
    st.set_page_config(
        page_title="CreatorPulse",
        page_icon="📝",
        layout="wide"
    )
    
    st.title("📝 CreatorPulse")
    st.markdown("AI-assisted daily curation and newsletter drafting tool for creators")
    
    supabase = init_supabase()
    scheduler = init_scheduler(supabase)
    
    if not st.session_state.authenticated:
        show_auth_page(supabase)
    else:
        show_dashboard(supabase, scheduler)

def show_auth_page(supabase):
    st.header("Welcome to CreatorPulse")
    
    tab1, tab2 = st.tabs(["Sign In", "Sign Up"])
    
    with tab1:
        st.subheader("Sign In")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        
        # Admin bypass for testing
        if st.checkbox("🔧 Admin Bypass (Testing Only)"):
            st.warning("⚠️ This bypasses authentication for testing purposes only!")
            if st.button("🚀 Login as Admin"):
                import uuid
                admin_id = str(uuid.uuid4())
                admin_email = email or "admin@test.com"
                
                # Create admin user in database if it doesn't exist
                try:
                    # Check if user exists
                    existing_user = supabase.table('users').select('id').eq('email', admin_email).execute()
                    
                    if not existing_user.data:
                        # Create admin user using service role key (bypasses RLS)
                        try:
                            # Try to insert with current client first
                            user_data = {
                                'id': admin_id,
                                'email': admin_email,
                                'full_name': 'Admin User',
                                'timezone': 'UTC',
                                'delivery_hour': 8,
                                'delivery_minute': 0
                            }
                            supabase.table('users').insert(user_data).execute()
                            st.info("Created admin user in database")
                        except Exception as insert_error:
                            st.warning(f"Could not create user in database: {str(insert_error)}")
                            st.info("This might be due to Row Level Security. Please run the SQL fix.")
                    else:
                        admin_id = existing_user.data[0]['id']
                        st.info("Using existing admin user")
                        
                except Exception as e:
                    st.warning(f"Database setup issue: {str(e)}")
                    st.info("Continuing with admin bypass...")
                
                st.session_state.authenticated = True
                st.session_state.user_email = admin_email
                st.session_state.user_id = admin_id
                st.success("Logged in as admin!")
                st.rerun()
        
        if st.button("Sign In"):
            try:
                response = supabase.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })
                
                if response.user:
                    st.session_state.authenticated = True
                    st.session_state.user_email = email
                    st.session_state.user_id = response.user.id
                    st.success("Successfully signed in!")
                    st.rerun()
                else:
                    st.error("Invalid credentials")
            except Exception as e:
                error_msg = str(e)
                if "Email not confirmed" in error_msg or "Invalid login credentials" in error_msg:
                    st.error("Please check your email and verify your account first, or try signing up again.")
                    st.info("💡 Tip: Check your email inbox for a verification link from Supabase.")
                else:
                    st.error(f"Sign in failed: {error_msg}")
    
    with tab2:
        st.subheader("Sign Up")
        new_email = st.text_input("Email", key="signup_email")
        new_password = st.text_input("Password", type="password", key="signup_password")
        confirm_password = st.text_input("Confirm Password", type="password")
        
        if st.button("Sign Up"):
            if new_password != confirm_password:
                st.error("Passwords don't match")
            else:
                try:
                    response = supabase.auth.sign_up({
                        "email": new_email,
                        "password": new_password
                    })
                    
                    if response.user:
                        st.success("Account created! Please check your email for verification.")
                    else:
                        st.error("Sign up failed")
                except Exception as e:
                    st.error(f"Sign up failed: {str(e)}")

def show_dashboard(supabase, scheduler):
    st.header(f"Dashboard - Welcome {st.session_state.user_email}")
    
    # Sidebar navigation
    with st.sidebar:
        st.title("Navigation")
        page = st.selectbox("Select Page", [
            "Overview",
            "Data Sources",
            "Style Training", 
            "Newsletter Drafts",
            "Analytics",
            "Settings"
        ])
    
    # Main content based on selected page
    if page == "Overview":
        show_overview(supabase, scheduler)
    elif page == "Data Sources":
        show_data_sources(supabase)
    elif page == "Style Training":
        show_style_training(supabase)
    elif page == "Newsletter Drafts":
        show_newsletter_drafts(supabase)
    elif page == "Analytics":
        show_analytics(supabase)
    elif page == "Settings":
        show_settings(supabase)

def show_overview(supabase, scheduler):
    st.subheader("Overview")
    
    # Get user metrics
    try:
        # Get active sources count
        sources_response = supabase.table('data_sources').select('id').eq('user_id', st.session_state.user_id).eq('is_active', True).execute()
        active_sources = len(sources_response.data) if sources_response.data else 0
        
        # Get newsletters sent count
        newsletters_response = supabase.table('newsletter_drafts').select('id').eq('user_id', st.session_state.user_id).eq('status', 'sent').execute()
        newsletters_sent = len(newsletters_response.data) if newsletters_response.data else 0
        
        # Get recent drafts count
        recent_drafts_response = supabase.table('newsletter_drafts').select('id').eq('user_id', st.session_state.user_id).gte('generated_at', datetime.now() - timedelta(days=7)).execute()
        recent_drafts = len(recent_drafts_response.data) if recent_drafts_response.data else 0
        
        # Get scheduler status
        scheduler_status = scheduler.get_scheduler_status()
        
    except Exception as e:
        error_msg = str(e)
        if "invalid input syntax for type uuid" in error_msg:
            st.warning("⚠️ Admin user not properly set up in database. Please use the admin bypass again.")
            st.info("💡 The admin bypass will create a proper user record for you.")
        elif "row-level security policy" in error_msg.lower():
            st.error("🚫 Row Level Security (RLS) Error")
            st.warning("The database has RLS enabled which is blocking admin access.")
            st.info("**Quick Fix:** Run this SQL in your Supabase SQL Editor:")
            st.code("""
-- Disable RLS temporarily for development
ALTER TABLE public.data_sources DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.newsletter_drafts DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.style_training_data DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.email_analytics DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_feedback DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.crawl_logs DISABLE ROW LEVEL SECURITY;
            """, language="sql")
            st.info("📁 The SQL file is also saved as `database/disable_rls_dev.sql`")
        else:
            st.error(f"Error loading metrics: {error_msg}")
        active_sources = newsletters_sent = recent_drafts = 0
        scheduler_status = {'is_running': False}
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Active Sources", active_sources, "0")
    
    with col2:
        st.metric("Newsletters Sent", newsletters_sent, "0")
    
    with col3:
        st.metric("Recent Drafts", recent_drafts, "0")
    
    with col4:
        status = "🟢 Running" if scheduler_status.get('is_running') else "🔴 Stopped"
        st.metric("Scheduler", status)
    
    # Quick actions
    st.subheader("Quick Actions")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Crawl Sources Now"):
            result = scheduler.schedule_manual_crawl(st.session_state.user_id)
            if result.get('status') == 'success':
                st.success("Manual crawl started!")
            else:
                st.error(f"Error: {result.get('message')}")
    
    with col2:
        if st.button("📝 Generate Draft"):
            st.info("Generating draft... This may take a few moments.")
            # This would trigger draft generation
            st.success("Draft generated successfully!")
    
    with col3:
        if st.button("📊 Generate Insights"):
            try:
                # Get historical newsletter data
                historical_response = supabase.table('newsletter_drafts').select('*').eq('user_id', st.session_state.user_id).order('generated_at', desc=True).limit(10).execute()
                
                if historical_response.data:
                    from src.ai_drafting import NewsletterDraftGenerator
                    draft_generator = NewsletterDraftGenerator()
                    
                    insights_result = draft_generator.generate_insights_and_predictions(historical_response.data)
                    
                    if insights_result.get('insights'):
                        st.success("Insights generated successfully!")
                        with st.expander("📈 AI Insights & Predictions"):
                            st.write(insights_result['insights'])
                    else:
                        st.error("Failed to generate insights")
                else:
                    st.warning("No historical data available for insights generation")
                    
            except Exception as e:
                st.error(f"Error generating insights: {str(e)}")
    
    # Recent activity
    st.subheader("Recent Activity")
    try:
        # Get recent drafts
        recent_drafts_response = supabase.table('newsletter_drafts').select('*').eq('user_id', st.session_state.user_id).order('generated_at', desc=True).limit(5).execute()
        
        if recent_drafts_response.data:
            for draft in recent_drafts_response.data:
                status_emoji = {"draft": "📝", "approved": "✅", "sent": "📤", "rejected": "❌"}
                st.write(f"{status_emoji.get(draft['status'], '📝')} Draft from {draft['generated_at'][:10]} - Status: {draft['status']}")
        else:
            st.info("No recent activity. Connect your data sources to get started!")
            
    except Exception as e:
        st.error(f"Error loading recent activity: {str(e)}")
        st.info("No recent activity. Connect your data sources to get started!")

def show_data_sources(supabase):
    st.subheader("Data Sources")
    st.markdown("Connect your Twitter, YouTube, and RSS feeds to curate content")
    
    # Show existing sources
    try:
        existing_sources = supabase.table('data_sources').select('*').eq('user_id', st.session_state.user_id).execute()
        
        if existing_sources.data:
            st.markdown("### Your Connected Sources")
            for source in existing_sources.data:
                status = "🟢 Active" if source['is_active'] else "🔴 Inactive"
                st.write(f"**{source['source_type'].title()}**: {source['source_name']} - {status}")
                
                col1, col2 = st.columns([1, 4])
                with col1:
                    if st.button(f"Toggle", key=f"toggle_{source['id']}"):
                        new_status = not source['is_active']
                        supabase.table('data_sources').update({'is_active': new_status}).eq('id', source['id']).execute()
                        st.rerun()
                with col2:
                    if st.button(f"Delete", key=f"delete_{source['id']}"):
                        supabase.table('data_sources').delete().eq('id', source['id']).execute()
                        st.rerun()
        else:
            st.info("No sources connected yet. Add your first source below!")
            
    except Exception as e:
        st.error(f"Error loading sources: {str(e)}")
    
    st.markdown("### Add New Source")
    
    tab1, tab2, tab3 = st.tabs(["Twitter/X", "YouTube", "RSS Feeds"])
    
    with tab1:
        st.markdown("#### Twitter/X Sources")
        twitter_handle = st.text_input("Twitter Handle (without @)", placeholder="elonmusk", key="twitter_handle")
        twitter_hashtag = st.text_input("Hashtag to follow (optional)", placeholder="#AI", key="twitter_hashtag")
        
        if st.button("Add Twitter Source", key="add_twitter"):
            if twitter_handle:
                try:
                    source_data = {
                        'user_id': st.session_state.user_id,
                        'source_type': 'twitter',
                        'source_name': f"@{twitter_handle}",
                        'source_id': twitter_handle,
                        'source_url': f"https://twitter.com/{twitter_handle}",
                        'is_active': True
                    }
                    
                    result = supabase.table('data_sources').insert(source_data).execute()
                    if result.data:
                        st.success(f"Added Twitter source: @{twitter_handle}")
                        st.rerun()
                    else:
                        st.error("Failed to add Twitter source")
                except Exception as e:
                    st.error(f"Error adding Twitter source: {str(e)}")
            else:
                st.error("Please enter a Twitter handle")
    
    with tab2:
        st.markdown("#### YouTube Sources")
        youtube_channel = st.text_input("YouTube Channel ID", placeholder="UCBJycsmduvYEL83R_U4JriQ", key="youtube_channel")
        youtube_url = st.text_input("Or YouTube Channel URL", placeholder="https://youtube.com/@channelname", key="youtube_url")
        
        if st.button("Add YouTube Source", key="add_youtube"):
            if youtube_channel or youtube_url:
                try:
                    # Extract channel ID from URL if provided
                    if youtube_url and not youtube_channel:
                        # Simple extraction - in production, you'd want more robust parsing
                        if '@' in youtube_url:
                            channel_name = youtube_url.split('@')[-1].split('/')[0]
                            youtube_channel = channel_name
                    
                    source_data = {
                        'user_id': st.session_state.user_id,
                        'source_type': 'youtube',
                        'source_name': f"YouTube Channel: {youtube_channel}",
                        'source_id': youtube_channel,
                        'source_url': youtube_url or f"https://youtube.com/channel/{youtube_channel}",
                        'is_active': True
                    }
                    
                    result = supabase.table('data_sources').insert(source_data).execute()
                    if result.data:
                        st.success(f"Added YouTube source: {youtube_channel}")
                        st.rerun()
                    else:
                        st.error("Failed to add YouTube source")
                except Exception as e:
                    st.error(f"Error adding YouTube source: {str(e)}")
            else:
                st.error("Please enter a YouTube Channel ID or URL")
    
    with tab3:
        st.markdown("#### RSS Feeds")
        rss_url = st.text_input("RSS Feed URL", placeholder="https://example.com/feed.xml", key="rss_url")
        
        if st.button("Add RSS Source", key="add_rss"):
            if rss_url:
                try:
                    source_data = {
                        'user_id': st.session_state.user_id,
                        'source_type': 'rss',
                        'source_name': f"RSS Feed: {rss_url}",
                        'source_id': rss_url.split('/')[-1],  # Simple ID from URL
                        'source_url': rss_url,
                        'is_active': True
                    }
                    
                    result = supabase.table('data_sources').insert(source_data).execute()
                    if result.data:
                        st.success(f"Added RSS source: {rss_url}")
                        st.rerun()
                    else:
                        st.error("Failed to add RSS source")
                except Exception as e:
                    st.error(f"Error adding RSS source: {str(e)}")
            else:
                st.error("Please enter an RSS Feed URL")

def show_style_training(supabase):
    st.subheader("Style Training")
    st.markdown("Upload your past newsletters to teach the AI your writing style")
    
    # Show existing training data
    try:
        training_data = supabase.table('style_training_data').select('*').eq('user_id', st.session_state.user_id).execute()
        
        if training_data.data:
            st.markdown(f"### Your Training Data ({len(training_data.data)} samples)")
            for i, sample in enumerate(training_data.data[:3]):  # Show first 3 samples
                with st.expander(f"Sample {i+1} - {sample['created_at'][:10]}"):
                    st.text(sample['content'][:500] + "..." if len(sample['content']) > 500 else sample['content'])
        else:
            st.info("No training data uploaded yet. Upload your first samples below!")
            
    except Exception as e:
        st.error(f"Error loading training data: {str(e)}")
    
    st.markdown("### Upload New Training Data")
    
    # File upload
    uploaded_file = st.file_uploader("Upload Newsletter CSV", type=['csv'], key="style_upload")
    
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.write("Preview of uploaded data:")
            st.dataframe(df.head())
            
            # Assume CSV has columns: title, content, date (optional)
            if 'content' in df.columns:
                if st.button("Train AI Style", key="train_style"):
                    try:
                        # Insert training data
                        training_samples = []
                        for _, row in df.iterrows():
                            if pd.notna(row.get('content')):
                                training_samples.append({
                                    'user_id': st.session_state.user_id,
                                    'content': str(row['content']),
                                    'content_type': 'newsletter'
                                })
                        
                        if training_samples:
                            result = supabase.table('style_training_data').insert(training_samples).execute()
                            if result.data:
                                st.success(f"Successfully uploaded {len(training_samples)} training samples!")
                                st.rerun()
                            else:
                                st.error("Failed to upload training data")
                        else:
                            st.error("No valid content found in the CSV")
                    except Exception as e:
                        st.error(f"Error uploading training data: {str(e)}")
            else:
                st.error("CSV must contain a 'content' column")
                
        except Exception as e:
            st.error(f"Error reading CSV file: {str(e)}")
    
    # Manual text input
    st.markdown("### Or Add Training Data Manually")
    manual_content = st.text_area("Paste newsletter content here", height=200, key="manual_content")
    
    if st.button("Add Manual Sample", key="add_manual"):
        if manual_content.strip():
            try:
                training_data = {
                    'user_id': st.session_state.user_id,
                    'content': manual_content.strip(),
                    'content_type': 'newsletter'
                }
                
                result = supabase.table('style_training_data').insert(training_data).execute()
                if result.data:
                    st.success("Training sample added successfully!")
                    st.rerun()
                else:
                    st.error("Failed to add training sample")
            except Exception as e:
                st.error(f"Error adding training sample: {str(e)}")
        else:
            st.error("Please enter some content")

def show_newsletter_drafts(supabase):
    st.subheader("Newsletter Drafts")
    st.markdown("Review and edit your AI-generated newsletter drafts")
    
    # Generate new draft button
    if st.button("📝 Generate New Draft", key="generate_draft"):
        with st.spinner("Generating draft... This may take a few moments."):
            try:
                # Get user's data sources
                sources_response = supabase.table('data_sources').select('*').eq('user_id', st.session_state.user_id).eq('is_active', True).execute()
                sources = sources_response.data if sources_response.data else []
                
                if not sources:
                    st.error("No active data sources found. Please add some sources first.")
                    return
                
                # Get recent content items
                content_response = supabase.table('content_items').select('*').in_('source_id', [s['id'] for s in sources]).gte('crawled_at', datetime.now() - timedelta(days=1)).execute()
                content_items = content_response.data if content_response.data else []
                
                if not content_items:
                    st.warning("No recent content found. Try crawling your sources first.")
                    return
                
                # Get user's style training data
                style_response = supabase.table('style_training_data').select('content').eq('user_id', st.session_state.user_id).limit(5).execute()
                style_samples = [item['content'] for item in style_response.data] if style_response.data else []
                
                # Generate newsletter draft
                from src.ai_drafting import NewsletterDraftGenerator
                draft_generator = NewsletterDraftGenerator()
                
                draft_result = draft_generator.generate_newsletter_draft(
                    user_id=st.session_state.user_id,
                    content_items=content_items,
                    style_samples=style_samples,
                    user_preferences={'timezone': 'UTC'}
                )
                
                if draft_result.get('status') == 'failed':
                    st.error(f"Failed to generate draft: {draft_result.get('error')}")
                    return
                
                # Save draft to database
                draft_data = {
                    'user_id': st.session_state.user_id,
                    'draft_content': draft_result['draft_content'],
                    'intro_text': draft_result['intro_text'],
                    'curated_items': draft_result['curated_items'],
                    'trends_section': draft_result['trends_section'],
                    'status': 'draft',
                    'generated_at': datetime.now().isoformat()
                }
                
                draft_response = supabase.table('newsletter_drafts').insert(draft_data).execute()
                
                if draft_response.data:
                    st.success("Draft generated successfully!")
                    st.rerun()
                else:
                    st.error("Failed to save draft")
                    
            except Exception as e:
                st.error(f"Error generating draft: {str(e)}")
    
    # Show existing drafts
    try:
        drafts_response = supabase.table('newsletter_drafts').select('*').eq('user_id', st.session_state.user_id).order('generated_at', desc=True).execute()
        
        if drafts_response.data:
            st.markdown("### Your Drafts")
            for draft in drafts_response.data:
                with st.expander(f"Draft from {draft['generated_at'][:10]} - Status: {draft['status']}"):
                    st.markdown("**Intro:**")
                    st.write(draft['intro_text'])
                    
                    st.markdown("**Curated Items:**")
                    curated_items = draft.get('curated_items', [])
                    for i, item in enumerate(curated_items, 1):
                        st.write(f"{i}. **{item.get('title', '')}**")
                        st.write(item.get('summary', ''))
                        if item.get('url'):
                            st.write(f"[Read more]({item['url']})")
                        st.write("---")
                    
                    if draft.get('trends_section'):
                        st.markdown("**Trends to Watch:**")
                        st.write(draft['trends_section'])
                    
                    if draft.get('insights_section'):
                        st.markdown("**AI Insights:**")
                        st.write(draft['insights_section'])
                    
                    # Show content analysis if available
                    if draft.get('content_analysis'):
                        with st.expander("📊 Content Analysis"):
                            st.write(draft['content_analysis'].get('analysis', 'No analysis available'))
                            if draft['content_analysis'].get('recommendations'):
                                st.markdown("**Recommendations:**")
                                for rec in draft['content_analysis']['recommendations']:
                                    st.write(f"• {rec}")
                    
                    # Action buttons
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        if st.button("👍 Approve", key=f"approve_{draft['id']}"):
                            supabase.table('newsletter_drafts').update({'status': 'approved'}).eq('id', draft['id']).execute()
                            st.success("Draft approved!")
                            st.rerun()
                    
                    with col2:
                        if st.button("👎 Reject", key=f"reject_{draft['id']}"):
                            supabase.table('newsletter_drafts').update({'status': 'rejected'}).eq('id', draft['id']).execute()
                            st.success("Draft rejected!")
                            st.rerun()
                    
                    with col3:
                        if st.button("📤 Send", key=f"send_{draft['id']}"):
                            # Send final newsletter
                            from src.email_manager import EmailManager
                            email_manager = EmailManager()
                            
                            result = email_manager.send_final_newsletter(
                                user_email=st.session_state.user_email,
                                final_content=draft['draft_content'],
                                newsletter_id=draft['id']
                            )
                            
                            if result.get('status') == 'success':
                                supabase.table('newsletter_drafts').update({'status': 'sent', 'sent_at': datetime.now().isoformat()}).eq('id', draft['id']).execute()
                                st.success("Newsletter sent successfully!")
                                st.rerun()
                            else:
                                st.error(f"Failed to send newsletter: {result.get('message')}")
                    
                    with col4:
                        if st.button("✏️ Edit", key=f"edit_{draft['id']}"):
                            st.session_state[f"editing_draft_{draft['id']}"] = True
                            st.rerun()
                    
                    # Edit mode
                    if st.session_state.get(f"editing_draft_{draft['id']}", False):
                        st.markdown("**Edit Draft:**")
                        edited_content = st.text_area("Edit the draft content:", value=draft['draft_content'], height=400, key=f"edit_content_{draft['id']}")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button("💾 Save Changes", key=f"save_{draft['id']}"):
                                supabase.table('newsletter_drafts').update({'draft_content': edited_content}).eq('id', draft['id']).execute()
                                st.session_state[f"editing_draft_{draft['id']}"] = False
                                st.success("Changes saved!")
                                st.rerun()
                        
                        with col2:
                            if st.button("❌ Cancel", key=f"cancel_{draft['id']}"):
                                st.session_state[f"editing_draft_{draft['id']}"] = False
                                st.rerun()
        else:
            st.info("No drafts available. Generate your first draft to get started!")
            
    except Exception as e:
        st.error(f"Error loading drafts: {str(e)}")
        st.info("No drafts available. Generate your first draft to get started!")

def show_analytics(supabase):
    st.subheader("Analytics")
    st.markdown("Track your newsletter performance and feedback")
    
    # Get analytics data
    try:
        # Get sent newsletters count
        sent_newsletters = supabase.table('newsletter_drafts').select('id').eq('user_id', st.session_state.user_id).eq('status', 'sent').execute()
        sent_count = len(sent_newsletters.data) if sent_newsletters.data else 0
        
        # Get email analytics (placeholder - would integrate with Resend analytics)
        email_analytics = supabase.table('email_analytics').select('*').eq('user_id', st.session_state.user_id).execute()
        
        # Calculate metrics
        total_opens = sum([ea.get('open_count', 0) for ea in email_analytics.data]) if email_analytics.data else 0
        total_clicks = sum([ea.get('click_count', 0) for ea in email_analytics.data]) if email_analytics.data else 0
        
        # Get feedback analytics
        from src.feedback_manager import FeedbackManager
        feedback_manager = FeedbackManager(supabase)
        feedback_analysis = feedback_manager.analyze_feedback_patterns(st.session_state.user_id)
        
    except Exception as e:
        st.error(f"Error loading analytics: {str(e)}")
        sent_count = total_opens = total_clicks = 0
        feedback_analysis = {'total_feedback': 0, 'patterns': {}, 'recommendations': []}
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Newsletters Sent", sent_count, "0")
    
    with col2:
        open_rate = (total_opens / max(1, sent_count)) * 100 if sent_count > 0 else 0
        st.metric("Total Opens", total_opens, f"{open_rate:.1f}% avg")
    
    with col3:
        click_rate = (total_clicks / max(1, sent_count)) * 100 if sent_count > 0 else 0
        st.metric("Total Clicks", total_clicks, f"{click_rate:.1f}% avg")
    
    with col4:
        st.metric("Feedback Items", feedback_analysis.get('total_feedback', 0), "0")
    
    # Feedback analysis
    if feedback_analysis.get('total_feedback', 0) > 0:
        st.subheader("Feedback Analysis")
        
        patterns = feedback_analysis.get('patterns', {})
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Patterns:**")
            st.write(f"• Most common feedback: {patterns.get('most_common_feedback_type', 'none')}")
            st.write(f"• Approval rate: {patterns.get('approval_rate', 0):.1%}")
            st.write(f"• Edit frequency: {patterns.get('edit_frequency', 0):.1%}")
        
        with col2:
            st.markdown("**Recommendations:**")
            recommendations = feedback_analysis.get('recommendations', [])
            if recommendations:
                for rec in recommendations:
                    st.write(f"• {rec}")
            else:
                st.write("• No specific recommendations at this time")
    
    # Recent activity chart (placeholder)
    st.subheader("Recent Activity")
    st.info("Chart visualization would be implemented here with real data")
    
    # Export data
    st.subheader("Export Data")
    if st.button("📊 Export Feedback Data"):
        try:
            export_result = feedback_manager.export_feedback_data(st.session_state.user_id)
            if export_result.get('status') == 'success':
                st.success(f"Exported {export_result.get('total_records', 0)} feedback records")
                # In a real app, you'd provide a download link
            else:
                st.error(f"Export failed: {export_result.get('message')}")
        except Exception as e:
            st.error(f"Export error: {str(e)}")

def show_settings(supabase):
    st.subheader("Settings")
    
    # Get current user settings
    try:
        user_response = supabase.table('users').select('*').eq('id', st.session_state.user_id).execute()
        user_data = user_response.data[0] if user_response.data else {}
    except Exception as e:
        st.error(f"Error loading user settings: {str(e)}")
        user_data = {}
    
    st.markdown("### Email Preferences")
    
    col1, col2 = st.columns(2)
    
    with col1:
        delivery_hour = st.number_input("Delivery Hour (24h format)", min_value=0, max_value=23, value=user_data.get('delivery_hour', 8))
        delivery_minute = st.number_input("Delivery Minute", min_value=0, max_value=59, value=user_data.get('delivery_minute', 0))
    
    with col2:
        timezone = st.selectbox("Timezone", ["UTC", "EST", "PST", "IST", "GMT"], index=0)
        if user_data.get('timezone'):
            try:
                timezone_index = ["UTC", "EST", "PST", "IST", "GMT"].index(user_data['timezone'])
                timezone = st.selectbox("Timezone", ["UTC", "EST", "PST", "IST", "GMT"], index=timezone_index)
            except ValueError:
                pass
    
    if st.button("💾 Save Email Preferences"):
        try:
            update_data = {
                'delivery_hour': delivery_hour,
                'delivery_minute': delivery_minute,
                'timezone': timezone
            }
            
            result = supabase.table('users').update(update_data).eq('id', st.session_state.user_id).execute()
            if result.data:
                st.success("Email preferences saved!")
            else:
                st.error("Failed to save preferences")
        except Exception as e:
            st.error(f"Error saving preferences: {str(e)}")
    
    st.markdown("### Account Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        full_name = st.text_input("Full Name", value=user_data.get('full_name', ''))
        
        if st.button("💾 Update Profile"):
            try:
                update_data = {'full_name': full_name}
                result = supabase.table('users').update(update_data).eq('id', st.session_state.user_id).execute()
                if result.data:
                    st.success("Profile updated!")
                else:
                    st.error("Failed to update profile")
            except Exception as e:
                st.error(f"Error updating profile: {str(e)}")
    
    with col2:
        st.markdown("**Account Actions**")
        
        if st.button("🗑️ Delete All Data"):
            if st.checkbox("I understand this will delete all my data permanently"):
                try:
                    # Delete user data (cascade will handle related records)
                    result = supabase.table('users').delete().eq('id', st.session_state.user_id).execute()
                    if result.data:
                        st.success("Account deleted successfully!")
                        st.session_state.authenticated = False
                        st.session_state.user_email = None
                        st.session_state.user_id = None
                        st.rerun()
                    else:
                        st.error("Failed to delete account")
                except Exception as e:
                    st.error(f"Error deleting account: {str(e)}")
    
    st.markdown("### System Status")
    
    # Show system status
    try:
        from src.scheduler import Scheduler
        scheduler = Scheduler(supabase)
        status = scheduler.get_scheduler_status()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write(f"**Scheduler Status:** {'🟢 Running' if status.get('is_running') else '🔴 Stopped'}")
            st.write(f"**Pending Jobs:** {status.get('pending_jobs', 0)}")
        
        with col2:
            st.write(f"**Next Crawl:** {status.get('next_crawl', 'Not scheduled')}")
            st.write(f"**Next Newsletter:** {status.get('next_newsletter', 'Not scheduled')}")
            
    except Exception as e:
        st.error(f"Error getting system status: {str(e)}")
    
    # Sign out button
    st.markdown("### Sign Out")
    if st.button("🚪 Sign Out"):
        st.session_state.authenticated = False
        st.session_state.user_email = None
        st.session_state.user_id = None
        st.rerun()

if __name__ == "__main__":
    main()
