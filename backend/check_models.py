import google.generativeai as genai
import os

# ------------------------------------------------
# PASTE YOUR API KEY DIRECTLY HERE FOR THE TEST
API_KEY = "AIzaSyDsRNbrI6gPTqbhMOOC4zWn-0dJc0HQ-YY" 
# ------------------------------------------------

genai.configure(api_key=API_KEY)

print("Checking available models for your API key...")
try:
    models = list(genai.list_models())
    found_any = False
    for m in models:
        if 'generateContent' in m.supported_generation_methods:
            print(f"✅ AVAILABLE: {m.name}")
            found_any = True
    
    if not found_any:
        print("❌ No chat models found. You might need to enable the 'Generative Language API' in Google Cloud Console.")

except Exception as e:
    print(f"❌ ERROR: {e}")