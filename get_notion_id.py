
import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("NOTION_TOKEN")

if not token:
    print("ERROR: .env 尚未設定 NOTION_TOKEN")
    raise SystemExit(1)

database_id = "42a5bb0cb1178031bec0e462b1fd540e"

headers = {
    "Authorization": f"Bearer {token}",
    "Notion-Version": "2025-09-03"
}

url = f"https://api.notion.com/v1/databases/{database_id}"

response = requests.get(
    url, headers=headers, timeout=15
)

print("HTTP Status:", response.status_code)

if response.status_code == 200:
    data = response.json()

    for source in data.get("data_sources", []):
        print("Name:", source["name"])
        print("Data Source ID:", source["id"])
else:
    print(response.text)
