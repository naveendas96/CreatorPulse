import os
import resend
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailManager:
    def __init__(self):
        self.resend_api_key = os.getenv("RESEND_API_KEY")
        if self.resend_api_key:
            resend.api_key = self.resend_api_key
        else:
            logger.warning("RESEND_API_KEY not found. Email features will be limited.")
        
        self.from_email = os.getenv("FROM_EMAIL", "noreply@creatorpulse.com")
        self.from_name = os.getenv("FROM_NAME", "CreatorPulse")
    
    def send_newsletter_draft(
        self, 
        user_email: str, 
        draft_content: str, 
        user_name: str = None,
        newsletter_id: str = None
    ) -> Dict[str, Any]:
        """
        Send newsletter draft to user for review
        """
        try:
            if not self.resend_api_key:
                logger.error("Resend API key not configured")
                return {'status': 'error', 'message': 'Email service not configured'}
            
            # Prepare email content
            subject = f"Your Daily Newsletter Draft - {datetime.now().strftime('%B %d, %Y')}"
            
            # Create HTML version of the draft
            html_content = self._convert_to_html(draft_content)
            
            # Prepare email data
            email_data = {
                "from": f"{self.from_name} <{self.from_email}>",
                "to": [user_email],
                "subject": subject,
                "html": html_content,
                "text": draft_content
            }
            
            # Add tracking parameters if newsletter_id is provided
            if newsletter_id:
                email_data["tags"] = [
                    {"name": "newsletter_id", "value": newsletter_id},
                    {"name": "type", "value": "draft"}
                ]
            
            # Send email
            response = resend.Emails.send(email_data)
            
            if response.get('id'):
                logger.info(f"Newsletter draft sent successfully to {user_email}")
                return {
                    'status': 'success',
                    'email_id': response['id'],
                    'message': 'Newsletter draft sent successfully'
                }
            else:
                logger.error(f"Failed to send newsletter draft: {response}")
                return {
                    'status': 'error',
                    'message': 'Failed to send email'
                }
                
        except Exception as e:
            logger.error(f"Error sending newsletter draft: {str(e)}")
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def send_final_newsletter(
        self, 
        user_email: str, 
        final_content: str, 
        user_name: str = None,
        newsletter_id: str = None
    ) -> Dict[str, Any]:
        """
        Send final approved newsletter to user's audience
        """
        try:
            if not self.resend_api_key:
                logger.error("Resend API key not configured")
                return {'status': 'error', 'message': 'Email service not configured'}
            
            # Prepare email content
            subject = f"Daily Newsletter - {datetime.now().strftime('%B %d, %Y')}"
            
            # Create HTML version of the content
            html_content = self._convert_to_html(final_content)
            
            # Prepare email data
            email_data = {
                "from": f"{user_name or 'Creator'} <{user_email}>",
                "to": [user_email],  # In production, this would be the subscriber list
                "subject": subject,
                "html": html_content,
                "text": final_content
            }
            
            # Add tracking parameters
            if newsletter_id:
                email_data["tags"] = [
                    {"name": "newsletter_id", "value": newsletter_id},
                    {"name": "type", "value": "final"}
                ]
            
            # Send email
            response = resend.Emails.send(email_data)
            
            if response.get('id'):
                logger.info(f"Final newsletter sent successfully")
                return {
                    'status': 'success',
                    'email_id': response['id'],
                    'message': 'Newsletter sent successfully'
                }
            else:
                logger.error(f"Failed to send final newsletter: {response}")
                return {
                    'status': 'error',
                    'message': 'Failed to send email'
                }
                
        except Exception as e:
            logger.error(f"Error sending final newsletter: {str(e)}")
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def _convert_to_html(self, markdown_content: str) -> str:
        """
        Convert markdown content to HTML for email
        """
        try:
            # Simple markdown to HTML conversion
            html = markdown_content
            
            # Convert headers
            html = html.replace('## ', '<h2>').replace('\n', '</h2>\n')
            html = html.replace('### ', '<h3>').replace('\n', '</h3>\n')
            
            # Convert links
            import re
            html = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', html)
            
            # Convert line breaks
            html = html.replace('\n', '<br>\n')
            
            # Wrap in email template
            email_template = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Newsletter</title>
                <style>
                    body {{
                        font-family: Arial, sans-serif;
                        line-height: 1.6;
                        color: #333;
                        max-width: 600px;
                        margin: 0 auto;
                        padding: 20px;
                    }}
                    h2 {{
                        color: #2c3e50;
                        border-bottom: 2px solid #3498db;
                        padding-bottom: 10px;
                    }}
                    h3 {{
                        color: #34495e;
                        margin-top: 30px;
                    }}
                    a {{
                        color: #3498db;
                        text-decoration: none;
                    }}
                    a:hover {{
                        text-decoration: underline;
                    }}
                    .footer {{
                        margin-top: 40px;
                        padding-top: 20px;
                        border-top: 1px solid #eee;
                        font-size: 12px;
                        color: #666;
                    }}
                </style>
            </head>
            <body>
                {html}
                <div class="footer">
                    <p>This newsletter was curated and drafted by CreatorPulse AI.</p>
                    <p><a href="#">Unsubscribe</a> | <a href="#">Update Preferences</a></p>
                </div>
            </body>
            </html>
            """
            
            return email_template
            
        except Exception as e:
            logger.error(f"Error converting to HTML: {str(e)}")
            # Fallback to plain text
            return f"<pre>{markdown_content}</pre>"
    
    def get_email_analytics(self, email_id: str) -> Dict[str, Any]:
        """
        Get analytics for a sent email
        """
        try:
            if not self.resend_api_key:
                return {'status': 'error', 'message': 'Email service not configured'}
            
            # Note: Resend API doesn't provide detailed analytics in the free tier
            # This is a placeholder for future implementation
            logger.info(f"Analytics requested for email {email_id}")
            
            return {
                'status': 'success',
                'email_id': email_id,
                'analytics': {
                    'opens': 0,
                    'clicks': 0,
                    'delivered': True,
                    'bounced': False
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting email analytics: {str(e)}")
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def send_welcome_email(self, user_email: str, user_name: str = None) -> Dict[str, Any]:
        """
        Send welcome email to new users
        """
        try:
            if not self.resend_api_key:
                return {'status': 'error', 'message': 'Email service not configured'}
            
            subject = "Welcome to CreatorPulse!"
            
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <title>Welcome to CreatorPulse</title>
                <style>
                    body {{
                        font-family: Arial, sans-serif;
                        line-height: 1.6;
                        color: #333;
                        max-width: 600px;
                        margin: 0 auto;
                        padding: 20px;
                    }}
                    .header {{
                        text-align: center;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        padding: 40px 20px;
                        border-radius: 10px;
                        margin-bottom: 30px;
                    }}
                    .content {{
                        padding: 20px 0;
                    }}
                    .cta {{
                        text-align: center;
                        margin: 30px 0;
                    }}
                    .cta a {{
                        background: #3498db;
                        color: white;
                        padding: 15px 30px;
                        text-decoration: none;
                        border-radius: 5px;
                        display: inline-block;
                    }}
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>Welcome to CreatorPulse!</h1>
                    <p>Your AI-powered newsletter assistant is ready to help</p>
                </div>
                
                <div class="content">
                    <h2>Hi {user_name or 'there'}!</h2>
                    
                    <p>Welcome to CreatorPulse! We're excited to help you create engaging newsletters with AI assistance.</p>
                    
                    <h3>What's next?</h3>
                    <ol>
                        <li><strong>Connect your sources:</strong> Add your Twitter, YouTube, and RSS feeds</li>
                        <li><strong>Upload past newsletters:</strong> Help us learn your writing style</li>
                        <li><strong>Set your schedule:</strong> Choose when you want to receive drafts</li>
                        <li><strong>Start creating:</strong> Get your first AI-drafted newsletter tomorrow!</li>
                    </ol>
                    
                    <div class="cta">
                        <a href="#">Get Started Now</a>
                    </div>
                    
                    <p>If you have any questions, just reply to this email. We're here to help!</p>
                    
                    <p>Best regards,<br>The CreatorPulse Team</p>
                </div>
            </body>
            </html>
            """
            
            email_data = {
                "from": f"{self.from_name} <{self.from_email}>",
                "to": [user_email],
                "subject": subject,
                "html": html_content,
                "tags": [
                    {"name": "type", "value": "welcome"}
                ]
            }
            
            response = resend.Emails.send(email_data)
            
            if response.get('id'):
                logger.info(f"Welcome email sent to {user_email}")
                return {
                    'status': 'success',
                    'email_id': response['id']
                }
            else:
                return {
                    'status': 'error',
                    'message': 'Failed to send welcome email'
                }
                
        except Exception as e:
            logger.error(f"Error sending welcome email: {str(e)}")
            return {
                'status': 'error',
                'message': str(e)
            }
