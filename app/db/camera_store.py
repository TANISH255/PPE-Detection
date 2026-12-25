from __future__ import annotations

import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class StoredCamera:
    id: int
    name: str
    source_type: str
    source_uri: str
    created_at: datetime


class CameraStore:
    def __init__(self, db_path: str) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.db_path)) as connection:
            with connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS cameras (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        source_type TEXT NOT NULL,
                        source_uri TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )
                    """
                )
        self.db_path.chmod(0o600)

    def list_cameras(self) -> list[StoredCamera]:
        with closing(sqlite3.connect(self.db_path)) as connection:
            rows = connection.execute(
                """
                SELECT id, name, source_type, source_uri, created_at
                FROM cameras
                ORDER BY id
                """
            ).fetchall()
        return [
            StoredCamera(
                id=row[0],
                name=row[1],
                source_type=row[2],
                source_uri=row[3],
                created_at=datetime.fromisoformat(row[4]),
            )
            for row in rows
        ]

    def add_camera(
        self,
        name: str,
        source_type: str,
        source_uri: str,
        created_at: datetime,
    ) -> int:
        with closing(sqlite3.connect(self.db_path)) as connection:
            with connection:
                cursor = connection.execute(
                    """
                    INSERT INTO cameras (name, source_type, source_uri, created_at)
                    VALUES (?, ?, ?, ?)
                    """,
                    (name, source_type, source_uri, created_at.isoformat()),
                )
        if cursor.lastrowid is None:
            raise RuntimeError("SQLite did not return an ID for the saved camera")
        return cursor.lastrowid

    def update_camera(self, camera_id: int, name: str, source_uri: str) -> bool:
        with closing(sqlite3.connect(self.db_path)) as connection:
            with connection:
                cursor = connection.execute(
                    "UPDATE cameras SET name = ?, source_uri = ? WHERE id = ?",
                    (name, source_uri, camera_id),
                )
        return cursor.rowcount == 1

    def remove_camera(self, camera_id: int) -> bool:
        with closing(sqlite3.connect(self.db_path)) as connection:
            with connection:
                cursor = connection.execute(
                    "DELETE FROM cameras WHERE id = ?",
                    (camera_id,),
                )
        return cursor.rowcount == 1
