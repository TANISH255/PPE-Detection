from __future__ import annotations

from unittest.mock import MagicMock

from app.camera.manager import CameraManager
from app.core.config import settings


def test_camera_config_survives_manager_restart(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "CAMERA_DB_PATH", str(tmp_path / "cameras.sqlite3"))

    first_manager = CameraManager(MagicMock())
    created = first_manager.create_camera(
        "Site entrance",
        "rtsp",
        "rtsp://camera.example/stream",
    )

    second_manager = CameraManager(MagicMock())
    restored = second_manager.get_camera(created.id)

    assert restored is not None
    assert restored.name == "Site entrance"
    assert restored.source_type == "rtsp"
    assert restored.source_uri == "rtsp://camera.example/stream"
    assert restored.is_active is False

    second_manager.update_camera(
        created.id,
        name="Updated entrance",
        source_uri="rtsp://camera.example/updated",
    )
    third_manager = CameraManager(MagicMock())
    updated = third_manager.get_camera(created.id)

    assert updated is not None
    assert updated.name == "Updated entrance"
    assert updated.source_uri == "rtsp://camera.example/updated"
    assert third_manager.remove_camera(created.id)
    assert CameraManager(MagicMock()).list_cameras() == []
