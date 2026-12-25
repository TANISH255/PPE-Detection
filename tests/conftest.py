from __future__ import annotations

import pytest
from httpx import ASGITransport, AsyncClient


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def test_client(tmp_path, monkeypatch):
    from app.main import create_app
    from app.camera.manager import CameraManager
    from app.core.config import settings
    from unittest.mock import AsyncMock, MagicMock

    monkeypatch.setattr(settings, "CAMERA_DB_PATH", str(tmp_path / "cameras.sqlite3"))
    app = create_app()

    # Mock detector and camera manager so tests don't need the model file or webcam
    mock_detector = MagicMock()
    mock_detector.detect.return_value = []

    mock_manager = CameraManager(mock_detector)
    mock_manager.start_camera = AsyncMock(return_value=True)
    mock_manager.stop_camera = AsyncMock(return_value=True)
    mock_manager.get_latest_frame = MagicMock(return_value=None)

    app.state.detector = mock_detector
    app.state.camera_manager = mock_manager

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client
