/* QC Inspeksi Dashboard — FRONTEND (kiosk, kamera live + upload file).

   Dua mode deteksi, hasil sama dari satu backend (app/server.py):
   1. REALTIME  : START -> kamera -> frame dikirim tiap ~300ms ke /ws
   2. UPLOAD    : pilih file -> POST /api/detect

   Tidak menghitung verdict sendiri: backend kirim {boxes, verdict, stats}
   dan UI hanya merender. contract.js tetap dipakai untuk label/severity.

   Backend default: origin yang sama (buka http://localhost:8000).
   Override: <script>window.QC_API = "http://192.168.1.10:8000"</script> sebelum app.js. */

const $ = (id) => document.getElementById(id);

const API = (window.QC_API || "").replace(/\/$/, "");
const WS_URL = (API ? API.replace(/^http/, "ws") : (location.protocol === "https:" ? "wss:" : "ws:") + "//" + location.host) + "/ws";

const els = {
  video: $("cam"),
  placeholder: $("camPlaceholder"),
  bbox: $("bboxLayer"),
  badge: $("statusBadge"),
  statusLabel: $("statusLabel"),
  camVerdict: $("camVerdictChip"),
  camDeteksi: $("camDeteksiChip"),
  btnStart: $("btnStart"),
  btnStop: $("btnStop"),
  btnReset: $("btnReset"),
  btnDetail: $("btnDetail"),
  btnUpload: $("btnUpload"),
  fileInput: $("fileInput"),
  total: $("statTotal"),
  ok: $("statOk"),
  ng: $("statNg"),
  lastNgCard: $("lastNgCard"),
  lastNgTime: $("lastNgTime"),
  lastNgType: $("lastNgType"),
  clock: $("clock"),
  modal: $("modalBack"),
  modalClose: $("modalClose"),
  verdictBig: $("verdictBig"),
  mPart: $("mPart"),
  mTime: $("mTime"),
  mConf: $("mConf"),
  mCount: $("mCount"),
  defectRows: $("defectRows"),
  connLabel: $("connLabel"),
  gtPanel: $("gtPanel"),
  modelWarn: $("modelWarn"),
  modelWarnBody: $("modelWarnBody"),
  gtClasses: $("gtClasses"),
  gtSamples: $("gtSamples"),
  gtNote: $("gtNote"),
};

const state = {
  running: false,
  total: 0,
  ok: 0,
  ng: 0,
  lastNg: { time: "--:--:--", type: "---" },
  current: { verdict: "ACCEPT", score: 100, confidence: 0, defects: [], at: null },
  stream: null,
  ws: null,
  sendTimer: null,
  inflight: false,
  frameNo: 0,
  lastCountAt: 0,
};

// ---------- helpers ----------
const pad = (n) => String(n).padStart(2, "0");
const nowTime = () => {
  const d = new Date();
  return `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
};
const fmtNum = (n) => n.toLocaleString("id-ID");

const VERDICT_UI = {
  ACCEPT: { chip: "PASS", deteksi: "DETEKSI OK", chipCls: "chip-pass", bigCls: "pass" },
  REVIEW: { chip: "REVIEW", deteksi: "CEK MANUAL", chipCls: "chip-review", bigCls: "review" },
  REJECT: { chip: "NG", deteksi: "DETEKSI NG", chipCls: "chip-fail", bigCls: "fail" },
};

// payload backend ({class_name, confidence, area_pct, bbox:[x,y,w,h]}) -> objek UI
function toDefect(det) {
  const meta = DEFECT_CLASSES[det.class_name] || { kategori: "-", nama: det.class_name };
  const sev = CLASS_SEVERITY[det.class_name] || "minor";
  const b = det.bbox || [0, 0, 0, 0];
  return {
    cls: det.class_name,
    nama: meta.nama,
    kategori: meta.kategori,
    sev,
    color: SEVERITY[sev].color,
    conf: det.confidence,
    area: +Number(det.area_pct || b[2] * b[3] * 100).toFixed(2),
    box: {
      x: +(b[0] * 100).toFixed(1),
      y: +(b[1] * 100).toFixed(1),
      w: +(b[2] * 100).toFixed(1),
      h: +(b[3] * 100).toFixed(1),
    },
  };
}

async function syncStatsFromDb() {
  // Angka kiosk harus dari SQLite, bukan counter in-memory — supaya bertahan
  // setelah refresh dan tidak berbeda antar tab.
  try {
    const d = await (await fetch((API || "") + "/api/dashboard?days=1")).json();
    const k = d.kpi || {};
    state.total = k.total || 0;
    state.ok = k.ok || 0;
    state.ng = k.ng || 0;
    if (d.last_ng) {
      state.lastNg = {
        time: (d.last_ng.ts || "").slice(11, 19) || "--:--:--",
        type: d.last_ng.classes || "---",
      };
    }
    paintStats();
  } catch {
    /* offline / server mati: biarkan angka terakhir */
  }
}

function paintStats() {
  els.total.textContent = fmtNum(state.total);
  els.ok.textContent = fmtNum(state.ok);
  els.ng.textContent = fmtNum(state.ng);
  els.lastNgTime.textContent = state.lastNg.time;
  els.lastNgType.textContent = DEFECT_CLASSES[state.lastNg.type]?.nama || state.lastNg.type;
}

function tickClock() {
  els.clock.textContent = nowTime();
  if (state.current.at) els.mTime.textContent = state.current.at;
}

function setConn(text, cls) {
  if (els.connLabel) {
    els.connLabel.textContent = text;
    els.connLabel.className = "conn" + (cls ? " " + cls : "");
  }
}

// ---------- kamera ----------
async function startCam() {
  try {
    // lepas overlay gambar upload kalau ada, supaya video kamera kelihatan lagi
    const still = $("camStatic");
    if (still) still.remove();
    els.video.style.opacity = "";
    const stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: "environment", width: { ideal: 1280 }, height: { ideal: 720 } },
      audio: false,
    });
    els.video.srcObject = stream;
    state.stream = stream;
    els.placeholder.classList.add("hidden");
    await els.video.play().catch(() => {});
    return true;
  } catch (e) {
    els.placeholder.classList.remove("hidden");
    els.video.style.opacity = "0";
    setConn("KAMERA DITOLAK", "bad");
    return false;
  }
}

function stopCam() {
  if (state.stream) state.stream.getTracks().forEach((t) => t.stop());
  state.stream = null;
  els.video.srcObject = null;
  els.video.style.opacity = "";
  const still = $("camStatic");
  if (still) still.remove();
  els.placeholder.classList.remove("hidden");
}

function grabFrameB64() {
  const v = els.video;
  const w = v.videoWidth || 640;
  const h = v.videoHeight || 480;
  if (!w || !h) return null;
  // perkecil supaya hemat bandwidth + latency
  const maxW = 480;
  const scale = Math.min(1, maxW / w);
  const cw = Math.round(w * scale);
  const ch = Math.round(h * scale);
  const cv = document.createElement("canvas");
  cv.width = cw;
  cv.height = ch;
  cv.getContext("2d").drawImage(v, 0, 0, cw, ch);
  return cv.toDataURL("image/jpeg", 0.7).split(",")[1];
}

// ---------- WebSocket realtime ----------
function openWs() {
  const ws = new WebSocket(WS_URL);
  state.ws = ws;
  ws.onopen = () => setConn("LIVE", "good");
  ws.onclose = () => {
    setConn("OFFLINE", "bad");
    state.ws = null;
    state.inflight = false;
  };
  ws.onerror = () => setConn("WS ERROR", "bad");
  ws.onmessage = (ev) => {
    state.inflight = false;
    let msg;
    try {
      msg = JSON.parse(ev.data);
    } catch {
      return;
    }
    if (msg.error) {
      setConn("ERR: " + String(msg.error).slice(0, 40), "bad");
      return;
    }
    if (msg.skip === "no_part") {
      els.camDeteksi.textContent = "MENUNGGU PART";
      els.camDeteksi.className = "chip";
      els.bbox.innerHTML = "";
      return;
    }
    if (!msg.boxes) return;
    applyPayload(msg);
  };
  return ws;
}

function applyPayload(msg) {
  const defects = (msg.boxes || []).map(toDefect);
  const verdict = msg.verdict?.verdict || "ACCEPT";
  const score = msg.verdict?.score ?? 100;

  // Satu frame != satu part. Hitung part baru setelah jeda, supaya statistik
  // tidak membengkak 3x/detik saat part sama masih di depan kamera.
  const now = Date.now();
  const countIt = !state.lastCountAt || now - state.lastCountAt >= 1200;
  if (countIt) {
    state.lastCountAt = now;
    state.total += 1;
    if (verdict === "REJECT") {
      state.ng += 1;
      if (defects.length) state.lastNg = { time: nowTime(), type: defects[0].cls };
      els.lastNgCard.classList.add("flash");
      setTimeout(() => els.lastNgCard.classList.remove("flash"), 700);
    }
    state.ok = state.total - state.ng;
    paintStats();
  }

  const conf = defects.length
    ? (defects.reduce((s, d) => s + (d.conf || 0), 0) / defects.length) * 100
    : 100;

  state.current = {
    verdict,
    score,
    confidence: +conf.toFixed(1),
    defects,
    at: nowTime(),
    rules: msg.verdict?.rules || [],
    source: msg.source || "model",
    label: msg.label || null,
    part: msg.part || null,
  };

  renderDetection();
}

function scheduleSend() {
  if (!state.running) return;
  const v = els.video;
  if (!v.videoWidth) {
    state.sendTimer = setTimeout(scheduleSend, 120);
    return;
  }
  if (state.inflight || !state.ws || state.ws.readyState !== WebSocket.OPEN) {
    state.sendTimer = setTimeout(scheduleSend, 120);
    return;
  }
  const b64 = grabFrameB64();
  if (b64) {
    state.inflight = true;
    state.frameNo += 1;
    state.ws.send(JSON.stringify({ type: "frame", i: state.frameNo, data: b64 }));
  }
  state.sendTimer = setTimeout(scheduleSend, 300);
}

// ---------- render bbox + panel ----------
function renderDetection() {
  const c = state.current;
  const ui = VERDICT_UI[c.verdict] || VERDICT_UI.ACCEPT;
  els.camVerdict.textContent = ui.chip;
  els.camVerdict.className = "chip " + ui.chipCls;
  els.camDeteksi.textContent = ui.deteksi;
  els.camDeteksi.className = "chip " + ui.chipCls;

  els.bbox.innerHTML = "";
  if (!c.defects.length) {
    // Tidak ada cacat: jangan gambar kotak di tengah produk (menutupi part).
    return;
  }
  // Cacat minor yang lolos (ACCEPT) tidak perlu kotak peringatan merah.
  if (c.verdict === "ACCEPT") {
    c.defects.forEach((d) => {
      const b = document.createElement("div");
      b.className = "bbox";
      b.style.left = d.box.x + "%";
      b.style.top = d.box.y + "%";
      b.style.width = Math.max(d.box.w, 2) + "%";
      b.style.height = Math.max(d.box.h, 2) + "%";
      b.style.borderColor = "var(--ok)";
      b.innerHTML = '<span class="bbox-label" style="background:var(--ok)">' + d.nama + " (minor)</span>";
      els.bbox.appendChild(b);
    });
    return;
  }
  c.defects.forEach((d) => {
    const b = document.createElement("div");
    b.className = "bbox ng";
    b.style.left = d.box.x + "%";
    b.style.top = d.box.y + "%";
    b.style.width = Math.max(d.box.w, 2) + "%";
    b.style.height = Math.max(d.box.h, 2) + "%";
    b.style.borderColor = d.color;
    b.style.boxShadow = "0 0 18px " + d.color;
    b.innerHTML =
      '<span class="bbox-label" style="background:' + d.color + '">' +
      d.nama + "</span>" +
      '<span class="bbox-lock ng-lock" style="background:' + d.color + '">&#9888;</span>';
    els.bbox.appendChild(b);
  });
}

// ---------- modal keterangan ----------
function renderModal() {
  const c = state.current;
  const ui = VERDICT_UI[c.verdict] || VERDICT_UI.ACCEPT;
  els.verdictBig.textContent = ui.chip;
  els.verdictBig.className = "verdict-big " + ui.bigCls;
  els.mPart.textContent = c.part || $("partName").textContent;
  els.mTime.textContent = c.at || nowTime();
  // Mode ground truth tidak punya confidence model — tampilkan "-" jangan "100%".
  els.mConf.textContent = c.source === "ground_truth" ? "-" : c.confidence.toFixed(1) + "%";
  els.mCount.textContent = c.defects.length;

  if (!c.defects.length) {
    els.defectRows.innerHTML =
      '<tr class="empty-row"><td colspan="6">Tidak ada cacat terdeteksi - part PASS (ACCEPT)</td></tr>';
    return;
  }
  els.defectRows.innerHTML = c.defects
    .map(
      (d) =>
        "<tr><td><b>" + d.nama +
        '</b><br><small class="dc">' + d.cls +
        "</small></td><td>" + d.kategori +
        '</td><td><span class="sev sev-' + d.sev + '">' + SEVERITY[d.sev].label +
        "</span></td><td>" + d.area.toFixed(2) +
        "%</td><td>" + (c.source === "ground_truth" ? "label asli" :
          (d.conf != null ? (d.conf * 100).toFixed(0) + "%" : "-")) +
        "</td><td>" + SEVERITY[d.sev].action + "</td></tr>"
    )
    .join("");
}

function openModal() {
  renderModal();
  els.modal.classList.add("open");
  els.modal.setAttribute("aria-hidden", "false");
}

function closeModal() {
  els.modal.classList.remove("open");
  els.modal.setAttribute("aria-hidden", "true");
}

// ---------- start / stop ----------
async function startInspection() {
  if (state.running) return;
  state.running = true;
  els.badge.className = "badge-status stopped";
  els.statusLabel.textContent = "MENGHUBUNGKAN...";

  if (!state.ws) openWs();
  const camOk = await startCam();
  if (!camOk) {
    state.running = false;
    els.badge.className = "badge-status stopped";
    els.statusLabel.textContent = "KAMERA OFFLINE";
    return;
  }

  els.badge.className = "badge-status running";
  els.statusLabel.textContent = "RUNNING";
  els.btnStart.disabled = true;
  els.btnStop.disabled = false;
  scheduleSend();
}

function stopInspection() {
  if (!state.running) return;
  state.running = false;
  clearTimeout(state.sendTimer);
  state.sendTimer = null;
  state.inflight = false;
  if (state.ws) {
    try { state.ws.close(); } catch {}
    state.ws = null;
  }
  setConn("STOPPED", "");
  els.badge.className = "badge-status stopped";
  els.statusLabel.textContent = "STOPPED";
  els.btnStart.disabled = false;
  els.btnStop.disabled = true;
  els.bbox.innerHTML = "";
  els.camVerdict.textContent = "STOPPED";
  els.camVerdict.className = "chip";
  els.camDeteksi.textContent = "";
  els.camDeteksi.className = "chip";
  stopCam();
}

function resetCounts() {
  if (state.running) stopInspection();
  state.total = 0;
  state.ok = 0;
  state.ng = 0;
  state.lastNg = { time: "--:--:--", type: "---" };
  state.current = { verdict: "ACCEPT", score: 100, confidence: 0, defects: [], at: null };
  state.frameNo = 0;
  state.lastCountAt = 0;
  els.bbox.innerHTML = "";
  paintStats();
  renderDetection();
}

// ---------- UPLOAD FILE ----------
async function uploadAndDetect(file) {
  if (!file) return;
  const fd = new FormData();
  fd.append("file", file);
  els.btnUpload && (els.btnUpload.disabled = true);
  setConn("UPLOADING...", "");
  try {
    const res = await fetch((API || "") + "/api/detect", { method: "POST", body: fd });
    const msg = await res.json();
    if (!res.ok) throw new Error(msg.detail ? JSON.stringify(msg.detail) : "HTTP " + res.status);
    // tampilkan hasil di modal, dan gambar sumber sebagai preview "kamera"
    showPreviewFromFile(file);
    applyPayload(msg);
    openModal();
    setConn("UPLOAD OK", "good");
  } catch (e) {
    setConn("UPLOAD GAGAL: " + String(e.message || e).slice(0, 40), "bad");
    alert("Deteksi gagal: " + (e.message || e));
  } finally {
    els.btnUpload && (els.btnUpload.disabled = false);
    els.fileInput.value = "";
  }
}

function showPreviewFromFile(file) {
  const url = URL.createObjectURL(file);
  const img = document.createElement("img");
  img.src = url;
  img.style.cssText = "position:absolute;inset:0;width:100%;height:100%;object-fit:contain";
  const old = $("camStatic");
  if (old) old.remove();
  img.id = "camStatic";
  els.video.style.opacity = "0";
  els.video.parentNode.insertBefore(img, els.video);
  els.placeholder.classList.add("hidden");
  img.onload = () => URL.revokeObjectURL(url);
}

// ---------- MODE DEMO: replay ground truth ----------
const GT = {
  active: false,
  classes: {},       // label -> [{filename, label, part}]
  selectedClass: null,
  selectedFile: null,
};

const CLASS_LABEL_UI = {
  short_shot: "Short Shot",
  flash: "Flash",
  silver_streak: "Silver Streak",
  filter_media_over: "Filter Media Over",
  minus_collar: "Minus Collar",
  OK: "OK (tidak cacat)",
};

async function initGtMode() {
  let health;
  try {
    health = await (await fetch((API || "") + "/api/health")).json();
  } catch {
    return;
  }

  // Banner status model: tampil kalau model tidak sehat, apa pun mode-nya.
  const bad = {
    ready_degenerate: "Checkpoint degenerate: model selalu memprediksi Background, " +
      "jadi SEMUA part dinyatakan ACCEPT. Verdict di layar tidak mencerminkan " +
      "kondisi part. Lihat docs/audit_dinov2_semi_10shot.md",
    error: "Model gagal dimuat: " + (health.model_error || "tidak diketahui"),
    missing: "Berkas checkpoint tidak ditemukan: " + (health.model_error || ""),
  }[health.model_state];
  if (bad) {
    els.modelWarn.hidden = false;
    els.modelWarnBody.textContent = bad;
  }

  if (!health.gt_mode) return;

  GT.active = true;
  els.gtPanel.hidden = false;

  const data = await (await fetch((API || "") + "/api/gt/samples?per_class=3")).json();
  GT.classes = data.samples || {};

  els.gtClasses.innerHTML = Object.keys(GT.classes)
    .map((lab) => {
      const n = (GT.classes[lab] || []).length;
      return `<button class="gt-class" data-label="${lab}">${CLASS_LABEL_UI[lab] || lab} <small>(${n})</small></button>`;
    })
    .join("");

  els.gtClasses.querySelectorAll(".gt-class").forEach((btn) => {
    btn.addEventListener("click", () => selectGtClass(btn.dataset.label));
  });
}

function selectGtClass(label) {
  GT.selectedClass = label;
  GT.selectedFile = null;
  els.gtClasses.querySelectorAll(".gt-class").forEach((b) => {
    b.classList.toggle("active", b.dataset.label === label);
  });
  const items = GT.classes[label] || [];
  els.gtSamples.innerHTML = items
    .map(
      (it) =>
        `<div class="gt-sample" data-file="${encodeURIComponent(it.filename)}">` +
        `<img src="${(API || "")}/api/gt/image/${encodeURIComponent(it.filename)}" alt="${it.filename}" /></div>`
    )
    .join("");
  els.gtSamples.querySelectorAll(".gt-sample").forEach((el) => {
    el.addEventListener("click", () => selectGtSample(el.dataset.file, el));
  });
  els.gtNote.innerHTML = `Kelas <b>${CLASS_LABEL_UI[label] || label}</b> — pilih salah satu gambar.`;
}

async function selectGtSample(encName, el) {
  const filename = decodeURIComponent(encName);
  GT.selectedFile = filename;
  els.gtSamples.querySelectorAll(".gt-sample").forEach((s) => {
    s.classList.toggle("active", s === el);
  });

  // tampilkan gambar sumber sebagai preview kamera (sama seperti jalur upload)
  const img = el.querySelector("img");
  if (img) showStaticImage(img.src);

  els.gtNote.textContent = "Menghitung verdict dari label asli...";
  try {
    await runGtDetect(filename);
  } catch (e) {
    els.gtNote.textContent = "Gagal: " + String(e.message || e);
  }
}

async function runGtDetect(filename) {
  const res = await fetch((API || "") + "/api/gt/detect", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ filename }),
  });
  const msg = await res.json();
  if (!res.ok) throw new Error(msg.detail ? JSON.stringify(msg.detail) : "HTTP " + res.status);
  applyPayload(msg);
  openModal();
  const v = msg.verdict || {};
  els.gtNote.innerHTML =
    `Label asli: <b>${CLASS_LABEL_UI[msg.label] || msg.label}</b> — ` +
    `verdict <b>${v.verdict}</b> skor <b>${v.score}</b>/100 (rule engine, bukan model).`;
  syncStatsFromDb();
}

function showStaticImage(src) {
  const old = $("camStatic");
  if (old) old.remove();
  const img = document.createElement("img");
  img.src = src;
  img.id = "camStatic";
  img.style.cssText = "position:absolute;inset:0;width:100%;height:100%;object-fit:contain";
  els.video.style.opacity = "0";
  els.video.parentNode.insertBefore(img, els.video);
  els.placeholder.classList.add("hidden");
}

// ---------- events ----------
els.btnStart.addEventListener("click", startInspection);
els.btnStop.addEventListener("click", stopInspection);
els.btnReset.addEventListener("click", resetCounts);
els.btnDetail.addEventListener("click", openModal);
els.modalClose.addEventListener("click", closeModal);
els.btnUpload && els.btnUpload.addEventListener("click", () => els.fileInput.click());
els.fileInput && els.fileInput.addEventListener("change", (e) => {
  const f = e.target.files && e.target.files[0];
  if (f) uploadAndDetect(f);
});
els.modal.addEventListener("click", (e) => {
  if (e.target === els.modal) closeModal();
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && els.modal.classList.contains("open")) closeModal();
});

// init
syncStatsFromDb();
paintStats();
renderDetection();
tickClock();
setInterval(tickClock, 1000);
setConn("SIAP", "");
initGtMode();
