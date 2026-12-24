from __future__ import annotations

import asyncio

import cv2
import numpy as np

from app.camera.source import CameraSource
from app.core.logging import get_logger

logger = get_logger(__name__)


class FileSource(CameraSource):
    def __init__(self, path: str, loop_video: bool = True) -> None:
        self.path = path
        self.loop_video = loop_video
        self._cap: cv2.VideoCapture | None = None
        self._video_duration_seconds = 0.0
        self._loop_offset_seconds = 0.0
        self._media_time_seconds: float | None = None

    async def connect(self) -> bool:
        loop = asyncio.get_event_loop()
        self._cap = await loop.run_in_executor(None, cv2.VideoCapture, self.path)
        if not self._cap.isOpened():
            logger.error("Cannot open video file: %s", self.path)
            return False
        fps = self._cap.get(cv2.CAP_PROP_FPS)
        frame_count = self._cap.get(cv2.CAP_PROP_FRAME_COUNT)
        if fps > 0 and frame_count > 0:
            self._video_duration_seconds = frame_count / fps
        else:
            logger.warning(
                "Video timing metadata unavailable for %s; violation timers use processing time",
                self.path,
            )
        logger.info("Video file opened: %s", self.path)
        return True

    async def read_frame(self) -> np.ndarray | None:
        if self._cap is None or not self._cap.isOpened():
            return None
        loop = asyncio.get_event_loop()
        ret, frame = await loop.run_in_executor(None, self._cap.read)
        if not ret and self.loop_video:
            self._loop_offset_seconds += self._video_duration_seconds
            await loop.run_in_executor(None, self._cap.set, cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = await loop.run_in_executor(None, self._cap.read)
        if ret:
            if self._video_duration_seconds > 0:
                position = await loop.run_in_executor(
                    None, self._cap.get, cv2.CAP_PROP_POS_MSEC
                )
                self._media_time_seconds = self._loop_offset_seconds + position / 1000
        return frame if ret else None

    async def release(self) -> None:
        if self._cap is not None:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._cap.release)
            self._cap = None

    @property
    def is_open(self) -> bool:
        return self._cap is not None and self._cap.isOpened()

    @property
    def media_time_seconds(self) -> float | None:
        return self._media_time_seconds
