# Construction PPE Detection

Dashboard and API for monitoring construction-site PPE using YOLO and camera streams.

## Run locally

Requires Python 3.11 or newer. From the project directory:

Copy the environment template once if you do not already have a `.env`:

```bash
cp .env.example .env
```

Then install and start the app:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements/dev.txt
uvicorn app.main:app --reload
```

Open <http://localhost:8000>.

The PPE model defaults to `Model/ppe.pt`. Make sure that file is present, or set
`MODEL_PATH` in `.env` to its location.

## Run with Docker

After creating `.env` as above, run:

```bash
docker compose up --build -d
docker compose logs -f app
```

Open <http://localhost:8000>. Stop the app with:

```bash
docker compose down
```

Do not use `docker compose down -v` if you want to keep saved cameras and
violation frames; `-v` removes the Docker volumes.

## Configure `.env`

`.env` contains runtime settings. `.env.example` is the template:

- `MODEL_PATH`, `DETECTION_CONFIDENCE`: PPE model file and detection threshold.
- `ENABLE_POSE`, `POSE_MODEL_PATH`, `POSE_CONFIDENCE`: optional pose model.
- `ENABLE_TRACKING` and `TRACK_*`: worker tracking settings.
- `VIOLATION_PERSIST_SECONDS`: how long a PPE violation must persist before
  triggering.
- `ALERT_COOLDOWN_SECONDS`: minimum time between repeated alerts.
- `CAMERA_DB_PATH`: saved camera definitions database.
- `FRAMES_DIR`: location for saved violation photos.
- `WEBHOOK_URL` / `SLACK_WEBHOOK_URL`: optional webhook alerts.
- `APP_ENV`, `LOG_LEVEL`, `HOST`, `PORT`: server settings.

Keep secrets and real `.env` values private; `.env` is ignored by Git.

## Add a camera

In the dashboard, choose the camera type, enter a name and source, then click
**Add camera** and **Start**.

- **Webcam:** source `0` means the server's default webcam.
- **CCTV:** choose **RTSP** and enter its RTSP stream URL. The server must be
  able to reach the camera over the network.
- **Video file:** enter a file path accessible to the server.

Camera definitions are saved in SQLite at `data/cameras.sqlite3` when run
locally. Docker saves them in the `camera_data` volume. Saved cameras remain
listed after a restart, but you must click **Start** again to resume processing.

Violation photos are saved under `violation_frames/camera_<id>/`. Docker keeps
them in the `violation_frames` volume.

## Tests

```bash
pytest -q
```
