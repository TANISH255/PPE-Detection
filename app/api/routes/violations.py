from __future__ import annotations

import csv
import io
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse

from app.core.config import settings

router = APIRouter(prefix="/violations", tags=["violations"])


def _frame_paths(root: Path) -> list[Path]:
    return sorted(
        (path for path in root.rglob("*.jpg") if path.is_file()),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )


def _camera_id(path: Path) -> int:
    if path.parent.name.startswith("camera_"):
        try:
            return int(path.parent.name.removeprefix("camera_"))
        except ValueError:
            pass
    return 0


@router.get("")
async def list_violation_frames(page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200)):
    root = Path(settings.FRAMES_DIR)
    frames = _frame_paths(root)
    start = (page - 1) * page_size
    items = []

    for path in frames[start:start + page_size]:
        relative = path.relative_to(root).as_posix()
        items.append({
            "camera_id": _camera_id(path),
            "violation_type": "NO-Hardhat",
            "confidence": None,
            "track_id": None,
            "timestamp": datetime.fromtimestamp(path.stat().st_mtime).isoformat(),
            "frame_url": f"/frames/{relative}",
        })

    return {"total": len(frames), "page": page, "page_size": page_size, "items": items}


@router.get("/export")
async def export_violation_frames():
    root = Path(settings.FRAMES_DIR)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["camera_id", "violation_type", "timestamp", "frame_path", "frame_url"])
    for path in _frame_paths(root):
        relative = path.relative_to(root).as_posix()
        writer.writerow([
            _camera_id(path),
            "NO-Hardhat",
            datetime.fromtimestamp(path.stat().st_mtime).isoformat(),
            relative,
            f"/frames/{relative}",
        ])

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=violation_frames.csv"},
    )
