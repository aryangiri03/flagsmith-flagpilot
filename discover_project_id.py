import os
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("FLAGSMITH_MANAGEMENT_API_TOKEN")
base_url = os.getenv("FLAGSMITH_API_URL", "https://api.flagsmith.com/api/v1").rstrip("/")
if not token:
    raise SystemExit("Set FLAGSMITH_MANAGEMENT_API_TOKEN in .env first.")

response = requests.get(
    f"{base_url}/projects/",
    headers={"Authorization": f"Api-Key {token}", "Accept": "application/json"},
    timeout=20,
)
response.raise_for_status()
data = response.json()
projects = data if isinstance(data, list) else data.get("results", [])

for project in projects:
    if str(project.get("name", "")).lower() == "flagpilot":
        print(f"Project name: {project.get('name')}")
        print(f"Project ID: {project.get('id')}")
        break
else:
    print("Project 'flagpilot' was not found in the returned project list.")
    print("Returned projects:")
    for project in projects:
        print(f"- {project.get('name')} (ID: {project.get('id')})")
