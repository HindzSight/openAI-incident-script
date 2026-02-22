import requests
import time
from datetime import datetime

STATUS_URL = "https://status.openai.com/api/v2/incidents.json"
CHECK_INTERVAL = 60  # seconds

etag = None
last_modified = None
seen_updates = set()


def fetch_incidents():
    global etag, last_modified

    headers = {}
    if etag:
        headers["If-None-Match"] = etag
    if last_modified:
        headers["If-Modified-Since"] = last_modified

    response = requests.get(STATUS_URL, headers=headers)

    if response.status_code == 304:
        return None

    response.raise_for_status()

    etag = response.headers.get("ETag")
    last_modified = response.headers.get("Last-Modified")

    return response.json()


def process_incidents(data):
    for incident in data.get("incidents", []):
        updates = incident.get("incident_updates", [])
        if not updates:
            continue

        latest_update = updates[0]
        update_id = latest_update.get("id")

        if update_id in seen_updates:
            continue

        seen_updates.add(update_id)

        timestamp = latest_update.get("created_at")
        update_status = latest_update.get("status")
        body = latest_update.get("body")
        incident_name = incident.get("name")

        formatted_time = datetime.fromisoformat(
            timestamp.replace("Z", "+00:00")
        ).strftime("%Y-%m-%d %H:%M:%S")

        print(f"[{formatted_time}] Product: {incident_name}")
        print(f"Status: {update_status.upper()}")
        print("-" * 70)


def main():
    print("Monitoring OpenAI Status Page...\n")

    while True:
        try:
            data = fetch_incidents()
            if data:
                process_incidents(data)
        except Exception as e:
            print("Error:", e)

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()