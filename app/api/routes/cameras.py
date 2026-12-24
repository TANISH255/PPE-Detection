from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from app.api.deps import get_camera_manager
from app.camera.manager import CameraManager
from app.schemas.camera import CameraCreate, CameraResponse, CameraUpdate

router = APIRouter(prefix="/cameras", tags=["cameras"])


def _to_response(manager: CameraManager, camera) -> CameraResponse:
    return CameraResponse(
        id=camera.id,
        name=camera.name,
        source_type=camera.source_type,
        source_uri=camera.source_uri,
        is_active=camera.is_active,
        created_at=camera.created_at,
        is_running=manager.is_running(camera.id),
    )


@router.get("", response_model=list[CameraResponse])
async def list_cameras(request: Request):
    manager = get_camera_manager(request)
    return [_to_response(manager, camera) for camera in manager.list_cameras()]


@router.post("", response_model=CameraResponse, status_code=201)
async def create_camera(body: CameraCreate, request: Request):
    manager = get_camera_manager(request)
    camera = manager.create_camera(body.name, body.source_type, body.source_uri)
    return _to_response(manager, camera)


@router.get("/{camera_id}", response_model=CameraResponse)
async def get_camera(camera_id: int, request: Request):
    manager = get_camera_manager(request)
    camera = manager.get_camera(camera_id)
    if camera is None:
        raise HTTPException(status_code=404, detail="Camera not found")
    return _to_response(manager, camera)


@router.put("/{camera_id}", response_model=CameraResponse)
async def update_camera(camera_id: int, body: CameraUpdate, request: Request):
    manager = get_camera_manager(request)
    camera = manager.update_camera(camera_id, body.name, body.source_uri)
    if camera is None:
        raise HTTPException(status_code=404, detail="Camera not found")
    return _to_response(manager, camera)


@router.delete("/{camera_id}", status_code=204)
async def delete_camera(camera_id: int, request: Request):
    manager = get_camera_manager(request)
    camera = manager.get_camera(camera_id)
    if camera is None:
        raise HTTPException(status_code=404, detail="Camera not found")
    await manager.stop_camera(camera_id)
    manager.remove_camera(camera_id)


@router.post("/{camera_id}/start")
async def start_camera(camera_id: int, request: Request):
    manager = get_camera_manager(request)
    camera = manager.get_camera(camera_id)
    if camera is None:
        raise HTTPException(status_code=404, detail="Camera not found")
    ok = await manager.start_camera(camera_id, camera.source_type, camera.source_uri)
    if not ok:
        raise HTTPException(status_code=400, detail="Failed to start camera (check source URI)")
    camera.is_active = True
    return {"status": "started", "camera_id": camera_id}


@router.post("/{camera_id}/stop")
async def stop_camera(camera_id: int, request: Request):
    manager = get_camera_manager(request)
    camera = manager.get_camera(camera_id)
    if camera is None:
        raise HTTPException(status_code=404, detail="Camera not found")
    await manager.stop_camera(camera_id)
    camera.is_active = False
    return {"status": "stopped", "camera_id": camera_id}
