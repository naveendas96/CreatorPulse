# CreatorPulse MVP Deployment Guide

This guide covers different deployment options for the CreatorPulse MVP.

## 🚀 Quick Start (Local Development)

1. **Clone and setup**
   ```bash
   git clone <repository-url>
   cd creator-pulse
   pip install -r requirements.txt
   ```

2. **Configure environment**
   ```bash
   cp env_example.txt .env
   # Edit .env with your API keys
   ```

3. **Test setup**
   ```bash
   python test_setup.py
   ```

4. **Run application**
   ```bash
   python start.py
   # or
   streamlit run app.py
   ```

## 🖥️ Server Deployment

### Direct Python Deployment

1. **Setup environment**
   ```bash
   cp env_example.txt .env
   # Edit .env with your API keys
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run application**
   ```bash
   streamlit run app.py --server.port=8501 --server.address=0.0.0.0
   ```

4. **Run in background (using nohup)**
   ```bash
   nohup streamlit run app.py --server.port=8501 --server.address=0.0.0.0 > app.log 2>&1 &
   ```

## ☁️ Cloud Deployment

### Streamlit Cloud (Easiest)

1. **Push to GitHub**
   ```bash
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **Deploy on Streamlit Cloud**
   - Go to https://share.streamlit.io
   - Connect your GitHub repository
   - Set environment variables in the dashboard
   - Deploy!

### AWS EC2

1. **Launch EC2 instance**
   - Choose Ubuntu 20.04 LTS
   - t3.medium or larger
   - Open port 8501 in security group

2. **Setup on EC2**
   ```bash
   sudo apt update
   sudo apt install python3-pip git
   git clone <repository-url>
   cd creator-pulse
   pip3 install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp env_example.txt .env
   nano .env  # Add your API keys
   ```

4. **Run with systemd**
   ```bash
   sudo nano /etc/systemd/system/creatorpulse.service
   ```
   
   Add:
   ```ini
   [Unit]
   Description=CreatorPulse MVP
   After=network.target

   [Service]
   Type=simple
   User=ubuntu
   WorkingDirectory=/home/ubuntu/creator-pulse
   ExecStart=/usr/bin/python3 app.py
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

5. **Start service**
   ```bash
   sudo systemctl enable creatorpulse
   sudo systemctl start creatorpulse
   ```

### Google Cloud Platform

1. **Create Compute Engine instance**
   - Choose e2-medium or larger
   - Allow HTTP traffic

2. **Deploy directly on VM**
   ```bash
   # SSH into your instance
   git clone <repository-url>
   cd creator-pulse
   pip install -r requirements.txt
   cp env_example.txt .env
   # Edit .env with your API keys
   streamlit run app.py --server.port=8501 --server.address=0.0.0.0
   ```

### Azure

1. **Create App Service**
   ```bash
   az webapp create --resource-group myResourceGroup --plan myAppServicePlan --name myAppName --runtime "PYTHON|3.9"
   ```

2. **Deploy code**
   ```bash
   az webapp deployment source config --name myAppName --resource-group myResourceGroup --repo-url <repository-url> --branch main --manual-integration
   ```

## 🔧 Environment Variables

### Required Variables
```bash
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_anon_key_here
RESEND_API_KEY=your_resend_api_key_here
FIRECRAWL_API_KEY=your_firecrawl_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
```

### Optional Variables
```bash
APP_SECRET_KEY=your_secret_key_here
DEBUG_MODE=False
FROM_EMAIL=noreply@yourdomain.com
FROM_NAME=CreatorPulse
DEFAULT_TIMEZONE=UTC
DELIVERY_HOUR=8
DELIVERY_MINUTE=0
```

## 📊 Monitoring & Logs

### Application Logs
- Streamlit logs: Check console output
- Custom logs: Configure in `logging.basicConfig()`
- Background process logs: Check `app.log` file

### Database Monitoring
- Supabase Dashboard: Monitor queries and performance
- Set up alerts for high usage or errors

### Email Monitoring
- Resend Dashboard: Track delivery rates and bounces
- Set up webhooks for delivery events

## 🔒 Security Considerations

### Production Security
1. **Use HTTPS**: Always use SSL/TLS in production
2. **Secure API Keys**: Never commit API keys to version control
3. **Database Security**: Enable RLS policies in Supabase
4. **Rate Limiting**: Implement rate limiting for API endpoints
5. **Input Validation**: Validate all user inputs

### Environment Security
```bash
# Use strong, unique API keys
# Rotate keys regularly
# Monitor API usage
# Set up alerts for unusual activity
```

## 🚨 Troubleshooting

### Common Issues

1. **Port already in use**
   ```bash
   # Find process using port 8501
   lsof -i :8501
   # Kill process
   kill -9 <PID>
   ```

2. **Database connection errors**
   - Check Supabase URL and key
   - Verify RLS policies
   - Check network connectivity

3. **API rate limits**
   - Monitor API usage in dashboards
   - Implement exponential backoff
   - Consider upgrading API plans

4. **Memory issues**
   - Increase container memory limits
   - Optimize data processing
   - Implement pagination

### Health Checks

```bash
# Check if application is running
curl http://localhost:8501/_stcore/health

# Check running processes
ps aux | grep streamlit

# Check application logs
tail -f app.log

# Check system resources
htop
df -h
```

## 📈 Scaling Considerations

### Horizontal Scaling
- Use load balancer with multiple instances
- Implement session storage in database
- Use Redis for caching

### Vertical Scaling
- Increase server memory/CPU
- Optimize database queries
- Implement connection pooling

### Database Scaling
- Use Supabase Pro for better performance
- Implement read replicas
- Optimize queries and indexes

## 🔄 CI/CD Pipeline

### GitHub Actions Example
```yaml
name: Deploy CreatorPulse

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Streamlit Cloud
        run: |
          # Add deployment commands here
```

## 📞 Support

For deployment issues:
1. Check the troubleshooting section
2. Review logs for error messages
3. Test individual components
4. Create an issue in the repository

---

**Happy Deploying! 🚀**
