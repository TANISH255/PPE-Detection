from __future__ import annotations

from fastapi import Request

from app.camera.manager import CameraManager
from app.core.detector import PPEDetector


def get_detector(request: Request) -> PPEDetector:
    return request.app.state.detector


def get_camera_manager(request: Request) -> CameraManager:
    return request.app.state.camera_manager
