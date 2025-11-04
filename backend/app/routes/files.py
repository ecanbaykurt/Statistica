from fastapi import APIRouter, Depends
from typing import List, Dict
import os
import json

from app.core.security import get_current_user_id

DATA_DIR = "/workspace/data/storage"
REPORTS_DIR = "/workspace/data/reports"

router = APIRouter()


@router.get("")
async def list_files(user_id: str = Depends(get_current_user_id)) -> List[Dict]:
    base = os.path.join(DATA_DIR, user_id)
    results: List[Dict] = []
    for method in ("web_upload", "email_upload"):
        dir_path = os.path.join(base, method)
        if not os.path.exists(dir_path):
            continue
        for root, _, files in os.walk(dir_path):
            for f in files:
                rel = os.path.relpath(os.path.join(root, f), DATA_DIR)
                # Try to load meta
                meta_path = os.path.join(base, "_meta", f"{f}.json")
                meta = None
                if os.path.exists(meta_path):
                    try:
                        with open(meta_path, "r") as mf:
                            meta = json.load(mf)
                    except Exception:
                        meta = None

                report_path = os.path.join(REPORTS_DIR, user_id, f"{f}.json")
                has_report = os.path.exists(report_path)

                results.append({
                    "file_name": f,
                    "path": os.path.join(root, f),
                    "gcs_uri": f"gs://local-bucket/{rel}",
                    "upload_method": method,
                    "metadata": meta,
                    "report_available": has_report,
                })
    return results
