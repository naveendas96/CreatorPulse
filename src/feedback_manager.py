import os
from typing import Dict, Any, List
from datetime import datetime
import logging
from supabase import Client

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FeedbackManager:
    def __init__(self, supabase_client: Client):
        self.supabase = supabase_client
    
    def collect_feedback(
        self, 
        newsletter_id: str, 
        user_id: str, 
        feedback_type: str, 
        content_block_id: str = None,
        feedback_text: str = None
    ) -> Dict[str, Any]:
        """
        Collect user feedback on newsletter drafts
        """
        try:
            feedback_data = {
                'newsletter_id': newsletter_id,
                'user_id': user_id,
                'feedback_type': feedback_type,
                'content_block_id': content_block_id,
                'feedback_text': feedback_text,
                'created_at': datetime.now().isoformat()
            }
            
            result = self.supabase.table('user_feedback').insert(feedback_data).execute()
            
            if result.data:
                logger.info(f"Feedback collected for newsletter {newsletter_id}")
                return {
                    'status': 'success',
                    'message': 'Feedback recorded successfully'
                }
            else:
                return {
                    'status': 'error',
                    'message': 'Failed to record feedback'
                }
                
        except Exception as e:
            logger.error(f"Error collecting feedback: {str(e)}")
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def get_feedback_summary(self, newsletter_id: str) -> Dict[str, Any]:
        """
        Get feedback summary for a newsletter
        """
        try:
            feedback_response = self.supabase.table('user_feedback').select('*').eq('newsletter_id', newsletter_id).execute()
            
            if not feedback_response.data:
                return {
                    'total_feedback': 0,
                    'positive_feedback': 0,
                    'negative_feedback': 0,
                    'edit_requests': 0,
                    'comments': []
                }
            
            feedback_items = feedback_response.data
            
            # Categorize feedback
            positive_count = len([f for f in feedback_items if f['feedback_type'] == 'thumbs_up'])
            negative_count = len([f for f in feedback_items if f['feedback_type'] == 'thumbs_down'])
            edit_count = len([f for f in feedback_items if f['feedback_type'] == 'edit'])
            comments = [f for f in feedback_items if f['feedback_type'] == 'comment' and f.get('feedback_text')]
            
            return {
                'total_feedback': len(feedback_items),
                'positive_feedback': positive_count,
                'negative_feedback': negative_count,
                'edit_requests': edit_count,
                'comments': comments
            }
            
        except Exception as e:
            logger.error(f"Error getting feedback summary: {str(e)}")
            return {
                'total_feedback': 0,
                'positive_feedback': 0,
                'negative_feedback': 0,
                'edit_requests': 0,
                'comments': []
            }
    
    def get_user_feedback_history(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get user's feedback history
        """
        try:
            feedback_response = self.supabase.table('user_feedback').select('*, newsletter_drafts(draft_content, generated_at)').eq('user_id', user_id).order('created_at', desc=True).limit(limit).execute()
            
            return feedback_response.data if feedback_response.data else []
            
        except Exception as e:
            logger.error(f"Error getting user feedback history: {str(e)}")
            return []
    
    def analyze_feedback_patterns(self, user_id: str) -> Dict[str, Any]:
        """
        Analyze feedback patterns to improve AI recommendations
        """
        try:
            # Get all feedback for user
            feedback_response = self.supabase.table('user_feedback').select('*').eq('user_id', user_id).execute()
            
            if not feedback_response.data:
                return {
                    'total_feedback': 0,
                    'patterns': {},
                    'recommendations': []
                }
            
            feedback_items = feedback_response.data
            
            # Analyze patterns
            patterns = {
                'most_common_feedback_type': self._get_most_common_feedback_type(feedback_items),
                'average_feedback_per_newsletter': len(feedback_items) / max(1, len(set(f['newsletter_id'] for f in feedback_items))),
                'edit_frequency': len([f for f in feedback_items if f['feedback_type'] == 'edit']) / len(feedback_items),
                'approval_rate': len([f for f in feedback_items if f['feedback_type'] == 'thumbs_up']) / max(1, len(feedback_items))
            }
            
            # Generate recommendations
            recommendations = self._generate_recommendations(patterns, feedback_items)
            
            return {
                'total_feedback': len(feedback_items),
                'patterns': patterns,
                'recommendations': recommendations
            }
            
        except Exception as e:
            logger.error(f"Error analyzing feedback patterns: {str(e)}")
            return {
                'total_feedback': 0,
                'patterns': {},
                'recommendations': []
            }
    
    def _get_most_common_feedback_type(self, feedback_items: List[Dict[str, Any]]) -> str:
        """
        Get the most common feedback type
        """
        feedback_types = [f['feedback_type'] for f in feedback_items]
        if not feedback_types:
            return 'none'
        
        from collections import Counter
        most_common = Counter(feedback_types).most_common(1)
        return most_common[0][0] if most_common else 'none'
    
    def _generate_recommendations(self, patterns: Dict[str, Any], feedback_items: List[Dict[str, Any]]) -> List[str]:
        """
        Generate recommendations based on feedback patterns
        """
        recommendations = []
        
        # Low approval rate recommendation
        if patterns.get('approval_rate', 0) < 0.5:
            recommendations.append("Consider adjusting your content curation preferences - approval rate is below 50%")
        
        # High edit frequency recommendation
        if patterns.get('edit_frequency', 0) > 0.3:
            recommendations.append("High edit frequency detected - consider uploading more style training samples")
        
        # Most common feedback type recommendations
        most_common = patterns.get('most_common_feedback_type', 'none')
        if most_common == 'thumbs_down':
            recommendations.append("Consider reviewing your data sources - negative feedback is common")
        elif most_common == 'edit':
            recommendations.append("Frequent edits suggest style mismatch - upload more training samples")
        
        return recommendations
    
    def export_feedback_data(self, user_id: str) -> Dict[str, Any]:
        """
        Export feedback data for analysis
        """
        try:
            # Get comprehensive feedback data
            feedback_response = self.supabase.table('user_feedback').select('*, newsletter_drafts(draft_content, generated_at, status)').eq('user_id', user_id).execute()
            
            if not feedback_response.data:
                return {
                    'status': 'error',
                    'message': 'No feedback data found'
                }
            
            # Format data for export
            export_data = []
            for feedback in feedback_response.data:
                export_data.append({
                    'feedback_id': feedback['id'],
                    'newsletter_id': feedback['newsletter_id'],
                    'feedback_type': feedback['feedback_type'],
                    'content_block_id': feedback.get('content_block_id'),
                    'feedback_text': feedback.get('feedback_text'),
                    'created_at': feedback['created_at'],
                    'newsletter_generated_at': feedback.get('newsletter_drafts', {}).get('generated_at'),
                    'newsletter_status': feedback.get('newsletter_drafts', {}).get('status')
                })
            
            return {
                'status': 'success',
                'data': export_data,
                'total_records': len(export_data)
            }
            
        except Exception as e:
            logger.error(f"Error exporting feedback data: {str(e)}")
            return {
                'status': 'error',
                'message': str(e)
            }
