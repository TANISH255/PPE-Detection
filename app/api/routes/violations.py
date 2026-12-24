from __future__ import annotations

from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Query

from app.core.config import settings

router = APIRouter(prefix="/violations", tags=["violations"])


@router.get("")
async def list_violation_frames(page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200)):
    root = Path(settings.FRAMES_DIR)
    frames = sorted(
        (path for path in root.rglob("*.jpg") if path.is_file()),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    start = (page - 1) * page_size
    items = []

    for path in frames[start:start + page_size]:
        relative = path.relative_to(root).as_posix()
        camera_id = 0
        if len(path.parts) >= 2 and path.parent.name.startswith("camera_"):
            try:
                camera_id = int(path.parent.name.removeprefix("camera_"))
            except ValueError:
                pass
        items.append({
            "camera_id": camera_id,
            "violation_type": "NO-Hardhat",
            "confidence": None,
            "track_id": None,
            "timestamp": datetime.fromtimestamp(path.stat().st_mtime).isoformat(),
            "frame_url": f"/frames/{relative}",
        })

    return {"total": len(frames), "page": page, "page_size": page_size, "items": items}
