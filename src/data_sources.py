import os
import requests
import feedparser
from datetime import datetime, timedelta
from typing import List, Dict, Any
import json
from firecrawl import FirecrawlApp
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataSourceManager:
    def __init__(self):
        self.firecrawl_api_key = os.getenv("FIRECRAWL_API_KEY")
        if self.firecrawl_api_key:
            self.firecrawl = FirecrawlApp(api_key=self.firecrawl_api_key)
        else:
            logger.warning("FIRECRAWL_API_KEY not found. Some features may be limited.")
            self.firecrawl = None

    def crawl_twitter_source(self, handle: str, hashtag: str = None) -> List[Dict[str, Any]]:
        """
        Crawl Twitter/X content using Firecrawl
        """
        try:
            if not self.firecrawl:
                logger.error("Firecrawl not initialized")
                return []
            
            # Construct Twitter URL
            if hashtag:
                url = f"https://twitter.com/search?q={hashtag}&src=typed_query&f=live"
            else:
                url = f"https://twitter.com/{handle}"
            
            # Crawl the page
            crawl_result = self.firecrawl.scrape(url)
            
            if crawl_result.get('success'):
                content = crawl_result.get('data', {}).get('markdown', '')
                return self._parse_twitter_content(content, handle, hashtag)
            else:
                logger.error(f"Failed to crawl Twitter: {crawl_result.get('error')}")
                return []
                
        except Exception as e:
            logger.error(f"Error crawling Twitter source {handle}: {str(e)}")
            return []

    def crawl_youtube_source(self, channel_id: str) -> List[Dict[str, Any]]:
        """
        Crawl YouTube channel content using Firecrawl
        """
        try:
            if not self.firecrawl:
                logger.error("Firecrawl not initialized")
                return []
            
            # Construct YouTube URL
            url = f"https://www.youtube.com/channel/{channel_id}/videos"
            
            # Crawl the page
            crawl_result = self.firecrawl.scrape(url)
            
            if crawl_result.get('success'):
                content = crawl_result.get('data', {}).get('markdown', '')
                return self._parse_youtube_content(content, channel_id)
            else:
                logger.error(f"Failed to crawl YouTube: {crawl_result.get('error')}")
                return []
                
        except Exception as e:
            logger.error(f"Error crawling YouTube source {channel_id}: {str(e)}")
            return []

    def crawl_rss_source(self, rss_url: str) -> List[Dict[str, Any]]:
        """
        Crawl RSS feed content
        """
        try:
            # Parse RSS feed
            feed = feedparser.parse(rss_url)
            
            if feed.bozo:
                logger.warning(f"RSS feed may have issues: {rss_url}")
            
            items = []
            for entry in feed.entries[:10]:  # Limit to 10 most recent items
                item = {
                    'title': entry.get('title', ''),
                    'content': entry.get('summary', ''),
                    'url': entry.get('link', ''),
                    'published_at': self._parse_date(entry.get('published', '')),
                    'source_type': 'rss',
                    'source_url': rss_url,
                    'engagement_score': 0,
                    'is_trending': False
                }
                items.append(item)
            
            return items
            
        except Exception as e:
            logger.error(f"Error crawling RSS source {rss_url}: {str(e)}")
            return []

    def _parse_twitter_content(self, content: str, handle: str, hashtag: str = None) -> List[Dict[str, Any]]:
        """
        Parse Twitter content from markdown
        """
        items = []
        lines = content.split('\n')
        
        current_item = {}
        for line in lines:
            line = line.strip()
            if not line:
                if current_item:
                    items.append(current_item)
                    current_item = {}
                continue
            
            # Look for tweet patterns
            if line.startswith('**') and line.endswith('**'):
                if current_item:
                    items.append(current_item)
                current_item = {
                    'title': line.strip('*'),
                    'content': '',
                    'url': f"https://twitter.com/{handle}/status/",
                    'published_at': datetime.now(),
                    'source_type': 'twitter',
                    'source_id': handle,
                    'engagement_score': 0,
                    'is_trending': False
                }
            elif current_item and line:
                current_item['content'] += line + ' '
        
        if current_item:
            items.append(current_item)
        
        return items

    def _parse_youtube_content(self, content: str, channel_id: str) -> List[Dict[str, Any]]:
        """
        Parse YouTube content from markdown
        """
        items = []
        lines = content.split('\n')
        
        current_item = {}
        for line in lines:
            line = line.strip()
            if not line:
                if current_item:
                    items.append(current_item)
                    current_item = {}
                continue
            
            # Look for video patterns
            if '[' in line and ']' in line and '(' in line and ')' in line:
                if current_item:
                    items.append(current_item)
                
                # Extract title and URL
                title_start = line.find('[') + 1
                title_end = line.find(']')
                url_start = line.find('(') + 1
                url_end = line.find(')')
                
                if title_start < title_end and url_start < url_end:
                    title = line[title_start:title_end]
                    url = line[url_start:url_end]
                    
                    current_item = {
                        'title': title,
                        'content': '',
                        'url': url,
                        'published_at': datetime.now(),
                        'source_type': 'youtube',
                        'source_id': channel_id,
                        'engagement_score': 0,
                        'is_trending': False
                    }
            elif current_item and line:
                current_item['content'] += line + ' '
        
        if current_item:
            items.append(current_item)
        
        return items

    def _parse_date(self, date_str: str) -> datetime:
        """
        Parse various date formats
        """
        if not date_str:
            return datetime.now()
        
        try:
            # Try common date formats
            formats = [
                '%a, %d %b %Y %H:%M:%S %z',
                '%a, %d %b %Y %H:%M:%S %Z',
                '%Y-%m-%d %H:%M:%S',
                '%Y-%m-%d'
            ]
            
            for fmt in formats:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue
            
            # Fallback to current time
            return datetime.now()
            
        except Exception:
            return datetime.now()

    def detect_trending_content(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Simple trending detection based on engagement and recency
        """
        now = datetime.now()
        
        for item in items:
            # Calculate engagement score based on various factors
            score = 0
            
            # Recency bonus (newer content gets higher score)
            if item.get('published_at'):
                hours_ago = (now - item['published_at']).total_seconds() / 3600
                if hours_ago < 24:
                    score += 10
                elif hours_ago < 72:
                    score += 5
            
            # Content length bonus
            content_length = len(item.get('content', ''))
            if content_length > 500:
                score += 5
            elif content_length > 200:
                score += 2
            
            # Title keywords bonus
            title = item.get('title', '').lower()
            trending_keywords = ['ai', 'artificial intelligence', 'trending', 'breaking', 'new', 'latest']
            for keyword in trending_keywords:
                if keyword in title:
                    score += 3
            
            item['engagement_score'] = score
            item['is_trending'] = score >= 8
        
        return items

    def crawl_all_sources(self, sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Crawl all configured sources
        """
        all_items = []
        
        for source in sources:
            source_type = source.get('source_type')
            source_id = source.get('source_id')
            source_url = source.get('source_url')
            
            try:
                if source_type == 'twitter':
                    items = self.crawl_twitter_source(source_id)
                elif source_type == 'youtube':
                    items = self.crawl_youtube_source(source_id)
                elif source_type == 'rss':
                    items = self.crawl_rss_source(source_url)
                else:
                    logger.warning(f"Unknown source type: {source_type}")
                    continue
                
                all_items.extend(items)
                
            except Exception as e:
                logger.error(f"Error crawling source {source_id}: {str(e)}")
                continue
        
        # Detect trending content
        all_items = self.detect_trending_content(all_items)
        
        return all_items
