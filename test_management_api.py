import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("FLAGSMITH_MANAGEMENT_API_TOKEN")
project_id = os.getenv("FLAGSMITH_PROJECT_ID")
base_url = os.getenv("FLAGSMITH_API_URL", "https://api.flagsmith.com/api/v1").rstrip("/")

if not token:
    raise SystemExit("Missing FLAGSMITH_MANAGEMENT_API_TOKEN in .env")
if not project_id:
    raise SystemExit("Missing FLAGSMITH_PROJECT_ID in .env")

headers = {"Authorization": f"Api-Key {token}", "Accept": "application/json"}

response = requests.get(f"{base_url}/projects/{project_id}/features/",
                        headers=headers, timeout=20)
print("HTTP status:", response.status_code)
if response.ok:
    print("Management API authentication and project access: OK")
    print("Feature flags returned:", len(response.json()) if isinstance(response.json(), list) else "response received")
else:
    print("Request failed:", response.text[:1000])
    response.raise_for_status()
