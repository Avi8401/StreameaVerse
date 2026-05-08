from datetime import datetime, timezone

from flask import Blueprint, current_app, jsonify, request

from .models import new_asset_document

health_bp = Blueprint("health", __name__)
assets_bp = Blueprint("assets", __name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _error(status: int, code: str, message: str):
    return jsonify({"data": None, "error": {"code": code, "message": message}}), status


def _success(payload, status: int = 200):
    return jsonify({"data": payload, "error": None}), status


def _repo():
    return current_app.extensions["metadata_repository"]


def _storage():
    return current_app.extensions["blob_storage"]


def _validate_create_payload(payload: dict) -> str | None:
    required = ["title", "media_type"]
    missing = [field for field in required if not payload.get(field)]
    if missing:
        return f"Missing required fields: {', '.join(missing)}."
    if payload["media_type"] not in {"image", "video", "audio"}:
        return "media_type must be image, video, or audio."
    return None


@health_bp.get("/health")
def health():
    return _success({"status": "ok"})


@assets_bp.get("")
def list_assets():
    return _success(_repo().list_assets())


@assets_bp.post("")
def create_asset():
    payload = request.get_json(silent=True) or {}
    error = _validate_create_payload(payload)
    if error:
        return _error(400, "BAD_REQUEST", error)

    asset = new_asset_document(payload)
    _repo().create_asset(asset)
    return _success(asset, 201)


@assets_bp.get("/<asset_id>")
def get_asset(asset_id: str):
    asset = _repo().get_asset(asset_id)
    if not asset:
        return _error(404, "NOT_FOUND", "Asset not found.")
    return _success(asset)


@assets_bp.patch("/<asset_id>")
def update_asset(asset_id: str):
    payload = request.get_json(silent=True) or {}
    allowed = {"title", "description", "tags", "visibility"}
    fields = {key: value for key, value in payload.items() if key in allowed}
    if not fields:
        return _error(400, "BAD_REQUEST", "No supported fields supplied for update.")
    fields["updated_at"] = _now()

    asset = _repo().update_asset(asset_id, fields)
    if not asset:
        return _error(404, "NOT_FOUND", "Asset not found.")
    return _success(asset)


@assets_bp.post("/<asset_id>/upload")
def upload_asset(asset_id: str):
    asset = _repo().get_asset(asset_id)
    if not asset:
        return _error(404, "NOT_FOUND", "Asset not found.")

    media_file = request.files.get("file")
    if media_file is None or not media_file.filename:
        return _error(400, "BAD_REQUEST", "File is required.")

    blob_info = _storage().upload_asset(
        asset_id=asset_id,
        file_name=media_file.filename,
        content=media_file.read(),
        content_type=media_file.mimetype or "application/octet-stream",
    )
    blob_info["updated_at"] = _now()
    updated_asset = _repo().update_asset(asset_id, blob_info)
    return _success(updated_asset)


@assets_bp.delete("/<asset_id>")
def delete_asset(asset_id: str):
    asset = _repo().delete_asset(asset_id)
    if not asset:
        return _error(404, "NOT_FOUND", "Asset not found.")
    _storage().delete_asset(asset.get("blob_name"))
    return ("", 204)
