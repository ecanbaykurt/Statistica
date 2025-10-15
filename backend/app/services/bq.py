from typing import Dict, Any
from app.core.config import settings


def record_file_metadata(meta: Dict[str, Any]) -> None:
    # Placeholder: implement BigQuery insertion using google-cloud-bigquery
    # For prototype, this is a no-op.
    _ = settings.bigquery_dataset
    return None
