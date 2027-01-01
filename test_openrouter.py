import os
import requests
from dotenv import load_dotenv


load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")

print("API key loaded:", bool(api_key))

response = requests.post(
    "https://openrouter.ai/api/v1/chat/completions",

    headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    },

    json={
        "model": "openrouter/free",

        "messages": [
            {
                "role": "user",
                "content": "Say hello"
            }
        ],

        "temperature": 0
    }
)

print("\nStatus code:", response.status_code)

print("\nResponse:")
print(response.text)

print("\nRate limit headers:")

for key, value in response.headers.items():
    if "rate" in key.lower() or key.lower() == "retry-after":
        print(key, ":", value)