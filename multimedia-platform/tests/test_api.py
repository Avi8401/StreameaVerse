import io
import os
import sys

sys.path.append(os.path.abspath("backend"))

from app import create_app


def build_client():
    os.environ["USE_IN_MEMORY_SERVICES"] = "true"
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_health_endpoint():
    client = build_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["data"]["status"] == "ok"


def test_asset_crud_and_upload_flow():
    client = build_client()

    create_response = client.post("/api/assets", json={
        "title": "Demo Image",
        "media_type": "image",
        "description": "Assignment smoke test",
        "tags": ["azure", "cloud"],
        "visibility": "public",
    })
    assert create_response.status_code == 201
    asset = create_response.get_json()["data"]

    upload_response = client.post(
        f"/api/assets/{asset['id']}/upload",
        data={"file": (io.BytesIO(b"fake-bytes"), "demo.png")},
        content_type="multipart/form-data",
    )
    assert upload_response.status_code == 200
    uploaded = upload_response.get_json()["data"]
    assert uploaded["blob_url"]

    list_response = client.get("/api/assets")
    assert list_response.status_code == 200
    assert len(list_response.get_json()["data"]) == 1

    patch_response = client.patch(f"/api/assets/{asset['id']}", json={"title": "Updated Demo"})
    assert patch_response.status_code == 200
    assert patch_response.get_json()["data"]["title"] == "Updated Demo"

    delete_response = client.delete(f"/api/assets/{asset['id']}")
    assert delete_response.status_code == 204
