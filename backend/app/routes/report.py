from fastapi import APIRouter, Depends, HTTPException
from typing import Dict
import os
import json

from app.core.security import get_current_user_id

DATA_DIR = "/workspace/data/storage"
REPORTS_DIR = "/workspace/data/reports"

router = APIRouter()


@router.get("/{file_name}")
async def get_report(file_name: str, user_id: str = Depends(get_current_user_id)) -> Dict:
    os.makedirs(REPORTS_DIR, exist_ok=True)
    report_path = os.path.join(REPORTS_DIR, user_id, f"{file_name}.json")
    if not os.path.exists(report_path):
        raise HTTPException(status_code=404, detail="Report not found")
    with open(report_path, "r") as f:
        return json.load(f)
