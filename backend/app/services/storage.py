import os
from typing import Optional

from app.core.config import settings


def user_storage_prefix(user_id: str, method: str) -> str:
    return f"{user_id}/{method}/"


def make_gcs_uri(path: str) -> str:
    if not settings.gcs_bucket:
        return f"gs://local-bucket/{path}"
    return f"gs://{settings.gcs_bucket}/{path}"


def local_store(base_dir: str, relative_path: str, content: bytes) -> str:
    full_path = os.path.join(base_dir, relative_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "wb") as f:
        f.write(content)
    return full_path
