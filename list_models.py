import os
import requests
from dotenv import load_dotenv

load_dotenv()

response = requests.get(
    f"{os.getenv('LLM_BASE_URL')}/models",
    headers={"Authorization": f"Bearer {os.getenv('LLM_API_KEY')}"},
    timeout=30,
)

print("Status:", response.status_code)
for model in response.json().get("data", []):
    print(model["id"])