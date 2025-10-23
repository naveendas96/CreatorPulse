# CreatorPulse MVP

An AI-assisted daily curation and newsletter drafting tool for creators and agencies. This MVP aggregates content from Twitter/X, YouTube, and RSS feeds, detects trending content, and generates ready-to-review email drafts in each user's own tone of voice.

## 🚀 Features

### Core Functionality
- **Multi-source Content Aggregation**: Connect Twitter handles, YouTube channels, and RSS feeds
- **AI-Powered Newsletter Drafting**: Generate personalized newsletters using OpenAI GPT-3.5-turbo
- **Style Learning**: Upload past newsletters to teach the AI your writing style
- **Automated Scheduling**: Daily newsletter generation at 08:00 local time
- **Email Delivery**: Send drafts and final newsletters via Resend
- **Feedback Collection**: Collect user feedback to improve AI recommendations
- **Analytics Dashboard**: Track newsletter performance and engagement

### Technical Stack
- **Frontend**: Streamlit (Python web framework)
- **Database**: Supabase (PostgreSQL with real-time features)
- **AI**: Groq LLM (Llama 3) for content generation and dynamic reasoning
- **Email**: Resend for email delivery and analytics
- **Web Scraping**: Firecrawl for Twitter, YouTube, and RSS content
- **Scheduling**: Python schedule library for automated tasks

## 📋 Prerequisites

- Python 3.8+
- Supabase account and project
- Groq API key
- Resend API key
- Firecrawl API key

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd creator-pulse
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env_example.txt .env
   ```
   
   Edit `.env` with your API keys:
   ```
   SUPABASE_URL=your_supabase_url_here
   SUPABASE_KEY=your_supabase_anon_key_here
   RESEND_API_KEY=your_resend_api_key_here
   FIRECRAWL_API_KEY=your_firecrawl_api_key_here
   GROQ_API_KEY=your_groq_api_key_here
   APP_SECRET_KEY=your_secret_key_here
   ```

4. **Set up Supabase database**
   - Create a new Supabase project
   - Run the SQL commands from `database/schema.sql` in your Supabase SQL editor
   - Enable Row Level Security (RLS) policies as defined in the schema

5. **Run the application**
   
   **Option 1: Simple run**
   ```bash
   python run.py
   ```
   
   **Option 2: Direct Streamlit**
   ```bash
   streamlit run app.py
   ```
   
   **Option 3: With full setup check**
   ```bash
   python start.py
   ```

## 🗄️ Database Schema

The application uses the following main tables:

- **users**: User profiles and preferences
- **data_sources**: Connected Twitter, YouTube, and RSS sources
- **content_items**: Crawled content from sources
- **newsletter_drafts**: AI-generated newsletter drafts
- **style_training_data**: User's past newsletters for style learning
- **email_analytics**: Email performance metrics
- **user_feedback**: User feedback on drafts
- **crawl_logs**: Logs of content crawling activities

## 🔧 Configuration

### Supabase Setup
1. Create a new project in Supabase
2. Go to Settings > API to get your URL and anon key
3. Run the schema SQL in the SQL editor
4. Enable email authentication in Authentication settings

### API Keys Setup

#### Groq
1. Get API key from https://console.groq.com/keys
2. Add to `.env` as `GROQ_API_KEY`

#### Resend
1. Sign up at https://resend.com
2. Get API key from dashboard
3. Add to `.env` as `RESEND_API_KEY`

#### Firecrawl
1. Sign up at https://firecrawl.dev
2. Get API key from dashboard
3. Add to `.env` as `FIRECRAWL_API_KEY`

## 📱 Usage

### Getting Started
1. **Sign Up**: Create an account with email verification
2. **Connect Sources**: Add your Twitter handles, YouTube channels, and RSS feeds
3. **Upload Training Data**: Upload past newsletters to teach the AI your style
4. **Set Preferences**: Configure delivery time and timezone
5. **Generate Drafts**: Create AI-generated newsletter drafts
6. **Review & Send**: Edit, approve, and send newsletters

### Daily Workflow
1. **Automatic Crawling**: System crawls sources 4 times per day
2. **Draft Generation**: AI generates newsletter at 07:30 daily
3. **Email Delivery**: Draft sent to user at 08:00 local time
4. **Review Process**: User reviews, edits, and approves draft
5. **Final Send**: Approved newsletter sent to subscribers

## 🔄 Architecture

### Components

1. **Main Application** (`app.py`)
   - Streamlit web interface
   - User authentication and session management
   - Dashboard with multiple pages

2. **Data Sources** (`src/data_sources.py`)
   - Firecrawl integration for web scraping
   - Twitter, YouTube, and RSS content crawling
   - Trending content detection

3. **AI Drafting** (`src/ai_drafting.py`)
   - OpenAI integration for content generation
   - Style learning from user samples
   - Newsletter assembly and formatting

4. **Email Management** (`src/email_manager.py`)
   - Resend integration for email delivery
   - HTML email template generation
   - Analytics tracking

5. **Scheduling** (`src/scheduler.py`)
   - Automated content crawling
   - Daily newsletter generation
   - Background task management

6. **Feedback System** (`src/feedback_manager.py`)
   - User feedback collection
   - Pattern analysis and recommendations
   - Data export functionality

### Data Flow

```
User Sources → Firecrawl → Content Items → AI Drafting → Email Delivery
     ↓              ↓            ↓            ↓            ↓
  Supabase ← Analytics ← Feedback ← Review ← User Interface
```

## 🚀 Deployment

### Local Development
```bash
streamlit run app.py
```

### Production Deployment
1. **Streamlit Cloud**: Deploy directly from GitHub
2. **Cloud Platforms**: Deploy on AWS, GCP, or Azure
3. **VPS/Server**: Run directly on any Python-compatible server

### Environment Variables for Production
- Set all required API keys in `.env` file
- Configure `DEBUG_MODE=False`
- Set secure `APP_SECRET_KEY`
- Configure production email settings

## 📊 Monitoring

### Logs
- Application logs via Python logging
- Database logs in Supabase dashboard
- Email delivery logs in Resend dashboard

### Metrics
- Newsletter generation success rate
- Email delivery rates
- User engagement metrics
- AI draft approval rates

## 🔒 Security

### Data Protection
- Row Level Security (RLS) in Supabase
- User data isolation
- API key protection
- GDPR compliance features

### Authentication
- Supabase Auth integration
- Email verification
- Session management
- Secure password handling

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Verify Supabase URL and key
   - Check RLS policies
   - Ensure schema is properly set up

2. **API Key Issues**
   - Verify all API keys are correct
   - Check API quotas and limits
   - Ensure keys have proper permissions

3. **Email Delivery Problems**
   - Verify Resend API key
   - Check email domain configuration
   - Review email content for spam triggers

4. **Content Crawling Issues**
   - Verify Firecrawl API key
   - Check source URLs are accessible
   - Review rate limiting

### Debug Mode
Set `DEBUG_MODE=True` in `.env` for detailed error messages.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the documentation

## 🔮 Future Enhancements

- Multi-language support
- Advanced analytics dashboard
- Integration with more email platforms
- Social media posting capabilities
- Advanced AI model fine-tuning
- Team collaboration features
- API for third-party integrations

---

**CreatorPulse MVP** - Transforming content curation from hours to minutes with AI assistance.
