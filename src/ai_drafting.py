import os
import groq
from typing import List, Dict, Any, Optional
import json
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NewsletterDraftGenerator:
    def __init__(self):
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        if self.groq_api_key:
            self.client = groq.Groq(api_key=self.groq_api_key)
        else:
            logger.warning("GROQ_API_KEY not found. AI features will be limited.")
            self.client = None
    
    def generate_newsletter_draft(
        self, 
        user_id: str,
        content_items: List[Dict[str, Any]], 
        style_samples: List[str] = None,
        user_preferences: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate a complete newsletter draft using Groq LLM with dynamic analysis
        """
        try:
            # Dynamic content analysis for better curation
            content_analysis = self.analyze_content_dynamically(content_items, user_preferences)
            
            # Filter and rank content items based on analysis
            curated_items = self._curate_content(content_items)
            trending_items = [item for item in content_items if item.get('is_trending', False)]
            
            # Generate intro with dynamic insights
            intro = self._generate_intro(user_preferences, style_samples)
            
            # Generate curated content summaries
            curated_summaries = self._generate_content_summaries(curated_items, style_samples)
            
            # Generate trends section with dynamic analysis
            trends_section = self._generate_trends_section(trending_items, style_samples)
            
            # Add dynamic insights section if available
            insights_section = ""
            if content_analysis.get('recommendations'):
                insights_section = self._generate_insights_section(content_analysis['recommendations'])
            
            # Combine into final draft
            draft_content = self._assemble_draft(intro, curated_summaries, trends_section, insights_section)
            
            return {
                'intro_text': intro,
                'curated_items': curated_summaries,
                'trends_section': trends_section,
                'insights_section': insights_section,
                'content_analysis': content_analysis,
                'draft_content': draft_content,
                'generated_at': datetime.now(),
                'status': 'draft'
            }
            
        except Exception as e:
            logger.error(f"Error generating newsletter draft: {str(e)}")
            return {
                'error': str(e),
                'status': 'failed'
            }
    
    def _curate_content(self, content_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Curate and rank content items for inclusion
        """
        # Sort by engagement score and recency
        sorted_items = sorted(
            content_items, 
            key=lambda x: (x.get('engagement_score', 0), x.get('published_at', datetime.min)), 
            reverse=True
        )
        
        # Take top 5-8 items
        return sorted_items[:8]
    
    def _generate_intro(self, user_preferences: Dict[str, Any], style_samples: List[str]) -> str:
        """
        Generate personalized intro based on user style using Groq LLM
        """
        if not self.client:
            return "Welcome to today's curated content! Here's what caught our attention..."
        
        try:
            # Build context from style samples
            style_context = ""
            if style_samples:
                style_context = f"Here are examples of the user's writing style:\n" + "\n".join(style_samples[:3])
            
            prompt = f"""
            Write a brief, engaging newsletter intro (2-3 sentences) for a daily content curation newsletter.
            
            {style_context}
            
            The intro should:
            - Be personal and engaging
            - Set expectations for the content
            - Match the user's writing style if examples are provided
            - Be concise but warm
            
            Write only the intro text, no additional formatting.
            """
            
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",  # Using Llama 3 model via Groq
                messages=[
                    {"role": "system", "content": "You are a skilled newsletter writer who creates engaging, personalized content."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating intro: {str(e)}")
            return "Welcome to today's curated content! Here's what caught our attention..."
    
    def _generate_content_summaries(self, curated_items: List[Dict[str, Any]], style_samples: List[str]) -> List[Dict[str, Any]]:
        """
        Generate summaries for curated content items
        """
        summaries = []
        
        for item in curated_items:
            try:
                summary = self._generate_item_summary(item, style_samples)
                summaries.append({
                    'title': item.get('title', ''),
                    'summary': summary,
                    'url': item.get('url', ''),
                    'source_type': item.get('source_type', ''),
                    'published_at': item.get('published_at'),
                    'engagement_score': item.get('engagement_score', 0)
                })
            except Exception as e:
                logger.error(f"Error generating summary for item {item.get('title')}: {str(e)}")
                # Fallback to basic summary
                summaries.append({
                    'title': item.get('title', ''),
                    'summary': item.get('content', '')[:200] + '...',
                    'url': item.get('url', ''),
                    'source_type': item.get('source_type', ''),
                    'published_at': item.get('published_at'),
                    'engagement_score': item.get('engagement_score', 0)
                })
        
        return summaries
    
    def _generate_item_summary(self, item: Dict[str, Any], style_samples: List[str]) -> str:
        """
        Generate a summary for a single content item using Groq LLM
        """
        if not self.client:
            # Fallback to truncated content
            content = item.get('content', '')
            return content[:200] + '...' if len(content) > 200 else content
        
        try:
            content = item.get('content', '')
            title = item.get('title', '')
            
            # Build style context
            style_context = ""
            if style_samples:
                style_context = f"Match this writing style:\n" + "\n".join(style_samples[:2])
            
            prompt = f"""
            Summarize this content item in 2-3 sentences for a newsletter:
            
            Title: {title}
            Content: {content[:1000]}  # Limit content length
            
            {style_context}
            
            The summary should:
            - Capture the key points
            - Be engaging and informative
            - Match the user's writing style if provided
            - Include a call-to-action to read more
            - Be concise but compelling
            
            Write only the summary text.
            """
            
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",  # Using Llama 3 model via Groq
                messages=[
                    {"role": "system", "content": "You are a skilled content curator who creates engaging summaries."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating item summary: {str(e)}")
            # Fallback to truncated content
            content = item.get('content', '')
            return content[:200] + '...' if len(content) > 200 else content
    
    def _generate_trends_section(self, trending_items: List[Dict[str, Any]], style_samples: List[str]) -> str:
        """
        Generate trends section for trending content using Groq LLM
        """
        if not trending_items:
            return ""
        
        if not self.client:
            return "Trending topics to watch: " + ", ".join([item.get('title', '') for item in trending_items[:3]])
        
        try:
            # Build trends context
            trends_text = ""
            for item in trending_items[:5]:
                trends_text += f"- {item.get('title', '')}: {item.get('content', '')[:100]}\n"
            
            # Build style context
            style_context = ""
            if style_samples:
                style_context = f"Match this writing style:\n" + "\n".join(style_samples[:2])
            
            prompt = f"""
            Write a "Trends to Watch" section for a newsletter based on these trending items:
            
            {trends_text}
            
            {style_context}
            
            The section should:
            - Highlight 3-5 key trends
            - Be engaging and informative
            - Match the user's writing style if provided
            - Encourage readers to stay informed
            - Be concise but insightful
            
            Format as a brief section with bullet points or short paragraphs.
            """
            
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",  # Using Llama 3 model via Groq
                messages=[
                    {"role": "system", "content": "You are a trend analyst who identifies and explains emerging topics."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating trends section: {str(e)}")
            return "Trending topics to watch: " + ", ".join([item.get('title', '') for item in trending_items[:3]])
    
    def _generate_insights_section(self, recommendations: List[str]) -> str:
        """
        Generate insights section based on dynamic analysis recommendations
        """
        if not self.client or not recommendations:
            return ""
        
        try:
            recommendations_text = "\n".join([f"- {rec}" for rec in recommendations])
            
            prompt = f"""
            Create an "AI Insights" section for a newsletter based on these recommendations:
            
            {recommendations_text}
            
            The section should:
            - Be concise and actionable
            - Connect insights to newsletter content
            - Provide value to readers
            - Be written in an engaging, professional tone
            
            Format as a brief section with clear, actionable insights.
            """
            
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are a newsletter editor who creates valuable insights sections that add depth to content curation."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=250,
                temperature=0.6
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating insights section: {str(e)}")
            return ""
    
    def _assemble_draft(self, intro: str, curated_summaries: List[Dict[str, Any]], trends_section: str, insights_section: str = "") -> str:
        """
        Assemble the complete newsletter draft
        """
        draft = f"{intro}\n\n"
        
        # Add curated content
        draft += "## Today's Curated Content\n\n"
        for i, item in enumerate(curated_summaries, 1):
            draft += f"### {i}. {item['title']}\n"
            draft += f"{item['summary']}\n"
            if item['url']:
                draft += f"[Read more]({item['url']})\n\n"
            else:
                draft += "\n"
        
        # Add trends section
        if trends_section:
            draft += "## Trends to Watch\n\n"
            draft += f"{trends_section}\n\n"
        
        # Add insights section
        if insights_section:
            draft += "## AI Insights\n\n"
            draft += f"{insights_section}\n\n"
        
        # Add footer
        draft += "---\n"
        draft += "*This newsletter was curated and drafted by CreatorPulse AI using Groq LLM. "
        draft += "Review and edit as needed before sending to your audience.*\n"
        
        return draft
    
    def analyze_content_dynamically(self, content_items: List[Dict[str, Any]], user_preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Use Groq LLM to dynamically analyze and reason about content for better curation
        """
        if not self.client or not content_items:
            return {'analysis': 'No analysis available', 'recommendations': []}
        
        try:
            # Prepare content for analysis
            content_text = ""
            for i, item in enumerate(content_items[:10]):  # Analyze top 10 items
                content_text += f"{i+1}. {item.get('title', '')}\n"
                content_text += f"   Content: {item.get('content', '')[:300]}\n"
                content_text += f"   Source: {item.get('source_type', '')}\n"
                content_text += f"   Engagement: {item.get('engagement_score', 0)}\n\n"
            
            prompt = f"""
            Analyze the following content items for a newsletter and provide insights:
            
            {content_text}
            
            Please provide:
            1. Key themes and topics emerging from this content
            2. Which items would be most valuable for a newsletter audience
            3. Potential connections between different pieces of content
            4. Trending topics that might be worth highlighting
            5. Content gaps or missing perspectives
            
            Format your response as a structured analysis with clear sections.
            """
            
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are an expert content analyst who identifies patterns, trends, and valuable insights from diverse content sources."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.6
            )
            
            analysis_text = response.choices[0].message.content.strip()
            
            # Extract recommendations from analysis
            recommendations = self._extract_recommendations_from_analysis(analysis_text)
            
            return {
                'analysis': analysis_text,
                'recommendations': recommendations,
                'content_count': len(content_items),
                'analyzed_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in dynamic content analysis: {str(e)}")
            return {
                'analysis': 'Analysis failed due to technical error',
                'recommendations': [],
                'error': str(e)
            }
    
    def _extract_recommendations_from_analysis(self, analysis_text: str) -> List[str]:
        """
        Extract actionable recommendations from the analysis text
        """
        recommendations = []
        
        # Simple keyword-based extraction (in production, you'd use more sophisticated NLP)
        lines = analysis_text.split('\n')
        for line in lines:
            line = line.strip()
            if any(keyword in line.lower() for keyword in ['recommend', 'suggest', 'consider', 'should', 'might want']):
                if line.startswith('-') or line.startswith('•') or line.startswith('*'):
                    recommendations.append(line[1:].strip())
                elif len(line) > 20:  # Only add substantial recommendations
                    recommendations.append(line)
        
        return recommendations[:5]  # Limit to top 5 recommendations
    
    def generate_insights_and_predictions(self, historical_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Use Groq LLM to generate insights and predictions based on historical newsletter data
        """
        if not self.client or not historical_data:
            return {'insights': 'No historical data available', 'predictions': []}
        
        try:
            # Prepare historical data summary
            data_summary = f"Historical newsletter data from {len(historical_data)} past newsletters:\n\n"
            
            for i, newsletter in enumerate(historical_data[:5]):  # Last 5 newsletters
                data_summary += f"Newsletter {i+1}:\n"
                data_summary += f"- Sent: {newsletter.get('sent_at', 'Unknown')}\n"
                data_summary += f"- Status: {newsletter.get('status', 'Unknown')}\n"
                data_summary += f"- Content items: {len(newsletter.get('curated_items', []))}\n"
                if newsletter.get('feedback'):
                    data_summary += f"- Feedback: {newsletter['feedback']}\n"
                data_summary += "\n"
            
            prompt = f"""
            Based on this historical newsletter data, provide insights and predictions:
            
            {data_summary}
            
            Please analyze:
            1. Patterns in content performance
            2. User engagement trends
            3. Optimal content mix recommendations
            4. Predictions for future newsletter success
            5. Suggestions for content strategy improvements
            
            Focus on actionable insights that can improve newsletter quality and engagement.
            """
            
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are a data analyst specializing in newsletter performance and content strategy optimization."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=600,
                temperature=0.5
            )
            
            insights_text = response.choices[0].message.content.strip()
            
            return {
                'insights': insights_text,
                'data_points_analyzed': len(historical_data),
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating insights: {str(e)}")
            return {
                'insights': 'Insights generation failed',
                'error': str(e)
            }
    
    def learn_from_feedback(self, draft_id: str, feedback: Dict[str, Any]) -> Dict[str, Any]:
        """
        Learn from user feedback to improve future drafts
        """
        try:
            # Store feedback for future style learning
            # This is a simplified version - in production, you'd want more sophisticated learning
            
            feedback_summary = {
                'draft_id': draft_id,
                'feedback_type': feedback.get('type', 'general'),
                'positive_feedback': feedback.get('positive', []),
                'negative_feedback': feedback.get('negative', []),
                'suggestions': feedback.get('suggestions', []),
                'timestamp': datetime.now()
            }
            
            logger.info(f"Learned from feedback for draft {draft_id}: {feedback_summary}")
            
            return {
                'status': 'success',
                'message': 'Feedback recorded for future improvements'
            }
            
        except Exception as e:
            logger.error(f"Error learning from feedback: {str(e)}")
            return {
                'status': 'error',
                'message': str(e)
            }
