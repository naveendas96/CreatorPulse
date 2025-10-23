#!/usr/bin/env python3
"""
CreatorPulse MVP Test Script
Run this script to test all components and API connections
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        from supabase import create_client
        print("✅ Supabase imported successfully")
    except ImportError as e:
        print(f"❌ Supabase import failed: {e}")
        return False
    
    try:
        import groq
        print("✅ Groq imported successfully")
    except ImportError as e:
        print(f"❌ Groq import failed: {e}")
        return False
    
    try:
        import resend
        print("✅ Resend imported successfully")
    except ImportError as e:
        print(f"❌ Resend import failed: {e}")
        return False
    
    try:
        from firecrawl import FirecrawlApp
        print("✅ Firecrawl imported successfully")
    except ImportError as e:
        print(f"❌ Firecrawl import failed: {e}")
        return False
    
    return True

def test_api_keys():
    """Test if API keys are configured"""
    print("\n🔑 Testing API keys...")
    
    api_keys = {
        "SUPABASE_URL": os.getenv("SUPABASE_URL"),
        "SUPABASE_KEY": os.getenv("SUPABASE_KEY"),
        "RESEND_API_KEY": os.getenv("RESEND_API_KEY"),
        "FIRECRAWL_API_KEY": os.getenv("FIRECRAWL_API_KEY"),
        "GROQ_API_KEY": os.getenv("GROQ_API_KEY")
    }
    
    all_good = True
    for key_name, key_value in api_keys.items():
        if not key_value or key_value.startswith("your_"):
            print(f"❌ {key_name} not configured")
            all_good = False
        else:
            print(f"✅ {key_name} configured")
    
    return all_good

def test_supabase_connection():
    """Test Supabase connection"""
    print("\n🗄️ Testing Supabase connection...")
    
    try:
        from supabase import create_client
        
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")
        
        if not url or not key:
            print("❌ Supabase credentials not configured")
            return False
        
        supabase = create_client(url, key)
        
        # Test connection by trying to get auth info
        auth_info = supabase.auth.get_session()
        print("✅ Supabase connection successful")
        return True
        
    except Exception as e:
        print(f"❌ Supabase connection failed: {e}")
        return False

def test_groq_connection():
    """Test Groq API connection"""
    print("\n🤖 Testing Groq connection...")
    
    try:
        import groq
        
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            print("❌ Groq API key not configured")
            return False
        
        client = groq.Groq(api_key=api_key)
        
        # Test with a simple completion
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=5
        )
        
        print("✅ Groq connection successful")
        return True
        
    except Exception as e:
        print(f"❌ Groq connection failed: {e}")
        return False

def test_resend_connection():
    """Test Resend API connection"""
    print("\n📧 Testing Resend connection...")
    
    try:
        import resend
        
        api_key = os.getenv("RESEND_API_KEY")
        if not api_key:
            print("❌ Resend API key not configured")
            return False
        
        resend.api_key = api_key
        
        # Test by getting domains (this doesn't send emails)
        domains = resend.Domains.list()
        print("✅ Resend connection successful")
        return True
        
    except Exception as e:
        print(f"❌ Resend connection failed: {e}")
        return False

def test_firecrawl_connection():
    """Test Firecrawl API connection"""
    print("\n🕷️ Testing Firecrawl connection...")
    
    try:
        from firecrawl import FirecrawlApp
        
        api_key = os.getenv("FIRECRAWL_API_KEY")
        if not api_key:
            print("❌ Firecrawl API key not configured")
            return False
        
        firecrawl = FirecrawlApp(api_key=api_key)
        
        # Test with a simple scrape
        result = firecrawl.scrape("https://example.com")
        
        if result.get('success'):
            print("✅ Firecrawl connection successful")
            return True
        else:
            print(f"❌ Firecrawl test failed: {result.get('error')}")
            return False
        
    except Exception as e:
        print(f"❌ Firecrawl connection failed: {e}")
        return False

def main():
    """Main test function"""
    print("🧪 CreatorPulse MVP Test Suite")
    print("=" * 50)
    
    tests = [
        ("Import Test", test_imports),
        ("API Keys Test", test_api_keys),
        ("Supabase Test", test_supabase_connection),
        ("Groq Test", test_groq_connection),
        ("Resend Test", test_resend_connection),
        ("Firecrawl Test", test_firecrawl_connection)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 Running {test_name}...")
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! CreatorPulse is ready to run.")
        print("🚀 Run 'python start.py' to start the application")
    else:
        print("⚠️ Some tests failed. Please check the configuration.")
        print("📖 See README.md for setup instructions")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
