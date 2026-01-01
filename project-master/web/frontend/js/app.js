/* ---------------- STREAM ---------------- */

const streamImg = document.getElementById("stream");

let EDGE_STREAM_URL = null;
let streamAlive = false;
const STREAM_PORT = 9000;
const STREAM_PATH = "/video";
const DEVICE_ID = "edge-device-001"; // Adjust as needed

async function initStream() {
  try {
    const res = await fetch("/api/devices");
    if (!res.ok) throw new Error("Failed to fetch devices");

    const devices = await res.json();
    if (!devices.length) throw new Error("No devices available");

    // Pick device by ID (or first one)
    const device =
      devices.find(d => d.device_id === DEVICE_ID) || devices[0];

    if (!device.local_ip) {
      throw new Error("Device has no local IP yet");
    }

    EDGE_STREAM_URL = `http://${device.local_ip}:${STREAM_PORT}${STREAM_PATH}`;

    console.log("[STREAM] resolved URL:", EDGE_STREAM_URL);

    // EXACT same behavior as your previously working code
    streamImg.src = EDGE_STREAM_URL;
    streamImg.style.visibility = "visible";

  } catch (err) {
    console.error("[STREAM] Failed to init:", err);
  }
}


// Call once on page load
initStream();

streamImg.onload = () => {
  streamAlive = true;
};

streamImg.onerror = () => {
  streamAlive = false;
};

function restartStream() {
  if (!EDGE_STREAM_URL) return;

  streamAlive = false;

  streamImg.style.visibility = "visible";
  // Force a NEW request (cache buster)
  streamImg.src = `${EDGE_STREAM_URL}?t=${Date.now()}`;
}


/* ---------------- PANEL TOGGLE ---------------- */

const panel = document.getElementById("panel");
document.getElementById("toggle-panel").onclick = () => {
  panel.classList.add("open");
};

document.getElementById("close-panel").onclick = () => {
  panel.classList.remove("open");
};

/* ---------------- SNAPSHOT MODAL ---------------- */

const modal = document.getElementById("snapshot-modal");
const modalImg = document.getElementById("modal-img");

document.getElementById("close-modal").onclick = () => {
  modal.classList.remove("open");
};

modal.onclick = e => {
  if (e.target === modal) modal.classList.remove("open");
};

/* ---------------- EXITS TABLE ---------------- */

const tbody = document.querySelector("#exits-table tbody");
const seenEvents = new Set();

function addExitRow(e) {
  const tr = document.createElement("tr");
  tr.classList.add("new-exit");

  tr.innerHTML = `
    <td>${new Date(e.exit_time).toLocaleTimeString()}</td>
    <td>${e.device_id}</td>
    <td>#${e.person_id} <span class="bye">👋</span></td>
    <td>
      ${
        e.snapshot_url
          ? `<img src="${e.snapshot_url}" data-full="${e.snapshot_url}" />`
          : "—"
      }
    </td>
  `;

  const img = tr.querySelector("img");
  if (img) {
    img.onclick = () => {
      modalImg.src = img.dataset.full;
      modal.classList.add("open");
    };
  }

  tbody.prepend(tr);

  setTimeout(() => {
    tr.classList.remove("new-exit");
    const bye = tr.querySelector(".bye");
    if (bye) bye.remove();
  }, 1200);

  while (tbody.children.length > 20) {
    tbody.removeChild(tbody.lastChild);
  }
}

async function loadExits() {
  try {
    const res = await fetch("/api/analytics/exits");
    const exits = await res.json();

    exits.forEach(e => {
      if (seenEvents.has(e.event_id)) return;
      seenEvents.add(e.event_id);
      addExitRow(e);
    });
  } catch (err) {
    console.error("Failed to load exits", err);
  }
}

loadExits();
setInterval(loadExits, 2000);

/* ---------------- DEVICE STATUS + CAMERA OVERLAY ---------------- */

const statusEl = document.getElementById("device-status");
const statusLabel = statusEl.querySelector(".label");
const cameraOverlay = document.getElementById("camera-overlay");

async function loadDeviceStatus() {
  try {
    const res = await fetch("/api/devices");
    const devices = await res.json();
    if (!devices.length) return;

    const d = devices[0];

    statusEl.className = `status ${d.status}`;
    statusLabel.textContent = d.status;

    /* ---------- OFFLINE ---------- */
    if (d.status === "OFFLINE") {
      lastDeviceStatus = "OFFLINE";
      streamImg.src = "";
      streamImg.style.visibility = "hidden";

      cameraOverlay.style.display = "flex";
      cameraOverlay.textContent = "Camera disconnected";
      return;
    }

    /* ---------- ONLINE ---------- */

    const wasOffline = lastDeviceStatus !== "ONLINE";

    if (wasOffline) {
      cameraOverlay.style.display = "flex";
      cameraOverlay.textContent = "Camera connected, starting stream...";
      restartStream();

      setTimeout(() => {
        cameraOverlay.style.display = "none";
      }, 1500);
    } else {
      cameraOverlay.style.display = "none";
    }

    lastDeviceStatus = "ONLINE";

  } catch (err) {
    console.error("Failed to load device status", err);

    lastDeviceStatus = "OFFLINE";
    streamImg.src = "";
    streamImg.style.visibility = "hidden";

    cameraOverlay.style.display = "flex";
    cameraOverlay.textContent = "Camera status unknown";
  }
}


loadDeviceStatus();
setInterval(loadDeviceStatus, 5000);
