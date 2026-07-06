#!/usr/bin/env python3
"""
Quick test script to verify GOOGLE_API_KEY is working.
Run this before starting the full application.
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parent))

# Load environment variables
load_dotenv("backend/.env")

def test_api_key():
    print("=" * 50)
    print("  GOOGLE API KEY TEST")
    print("=" * 50)
    print()
    
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        print("❌ ERROR: GOOGLE_API_KEY not found in backend/.env")
        print()
        print("Please:")
        print("1. Edit backend/.env")
        print("2. Add your API key from https://aistudio.google.com/apikey")
        return False
    
    if api_key == "your_gemini_api_key_here":
        print("❌ ERROR: GOOGLE_API_KEY still has default value")
        print()
        print("Please replace 'your_gemini_api_key_here' with your actual key")
        return False
    
    if not api_key.startswith("AIzaSy"):
        print("⚠️  WARNING: API key doesn't look like a valid Gemini key")
        print(f"   Current value starts with: {api_key[:10]}...")
        print("   Gemini keys usually start with 'AIzaSy'")
        print()
    
    print(f"✅ API Key found: {api_key[:15]}...{api_key[-5:]}")
    print()
    
    # Try to import google.generativeai
    try:
        import google.generativeai as genai
        from backend.config import GEMINI_FLASH_MODEL
        print("✅ google-generativeai package installed")
    except ImportError:
        print("❌ google-generativeai package not installed")
        print("   Run: pip install google-generativeai")
        return False
    
    # Try to configure and make a simple call
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(GEMINI_FLASH_MODEL)
        
        print("🧪 Testing API connection...")
        response = model.generate_content("Say 'Hello VibeStudio' in one short sentence.")
        
        print("✅ API connection successful!")
        print(f"   Response: {response.text[:100]}")
        print()
        print("=" * 50)
        print("  ALL TESTS PASSED! Ready to start.")
        print("=" * 50)
        return True
        
    except Exception as e:
        print(f"❌ API test failed: {e}")
        print()
        print("This could mean:")
        print("1. Invalid API key")
        print("2. API quota exceeded")
        print("3. Network connection issue")
        return False

if __name__ == "__main__":
    success = test_api_key()
    exit(0 if success else 1)
