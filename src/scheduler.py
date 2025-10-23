import schedule
import time
import threading
from datetime import datetime, timedelta
import pytz
from typing import Dict, Any, List
import logging
from supabase import Client
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Scheduler:
    def __init__(self, supabase_client: Client):
        self.supabase = supabase_client
        self.is_running = False
        self.scheduler_thread = None
        
    def start_scheduler(self):
        """
        Start the background scheduler
        """
        if self.is_running:
            logger.warning("Scheduler is already running")
            return
        
        self.is_running = True
        self.scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.scheduler_thread.start()
        logger.info("Scheduler started")
    
    def stop_scheduler(self):
        """
        Stop the background scheduler
        """
        self.is_running = False
        if self.scheduler_thread:
            self.scheduler_thread.join()
        logger.info("Scheduler stopped")
    
    def _run_scheduler(self):
        """
        Main scheduler loop
        """
        while self.is_running:
            try:
                # Schedule daily newsletter generation
                schedule.every().day.at("07:30").do(self._generate_daily_newsletters)
                
                # Schedule content crawling (4 times per day)
                schedule.every(6).hours.do(self._crawl_all_sources)
                
                # Run pending jobs
                schedule.run_pending()
                time.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Error in scheduler loop: {str(e)}")
                time.sleep(60)
    
    def _generate_daily_newsletters(self):
        """
        Generate daily newsletters for all users
        """
        try:
            logger.info("Starting daily newsletter generation")
            
            # Get all active users
            users_response = self.supabase.table('users').select('*').execute()
            users = users_response.data if users_response.data else []
            
            for user in users:
                try:
                    self._generate_user_newsletter(user)
                except Exception as e:
                    logger.error(f"Error generating newsletter for user {user['id']}: {str(e)}")
                    continue
            
            logger.info("Daily newsletter generation completed")
            
        except Exception as e:
            logger.error(f"Error in daily newsletter generation: {str(e)}")
    
    def _generate_user_newsletter(self, user: Dict[str, Any]):
        """
        Generate newsletter for a specific user
        """
        try:
            user_id = user['id']
            user_email = user['email']
            user_timezone = user.get('timezone', 'UTC')
            delivery_hour = user.get('delivery_hour', 8)
            delivery_minute = user.get('delivery_minute', 0)
            
            # Check if it's time to deliver for this user's timezone
            if not self._is_delivery_time(user_timezone, delivery_hour, delivery_minute):
                return
            
            # Get user's data sources
            sources_response = self.supabase.table('data_sources').select('*').eq('user_id', user_id).eq('is_active', True).execute()
            sources = sources_response.data if sources_response.data else []
            
            if not sources:
                logger.warning(f"No active sources found for user {user_id}")
                return
            
            # Get recent content items
            content_response = self.supabase.table('content_items').select('*').in_('source_id', [s['id'] for s in sources]).gte('crawled_at', datetime.now() - timedelta(days=1)).execute()
            content_items = content_response.data if content_response.data else []
            
            if not content_items:
                logger.warning(f"No recent content found for user {user_id}")
                return
            
            # Get user's style training data
            style_response = self.supabase.table('style_training_data').select('content').eq('user_id', user_id).limit(5).execute()
            style_samples = [item['content'] for item in style_response.data] if style_response.data else []
            
            # Generate newsletter draft
            from src.ai_drafting import NewsletterDraftGenerator
            from src.email_manager import EmailManager
            
            draft_generator = NewsletterDraftGenerator()
            email_manager = EmailManager()
            
            # Generate draft
            draft_result = draft_generator.generate_newsletter_draft(
                user_id=user_id,
                content_items=content_items,
                style_samples=style_samples,
                user_preferences={'timezone': user_timezone}
            )
            
            if draft_result.get('status') == 'failed':
                logger.error(f"Failed to generate draft for user {user_id}")
                return
            
            # Save draft to database
            draft_data = {
                'user_id': user_id,
                'draft_content': draft_result['draft_content'],
                'intro_text': draft_result['intro_text'],
                'curated_items': draft_result['curated_items'],
                'trends_section': draft_result['trends_section'],
                'status': 'draft',
                'generated_at': datetime.now().isoformat()
            }
            
            draft_response = self.supabase.table('newsletter_drafts').insert(draft_data).execute()
            
            if draft_response.data:
                draft_id = draft_response.data[0]['id']
                
                # Send draft to user
                email_result = email_manager.send_newsletter_draft(
                    user_email=user_email,
                    draft_content=draft_result['draft_content'],
                    user_name=user.get('full_name'),
                    newsletter_id=draft_id
                )
                
                if email_result.get('status') == 'success':
                    logger.info(f"Newsletter draft sent to {user_email}")
                else:
                    logger.error(f"Failed to send draft to {user_email}: {email_result.get('message')}")
            
        except Exception as e:
            logger.error(f"Error generating newsletter for user {user.get('id')}: {str(e)}")
    
    def _crawl_all_sources(self):
        """
        Crawl all active data sources
        """
        try:
            logger.info("Starting content crawling")
            
            # Get all active sources
            sources_response = self.supabase.table('data_sources').select('*').eq('is_active', True).execute()
            sources = sources_response.data if sources_response.data else []
            
            from src.data_sources import DataSourceManager
            data_manager = DataSourceManager()
            
            for source in sources:
                try:
                    self._crawl_source(source, data_manager)
                except Exception as e:
                    logger.error(f"Error crawling source {source['id']}: {str(e)}")
                    continue
            
            logger.info("Content crawling completed")
            
        except Exception as e:
            logger.error(f"Error in content crawling: {str(e)}")
    
    def _crawl_source(self, source: Dict[str, Any], data_manager):
        """
        Crawl a specific data source
        """
        try:
            source_type = source['source_type']
            source_id = source['id']
            
            # Crawl content based on source type
            if source_type == 'twitter':
                items = data_manager.crawl_twitter_source(source['source_id'])
            elif source_type == 'youtube':
                items = data_manager.crawl_youtube_source(source['source_id'])
            elif source_type == 'rss':
                items = data_manager.crawl_rss_source(source['source_url'])
            else:
                logger.warning(f"Unknown source type: {source_type}")
                return
            
            # Save crawled items to database
            for item in items:
                try:
                    item_data = {
                        'source_id': source_id,
                        'title': item.get('title', ''),
                        'content': item.get('content', ''),
                        'url': item.get('url', ''),
                        'published_at': item.get('published_at').isoformat() if item.get('published_at') else None,
                        'engagement_score': item.get('engagement_score', 0),
                        'is_trending': item.get('is_trending', False),
                        'metadata': item.get('metadata', {})
                    }
                    
                    self.supabase.table('content_items').insert(item_data).execute()
                    
                except Exception as e:
                    logger.error(f"Error saving content item: {str(e)}")
                    continue
            
            # Log crawl success
            crawl_log = {
                'source_id': source_id,
                'crawl_type': 'scheduled',
                'status': 'success',
                'items_found': len(items),
                'crawled_at': datetime.now().isoformat()
            }
            
            self.supabase.table('crawl_logs').insert(crawl_log).execute()
            
            logger.info(f"Crawled {len(items)} items from source {source_id}")
            
        except Exception as e:
            logger.error(f"Error crawling source {source.get('id')}: {str(e)}")
            
            # Log crawl failure
            try:
                crawl_log = {
                    'source_id': source['id'],
                    'crawl_type': 'scheduled',
                    'status': 'failed',
                    'items_found': 0,
                    'error_message': str(e),
                    'crawled_at': datetime.now().isoformat()
                }
                
                self.supabase.table('crawl_logs').insert(crawl_log).execute()
            except:
                pass
    
    def _is_delivery_time(self, user_timezone: str, delivery_hour: int, delivery_minute: int) -> bool:
        """
        Check if it's delivery time for the user's timezone
        """
        try:
            # Get current time in user's timezone
            user_tz = pytz.timezone(user_timezone)
            current_time = datetime.now(user_tz)
            
            # Check if current time matches delivery time (within 1 hour window)
            target_time = current_time.replace(hour=delivery_hour, minute=delivery_minute, second=0, microsecond=0)
            
            # Allow delivery within 1 hour of target time
            time_diff = abs((current_time - target_time).total_seconds())
            return time_diff <= 3600  # 1 hour in seconds
            
        except Exception as e:
            logger.error(f"Error checking delivery time: {str(e)}")
            return False
    
    def schedule_manual_crawl(self, user_id: str) -> Dict[str, Any]:
        """
        Schedule a manual crawl for a user's sources
        """
        try:
            # Get user's sources
            sources_response = self.supabase.table('data_sources').select('*').eq('user_id', user_id).eq('is_active', True).execute()
            sources = sources_response.data if sources_response.data else []
            
            if not sources:
                return {'status': 'error', 'message': 'No active sources found'}
            
            # Start crawl in background
            def crawl_user_sources():
                from src.data_sources import DataSourceManager
                data_manager = DataSourceManager()
                
                for source in sources:
                    try:
                        self._crawl_source(source, data_manager)
                    except Exception as e:
                        logger.error(f"Error in manual crawl for source {source['id']}: {str(e)}")
            
            crawl_thread = threading.Thread(target=crawl_user_sources, daemon=True)
            crawl_thread.start()
            
            return {'status': 'success', 'message': 'Manual crawl started'}
            
        except Exception as e:
            logger.error(f"Error scheduling manual crawl: {str(e)}")
            return {'status': 'error', 'message': str(e)}
    
    def get_scheduler_status(self) -> Dict[str, Any]:
        """
        Get current scheduler status
        """
        return {
            'is_running': self.is_running,
            'next_crawl': schedule.next_run(),
            'next_newsletter': schedule.next_run(),
            'pending_jobs': len(schedule.jobs)
        }
