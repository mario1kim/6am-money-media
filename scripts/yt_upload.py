"""Upload one Short to the 6AM MONEY YouTube channel via the YouTube Data API.

Env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (OAuth of the 6AM MONEY Google account),
VIDEO, TITLE, DESCRIPTION, TAGS (comma separated), PRIVACY.
Stops if the token's channel is not the 6AM MONEY channel.
"""
import os
import sys

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

EXPECTED_CHANNEL = "UCd_wFYSGwpWGo_owQabyD6Q"  # @6am.money26

creds = Credentials(
    None,
    refresh_token=os.environ["YT_REFRESH_TOKEN"],
    client_id=os.environ["YT_CLIENT_ID"],
    client_secret=os.environ["YT_CLIENT_SECRET"],
    token_uri="https://oauth2.googleapis.com/token",
)
yt = build("youtube", "v3", credentials=creds)

mine = yt.channels().list(part="id", mine=True).execute().get("items", [])
if not mine or mine[0]["id"] != EXPECTED_CHANNEL:
    sys.exit(f"Wrong channel {[c['id'] for c in mine]}, expected {EXPECTED_CHANNEL}")

body = {
    "snippet": {
        "title": os.environ["TITLE"][:100],
        "description": os.environ.get("DESCRIPTION", ""),
        "tags": [t.strip() for t in os.environ.get("TAGS", "").split(",") if t.strip()],
        "categoryId": "25",
        "defaultLanguage": "ko",
    },
    "status": {
        "privacyStatus": os.environ.get("PRIVACY") or "public",
        "selfDeclaredMadeForKids": False,
    },
}
req = yt.videos().insert(
    part="snippet,status",
    body=body,
    media_body=MediaFileUpload(os.environ["VIDEO"], chunksize=-1, resumable=True),
)
resp = None
while resp is None:
    _, resp = req.next_chunk()
print(f"Uploaded: https://youtube.com/shorts/{resp['id']}")
