from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, BackgroundTasks
from typing import Dict
import os
import json
from datetime import datetime, timezone

from app.core.security import get_current_user_id
from app.services.storage import user_storage_prefix, make_gcs_uri, local_store
from app.services.bq import record_file_metadata
from app.processing.ingest import load_spreadsheet
from app.processing.comparer import compare_student_with_lecture

DATA_DIR = "/workspace/data/storage"
REPORTS_DIR = "/workspace/data/reports"
LECTURE_DIR = "/workspace/lecture_materials"

router = APIRouter()


@router.post("")
async def upload_file(
    upload_method: str = "web_upload",
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None,
    user_id: str = Depends(get_current_user_id),
) -> Dict:
    if upload_method not in ("web_upload", "email_upload"):
        raise HTTPException(status_code=400, detail="Invalid upload_method")

    filename = file.filename or "uploaded_file"
    rel_path = os.path.join(user_storage_prefix(user_id, upload_method), filename)

    bytes_data = await file.read()

    # Save locally for prototype; production would upload to GCS
    local_path = local_store(DATA_DIR, rel_path, bytes_data)

    gcs_uri = make_gcs_uri(rel_path)

    # Record metadata (local JSON + optional BigQuery)
    os.makedirs(os.path.join(DATA_DIR, user_id, "_meta"), exist_ok=True)
    meta = {
        "file_name": filename,
        "uploaded_at": datetime.now(timezone.utc).isoformat(),
        "upload_method": upload_method,
        "user_id": user_id,
        "local_path": local_path,
        "gcs_uri": gcs_uri,
    }
    try:
        record_file_metadata(meta)
    except Exception:
        pass
    meta_path = os.path.join(DATA_DIR, user_id, "_meta", f"{filename}.json")
    with open(meta_path, "w") as mf:
        json.dump(meta, mf)

    # Background comparison job
    def _generate_report() -> None:
        os.makedirs(os.path.join(REPORTS_DIR, user_id), exist_ok=True)
        report_out = os.path.join(REPORTS_DIR, user_id, f"{filename}.json")
        try:
            # Naive: if spreadsheet, compare to first lecture spreadsheet if exists
            try:
                student_df = load_spreadsheet(local_path)
            except Exception:
                # Non-spreadsheet (PDF), skip quantitative compare for now
                with open(report_out, "w") as rf:
                    json.dump({"summary": "Non-tabular document; detailed PDF analysis pending."}, rf)
                return

            # Find a lecture reference file
            lecture_ref = None
            for root, _, files in os.walk(LECTURE_DIR):
                for f in files:
                    if f.endswith((".xlsx", ".xls", ".csv")):
                        lecture_ref = os.path.join(root, f)
                        break
                if lecture_ref:
                    break

            if lecture_ref:
                lecture_df = load_spreadsheet(lecture_ref)
                report = compare_student_with_lecture(student_df, lecture_df)
                report["lecture_reference"] = lecture_ref
            else:
                report = {"summary": "No lecture spreadsheet found for comparison."}

            with open(report_out, "w") as rf:
                json.dump(report, rf)
        except Exception as e:
            with open(report_out, "w") as rf:
                json.dump({"error": str(e)}, rf)

    if background_tasks is not None:
        background_tasks.add_task(_generate_report)

    return {
        **meta,
        "message": "File received; processing will start asynchronously.",
    }
