from __future__ import annotations

import asyncio

import cv2
import numpy as np
import pytest

from app.camera.file_source import FileSource


class FakeCapture:
    def __init__(self) -> None:
        self.frame_index = 0
        self.last_frame_index = 0

    def isOpened(self) -> bool:
        return True

    def get(self, prop: int) -> float:
        if prop == cv2.CAP_PROP_FPS:
            return 30.0
        if prop == cv2.CAP_PROP_FRAME_COUNT:
            return 3.0
        if prop == cv2.CAP_PROP_POS_MSEC:
            return self.last_frame_index * 1000 / 30
        return 0.0

    def read(self) -> tuple[bool, np.ndarray | None]:
        if self.frame_index == 3:
            return False, None
        self.last_frame_index = self.frame_index
        self.frame_index += 1
        return True, np.zeros((1, 1, 3), dtype=np.uint8)

    def set(self, prop: int, value: float) -> bool:
        if prop == cv2.CAP_PROP_POS_FRAMES:
            self.frame_index = int(value)
        return True

    def release(self) -> None:
        pass


def test_media_time_remains_monotonic_when_video_loops(monkeypatch):
    capture = FakeCapture()
    monkeypatch.setattr("app.camera.file_source.cv2.VideoCapture", lambda _: capture)

    async def read_four_frames() -> list[float | None]:
        source = FileSource("sample.mp4")
        assert await source.connect()
        times = []
        for _ in range(4):
            assert await source.read_frame() is not None
            times.append(source.media_time_seconds)
        await source.release()
        return times

    times = asyncio.run(read_four_frames())

    assert times == pytest.approx([0.0, 1 / 30, 2 / 30, 0.1])
