import requests
import json

api_key = "AIzaSyCe5F-wV5GzCJshgEOdsNNlh08o34HW7D0"
url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"

print("Fetching available models...")
print(f"URL: {url}\n")

try:
    response = requests.get(url, timeout=10)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        models = data.get('models', [])
        
        print(f"\nFound {len(models)} models total")
        print("\n--- Models that support generateContent ---")
        
        found = False
        for model in models:
            name = model.get('name', '')
            supported = model.get('supportedMethods', [])
            if 'generateContent' in supported:
                print(f"✓ {name}")
                found = True
        
        if not found:
            print("No models found with generateContent support")
            
        print("\n--- All available models for reference ---")
        for model in models:
            print(f"• {model.get('name', 'Unknown')}")
            
    else:
        print(f"Error Response: {response.text}")
        
except requests.exceptions.ConnectionError:
    print("Connection Error: Check your internet connection")
except requests.exceptions.Timeout:
    print("Timeout: The request took too long")
except Exception as e:
    print(f"Unexpected Error: {str(e)}")