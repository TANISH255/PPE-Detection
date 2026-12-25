/* PPE Detection Dashboard */
'use strict';

const API = '/api/v1';
let selectedCameraId = null;
let ws = null;

async function apiRequest(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || `Request failed (${response.status})`);
  }
  return response;
}

function showCameraMessage(message, isError = false) {
  const status = document.getElementById('camera-message');
  status.textContent = message;
  status.className = `col-12 small ${isError ? 'text-danger' : 'text-success'}`;
}

// ── Health polling ───────────────────────────────────────────────────────────
async function pollHealth() {
  try {
    const r = await fetch(`${API}/health`);
    const d = await r.json();
    const badge = document.getElementById('health-badge');
    badge.textContent = d.status === 'ok'
      ? `Online · ${d.cameras_active} camera(s) active`
      : 'Degraded';
    badge.className = d.status === 'ok' ? 'badge bg-success' : 'badge bg-warning';
  } catch {
    const badge = document.getElementById('health-badge');
    badge.textContent = 'Offline';
    badge.className = 'badge bg-danger';
  }
}
setInterval(pollHealth, 5000);
pollHealth();

// ── Camera list ──────────────────────────────────────────────────────────────
async function loadCameras(preferredId = null) {
  const r = await apiRequest(`${API}/cameras`);
  const cameras = await r.json();
  const sel = document.getElementById('camera-select');
  const current = sel.value;
  sel.innerHTML = '<option value="">— Select camera —</option>';
  cameras.forEach(c => {
    const opt = document.createElement('option');
    opt.value = c.id;
    opt.textContent = `${c.name} (${c.source_type}) ${c.is_running ? '🟢' : '⚪'}`;
    sel.appendChild(opt);
  });
  if (preferredId !== null) {
    sel.value = String(preferredId);
  } else if (current) {
    sel.value = current;
  }
  updateCameraButtons(cameras);
}

function updateCameraButtons(cameras) {
  const sel = document.getElementById('camera-select');
  const id = parseInt(sel.value);
  const cam = cameras.find(c => c.id === id);
  document.getElementById('btn-start').disabled = !cam || cam.is_running;
  document.getElementById('btn-stop').disabled = !cam || !cam.is_running;
}

document.getElementById('camera-select').addEventListener('change', async () => {
  const id = parseInt(document.getElementById('camera-select').value);
  if (!id) return;
  try {
    const r = await apiRequest(`${API}/cameras`);
    updateCameraButtons(await r.json());
  } catch (error) {
    showCameraMessage(`Could not load cameras: ${error.message}`, true);
  }
});

document.getElementById('btn-start').addEventListener('click', async () => {
  const id = parseInt(document.getElementById('camera-select').value);
  if (!id) return;
  try {
    await apiRequest(`${API}/cameras/${id}/start`, { method: 'POST' });
    await loadCameras(id);
    selectCamera(id);
    showCameraMessage('Camera started. PPE detection is running.');
  } catch (error) {
    showCameraMessage(`Could not start camera: ${error.message}`, true);
  }
});

document.getElementById('btn-stop').addEventListener('click', async () => {
  const id = parseInt(document.getElementById('camera-select').value);
  if (!id) return;
  try {
    await apiRequest(`${API}/cameras/${id}/stop`, { method: 'POST' });
    stopStream();
    await loadCameras(id);
    showCameraMessage('Camera stopped.');
  } catch (error) {
    showCameraMessage(`Could not stop camera: ${error.message}`, true);
  }
});

// ── Live stream ──────────────────────────────────────────────────────────────
function selectCamera(id) {
  if (ws) { ws.close(); ws = null; }
  selectedCameraId = id;

  const img = document.getElementById('stream-img');
  const placeholder = document.getElementById('stream-placeholder');
  img.src = `${API}/stream/${id}`;
  img.classList.remove('d-none');
  placeholder.classList.add('d-none');

  openWebSocket(id);
}

function stopStream() {
  if (ws) { ws.close(); ws = null; }
  const img = document.getElementById('stream-img');
  img.src = '';
  img.classList.add('d-none');
  document.getElementById('stream-placeholder').classList.remove('d-none');
  ['cnt-hardhat', 'cnt-vest', 'cnt-person', 'cnt-tracked', 'cnt-noncompliant'].forEach(id => {
    document.getElementById(id).textContent = '—';
  });
}

// ── WebSocket for live counts ────────────────────────────────────────────────
function openWebSocket(cameraId) {
  const proto = location.protocol === 'https:' ? 'wss' : 'ws';
  ws = new WebSocket(`${proto}://${location.host}/api/v1/ws/${cameraId}`);
  ws.onmessage = (event) => {
    try {
      const d = JSON.parse(event.data);
      if (d.ping) return;
      document.getElementById('cnt-hardhat').textContent = d.hardhat_count ?? '—';
      document.getElementById('cnt-vest').textContent = d.vest_count ?? '—';
      document.getElementById('cnt-person').textContent = d.person_count ?? '—';
      document.getElementById('cnt-tracked').textContent = d.unique_person_count ?? '—';
      document.getElementById('cnt-noncompliant').textContent = d.non_compliant_count ?? '—';
    } catch {}
  };
  ws.onerror = () => {};
  ws.onclose = () => {};
}

// ── Add camera form ──────────────────────────────────────────────────────────
document.getElementById('add-camera-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const form = e.currentTarget;
  const submitButton = form.querySelector('button[type="submit"]');
  submitButton.disabled = true;
  const body = {
    name: document.getElementById('cam-name').value.trim(),
    source_type: document.getElementById('cam-type').value,
    source_uri: document.getElementById('cam-uri').value.trim(),
  };
  try {
    const r = await apiRequest(`${API}/cameras`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    const camera = await r.json();
    form.reset();
    updateCameraUriHint();
    await loadCameras(camera.id);
    showCameraMessage('Camera added. Click Start to begin PPE detection.');
  } catch (error) {
    showCameraMessage(`Could not add camera: ${error.message}`, true);
  } finally {
    submitButton.disabled = false;
  }
});

document.getElementById('cam-type').addEventListener('change', (event) => {
  const uri = document.getElementById('cam-uri');
  if (event.target.value === 'webcam') {
    uri.value = '0';
  } else {
    uri.value = '';
  }
  updateCameraUriHint();
});

function updateCameraUriHint() {
  const type = document.getElementById('cam-type').value;
  const uri = document.getElementById('cam-uri');
  const hint = document.getElementById('camera-uri-help');
  if (type === 'webcam') {
    uri.placeholder = 'Webcam index (0 = default camera)';
    hint.textContent = 'Use 0 for the default webcam. For CCTV, select RTSP and enter its RTSP stream URL.';
  } else if (type === 'rtsp') {
    uri.placeholder = 'RTSP URL';
    hint.textContent = 'Enter the CCTV RTSP stream URL, including credentials if required.';
  } else {
    uri.placeholder = 'Video file path';
    hint.textContent = 'Enter a video file path that the server can access.';
  }
}

// ── Init ─────────────────────────────────────────────────────────────────────
(async () => {
  try {
    await loadCameras();
  } catch (error) {
    showCameraMessage(`Could not load cameras: ${error.message}`, true);
  }
})();
