from datetime import datetime, timezone
from uuid import uuid4


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_asset_document(payload: dict) -> dict:
    now = utc_now()
    return {
        "id": str(uuid4()),
        "title": payload["title"],
        "description": payload.get("description", ""),
        "media_type": payload["media_type"],
        "tags": payload.get("tags", []),
        "visibility": payload.get("visibility", "private"),
        "blob_name": None,
        "blob_url": None,
        "content_type": None,
        "created_at": now,
        "updated_at": now,
    }
