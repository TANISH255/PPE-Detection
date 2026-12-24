from __future__ import annotations


async def test_add_camera_and_list_it(test_client):
    response = await test_client.post(
        "/api/v1/cameras",
        json={"name": "Test webcam", "source_type": "webcam", "source_uri": "0"},
    )

    assert response.status_code == 201
    created_camera = response.json()
    assert created_camera["name"] == "Test webcam"
    assert created_camera["source_uri"] == "0"

    list_response = await test_client.get("/api/v1/cameras")
    assert list_response.status_code == 200
    assert list_response.json() == [created_camera]
