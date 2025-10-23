# CreatorPulse MVP - Windows Setup Guide

This guide helps Windows users set up CreatorPulse MVP quickly and easily.

## 📋 Prerequisites

- Python 3.8 or higher installed
- Git (optional, for cloning repository)
- Text editor (Notepad++, VS Code, or any text editor)

## 🚀 Quick Setup

### Step 1: Download/Clone the Project
```cmd
git clone <repository-url>
cd creator-pulse
```

Or download and extract the ZIP file to a folder.

### Step 2: Install Python Dependencies
Open Command Prompt or PowerShell in the project folder and run:
```cmd
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables
1. Copy `env_example.txt` to `.env`
2. Open `.env` file in a text editor
3. Replace the placeholder values with your actual API keys:

```
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_anon_key_here
RESEND_API_KEY=your_resend_api_key_here
FIRECRAWL_API_KEY=your_firecrawl_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
```

### Step 4: Set Up Database
1. Go to [Supabase](https://supabase.com) and create a new project
2. Go to SQL Editor in your Supabase dashboard
3. Copy and paste the contents of `database/schema.sql`
4. Run the SQL commands

### Step 5: Run the Application

**Option 1: Double-click run.bat**
- Simply double-click the `run.bat` file

**Option 2: Command line**
```cmd
python run.py
```

**Option 3: Direct Streamlit**
```cmd
streamlit run app.py
```

## 🌐 Access the Application

Once running, open your web browser and go to:
```
http://localhost:8501
```

## 🔑 Getting API Keys

### Supabase
1. Go to [supabase.com](https://supabase.com)
2. Create a new project
3. Go to Settings > API
4. Copy the Project URL and anon public key

### Groq
1. Go to [console.groq.com](https://console.groq.com)
2. Sign up for an account
3. Go to API Keys section
4. Create a new API key

### Resend
1. Go to [resend.com](https://resend.com)
2. Sign up for an account
3. Go to API Keys section
4. Create a new API key

### Firecrawl
1. Go to [firecrawl.dev](https://firecrawl.dev)
2. Sign up for an account
3. Go to API Keys section
4. Create a new API key

## 🛠️ Troubleshooting

### Common Issues

**"pip is not recognized"**
- Make sure Python is installed and added to PATH
- Try using `python -m pip` instead of `pip`

**"streamlit is not recognized"**
- Make sure you installed requirements: `pip install -r requirements.txt`

**"Module not found" errors**
- Check if all dependencies are installed
- Try running: `pip install --upgrade -r requirements.txt`

**Port 8501 already in use**
- Close other applications using port 8501
- Or run with different port: `streamlit run app.py --server.port=8502`

**Database connection errors**
- Verify Supabase URL and key in `.env` file
- Check if database schema is properly set up

### Getting Help

1. Check the main README.md file
2. Run the test script: `python test_setup.py`
3. Check application logs for error messages

## 📱 Using the Application

1. **Sign Up**: Create an account with your email
2. **Connect Sources**: Add Twitter handles, YouTube channels, RSS feeds
3. **Upload Training Data**: Upload past newsletters to teach AI your style
4. **Generate Drafts**: Create AI-generated newsletter drafts
5. **Review & Send**: Edit, approve, and send newsletters

## 🔒 Security Notes

- Never share your `.env` file
- Keep your API keys secure
- Don't commit `.env` file to version control

## 🎉 You're Ready!

Your CreatorPulse MVP is now running! Start by creating an account and connecting your first data source.

---

**Need help?** Check the main README.md or create an issue in the repository.
