import google.generativeai as genai

api_key = "AIzaSyBLChJgAuB6gyVUKzd9O8bY512W04o2NQE"
genai.configure(api_key=api_key)

try:
    models = list(genai.list_models())
    print(f"✓ API key is valid! Found {len(models)} models")
    print("\nAvailable models:")
    for m in models[:5]:
        print(f"  - {m.name}")
except Exception as e:
    print(f"✗ API key error: {e}")
    print("\nPlease get a new API key from: https://aistudio.google.com/app/apikey")
