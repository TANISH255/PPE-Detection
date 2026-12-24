from __future__ import annotations


async def test_list_violation_frames_empty(test_client, tmp_path, monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "FRAMES_DIR", str(tmp_path))
    response = await test_client.get("/api/v1/violations")
    assert response.status_code == 200
    assert response.json()["items"] == []


async def test_list_violation_frames(test_client, tmp_path, monkeypatch):
    from app.core.config import settings

    camera_dir = tmp_path / "camera_3"
    camera_dir.mkdir()
    (camera_dir / "violation_123.jpg").write_bytes(b"image")
    monkeypatch.setattr(settings, "FRAMES_DIR", str(tmp_path))

    response = await test_client.get("/api/v1/violations")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["camera_id"] == 3
    assert data["items"][0]["frame_url"].startswith("/frames/")
