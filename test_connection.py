import os
import requests
from dotenv import load_dotenv

load_dotenv()  

base_url = os.getenv("LLM_BASE_URL")
api_key = os.getenv("LLM_API_KEY")
model = os.getenv("LLM_MODEL")

messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Say hello in one short sentence."},
]

response = requests.post(
    f"{base_url}/chat/completions",
    headers={"Authorization": f"Bearer {api_key}"},
    json={"model": model, "messages": messages, "temperature": 0.7, "max_tokens": 500},
    timeout=60,
)

print("Status:", response.status_code)
if response.status_code == 200:
    print(response.json()["choices"][0]["message"]["content"])
else:
    print(response.text)