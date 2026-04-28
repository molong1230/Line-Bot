#!/usr/bin/env python3
"""Configuration validation script for LINE Chatbot"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

def check_configuration():
    """Check if all required configurations are set"""
    
    print("=" * 60)
    print("LINE Chatbot Configuration Checker")
    print("=" * 60)
    print()
    
    # Load environment variables
    load_dotenv()
    
    issues = []
    warnings = []
    
    # Check .env file exists
    if not Path('.env').exists():
        issues.append("❌ .env file not found. Please copy .env.example to .env")
    else:
        print("✅ .env file found")
    
    # Check LINE credentials
    line_token = os.getenv('LINE_CHANNEL_ACCESS_TOKEN')
    line_secret = os.getenv('LINE_CHANNEL_SECRET')
    
    if not line_token or line_token == 'your_channel_access_token_here':
        issues.append("❌ LINE_CHANNEL_ACCESS_TOKEN not configured")
    else:
        print("✅ LINE_CHANNEL_ACCESS_TOKEN configured")
    
    if not line_secret or line_secret == 'your_channel_secret_here':
        issues.append("❌ LINE_CHANNEL_SECRET not configured")
    else:
        print("✅ LINE_CHANNEL_SECRET configured")
    
    # Check AI API credentials
    gemini_key = os.getenv('GEMINI_API_KEY')
    openai_key = os.getenv('OPENAI_API_KEY')
    
    has_gemini = gemini_key and gemini_key != 'your_gemini_api_key_here'
    has_openai = openai_key and openai_key != 'your_openai_api_key_here'
    
    if has_gemini:
        print("✅ Gemini API Key configured")
    elif has_openai:
        print("✅ OpenAI API Key configured")
    else:
        issues.append("❌ No AI API Key configured (Gemini or OpenAI)")
    
    if has_openai:
        openai_model = os.getenv('OPENAI_MODEL')
        if openai_model:
            print(f"✅ OpenAI Model: {openai_model}")
        else:
            warnings.append("⚠️  OPENAI_MODEL not set, will use default (gpt-3.5-turbo)")
    
    # Check port
    port = os.getenv('PORT', '5001')
    print(f"✅ Server Port: {port}")
    
    # Check if required packages are installed
    print("\nChecking Python dependencies...")
    required_packages = ['flask', 'linebot', 'dotenv', 'requests']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package} installed")
        except ImportError:
            missing_packages.append(package)
            issues.append(f"❌ {package} not installed. Run: pip install -r requirements.txt")
    
    # Check optional AI packages
    try:
        import google.generativeai
        print("✅ google-generativeai installed")
    except ImportError:
        if has_gemini:
            issues.append("❌ google-generativeai not installed (required for Gemini). Run: pip install -r requirements.txt")
        else:
            warnings.append("⚠️  google-generativeai not installed (only needed if using Gemini)")
    
    try:
        import openai
        print("✅ openai installed")
    except ImportError:
        if has_openai:
            issues.append("❌ openai not installed (required for OpenAI). Run: pip install -r requirements.txt")
        else:
            warnings.append("⚠️  openai not installed (only needed if using OpenAI)")
    
    # Check data directory
    print("\nChecking data directory...")
    data_dir = Path('./data')
    if data_dir.exists():
        print("✅ Data directory exists")
    else:
        print("ℹ️  Data directory will be created on first run")
    
    # Print summary
    print("\n" + "=" * 60)
    
    if warnings:
        print("\nWarnings:")
        for warning in warnings:
            print(f"  {warning}")
    
    if issues:
        print("\nIssues found:")
        for issue in issues:
            print(f"  {issue}")
        print("\n" + "=" * 60)
        print("❌ Configuration is incomplete. Please fix the issues above.")
        print("=" * 60)
        return False
    else:
        print("\n✅ Configuration is complete!")
        print("=" * 60)
        print("\nYou can now run: python app.py")
        print("=" * 60)
        return True

if __name__ == '__main__':
    success = check_configuration()
    sys.exit(0 if success else 1)
