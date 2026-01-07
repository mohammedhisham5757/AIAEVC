"""
Google GenAI Package - Model List Checker
This script shows all available models with the NEW google.genai package
"""

import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Get API key
API_KEY = os.getenv('GOOGLE_API_KEY')

print("=" * 80)
print("🔍 GOOGLE GENAI PACKAGE - AVAILABLE MODELS")
print("=" * 80)

if not API_KEY:
    print("❌ ERROR: No API key found in .env file")
    exit()

print(f"\n✅ API Key found: {API_KEY[:20]}...{API_KEY[-4:]}")

# Create client
client = genai.Client(api_key=API_KEY)

print("\n" + "=" * 80)
print("📋 LISTING ALL AVAILABLE MODELS...")
print("=" * 80)

try:
    # List all models
    models = client.models.list()
    
    print("\n✅ Successfully connected to API!\n")
    
    text_generation_models = []
    
    for model in models:
        print(f"\n📦 Model: {model.name}")
        print(f"   Display Name: {model.display_name}")
        print(f"   Description: {model.description}")
        
        # Check supported methods
        if hasattr(model, 'supported_generation_methods'):
            print(f"   Supported Methods: {', '.join(model.supported_generation_methods)}")
            
            if 'generateContent' in model.supported_generation_methods:
                text_generation_models.append(model.name)
        
        print(f"   Input Token Limit: {getattr(model, 'input_token_limit', 'N/A')}")
        print(f"   Output Token Limit: {getattr(model, 'output_token_limit', 'N/A')}")
    
    print("\n" + "=" * 80)
    print("🎯 MODELS THAT SUPPORT TEXT GENERATION (generateContent):")
    print("=" * 80)
    
    if text_generation_models:
        for model_name in text_generation_models:
            print(f"  ✅ {model_name}")
    else:
        print("  ⚠️ No text generation models found")
    
    print("\n" + "=" * 80)
    print("💡 RECOMMENDED MODELS FOR YOUR CHATBOT:")
    print("=" * 80)
    
    # Check which models are available and recommend
    recommendations = {
        'gemini-2.0-flash-exp': '⚡ Fastest (experimental, limited quota)',
        'gemini-1.5-flash': '⚡ Fast & Good quota (recommended)',
        'gemini-1.5-flash-latest': '⚡ Fast & Latest version',
        'gemini-1.5-pro': '🎯 Best quality (slower, limited quota)',
        'gemini-1.5-pro-latest': '🎯 Best quality & Latest',
        'gemini-pro': '📦 Stable & Old (fallback)',
    }
    
    print()
    for model_name, description in recommendations.items():
        if any(model_name in m for m in text_generation_models):
            print(f"  ✅ {model_name} - {description}")
        else:
            print(f"  ❌ {model_name} - Not available")
    
    print("\n" + "=" * 80)
    print("📝 HOW TO USE IN YOUR CODE:")
    print("=" * 80)
    print("""
from google import genai

client = genai.Client(api_key=YOUR_API_KEY)

response = client.models.generate_content(
    model='MODEL_NAME_HERE',  # Use one from the list above
    contents='Your prompt here'
)

print(response.text)
    """)
    
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
    print("\n💡 Possible reasons:")
    print("   1. Invalid API key")
    print("   2. API not enabled")
    print("   3. Network/firewall issue")
    print("   4. Package compatibility issue")
    print("\nTry regenerating your API key at: https://aistudio.google.com/app/apikey")

print("=" * 80)