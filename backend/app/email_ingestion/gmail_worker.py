import base64
import os
from typing import List

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.oauth2.credentials import Credentials


SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


def list_attachments(creds: Credentials, user: str = "me") -> List[bytes]:
    try:
        service = build("gmail", "v1", credentials=creds)
        results = service.users().messages().list(userId=user, q="has:attachment").execute()
        messages = results.get("messages", [])
        files: List[bytes] = []
        for m in messages:
            msg = service.users().messages().get(userId=user, id=m["id"]).execute()
            for part in msg.get("payload", {}).get("parts", []):
                if part.get("filename") and part.get("body", {}).get("attachmentId"):
                    att_id = part["body"]["attachmentId"]
                    att = service.users().messages().attachments().get(userId=user, messageId=m["id"], id=att_id).execute()
                    data = base64.urlsafe_b64decode(att["data"].encode("UTF-8"))
                    files.append(data)
        return files
    except HttpError as error:
        raise RuntimeError(f"Gmail API error: {error}")
