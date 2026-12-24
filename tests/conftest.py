from __future__ import annotations

import pytest
from httpx import ASGITransport, AsyncClient


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def test_client():
    from app.main import create_app
    from unittest.mock import AsyncMock, MagicMock

    app = create_app()

    # Mock detector and camera manager so tests don't need the model file or webcam
    mock_detector = MagicMock()
    mock_detector.detect.return_value = []

    mock_manager = MagicMock()
    mock_manager.is_running.return_value = False
    mock_manager.start.return_value = None
    mock_manager.stop = AsyncMock()
    mock_manager.start_camera = AsyncMock(return_value=True)
    mock_manager.stop_camera = AsyncMock(return_value=True)
    mock_manager.get_latest_frame.return_value = None
    mock_manager._entries = {}

    app.state.detector = mock_detector
    app.state.camera_manager = mock_manager

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client
