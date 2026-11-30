/* QC Inspeksi Dashboard - live camera + state
   Demo UI/UX: kamera via getUserMedia, deteksi disimulasikan.
   Ganti simulate() dengan WebSocket ke FastAPI /ws/predict nanti.
   Verdict + severity + warna ikut contract.js (= docs/defect_taxonomy.md). */

const $ = (id) => document.getElementById(id);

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
};

const state = {
  running: false,
  total: 1284,
  ok: 1241,
  ng: 43,
  lastNg: { time: "14:31:02", type: "short_shot" },
  // verdict: ACCEPT | REVIEW | REJECT (kontrak Rifan). current = part terakhir.
  current: { verdict: "ACCEPT", confidence: 98.4, defects: [], at: null },
  stream: null,
};

let simTimer = null;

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

// hasil deteksi (simulasi / WS) -> objek UI.
// box relatif 0..1 terhadap frame. area% = w*h*100 (prosentase frame).
function toDefect(det) {
  const meta = DEFECT_CLASSES[det.cls] || { kategori: "-", nama: det.cls };
  const sev = CLASS_SEVERITY[det.cls] || "minor";
  const b = det.box;
  return {
    cls: det.cls,
    nama: meta.nama,
    kategori: meta.kategori,

    sev,
    color: SEVERITY[sev].color,
    conf: det.conf,
    area: +(b.w * b.h * 100).toFixed(2),
    box: {
      x: +(b.x * 100).toFixed(1),
      y: +(b.y * 100).toFixed(1),
      w: +(b.w * 100).toFixed(1),
      h: +(b.h * 100).toFixed(1),
    },
  };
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

// ---------- kamera ----------
async function startCam() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: "environment" },
      audio: false,
    });
    els.video.srcObject = stream;
    state.stream = stream;
    els.placeholder.classList.add("hidden");
    return true;
  } catch (e) {
    els.placeholder.classList.remove("hidden");
    els.video.style.opacity = "0";
    return false;
  }
}

function stopCam() {
  if (state.stream) state.stream.getTracks().forEach((t) => t.stop());
  state.stream = null;
  els.video.srcObject = null;
  els.video.style.opacity = "";
  els.placeholder.classList.remove("hidden");
}

// Kelas = CLASS_NAMES src/shared/constants.py (5 kelas, urutan = id YOLO).
const SIM_CLASSES = [
  "short_shot", "flash", "silver_streak",
  "filter_media_over", "minus_collar",
];

// Simulasi deteksi. Nanti: kirim frame ke WS, terima {verdict, confidence, defects}.
function simulate() {
  const defects = [];
  if (Math.random() < 0.18) {
    const cls = SIM_CLASSES[Math.floor(Math.random() * SIM_CLASSES.length)];
    defects.push(
      toDefect({
        cls,
        conf: +(Math.random() * 0.3 + 0.65).toFixed(2),
        box: {
          x: +(Math.random() * 55 + 10) / 100,
          y: +(Math.random() * 55 + 10) / 100,
          w: +(Math.random() * 16 + 7) / 100,
          h: +(Math.random() * 16 + 7) / 100,
        },
      })
    );
  }

  const verdict = decideVerdict(defects.map((d) => ({ cls: d.cls, area: d.area })));

  state.total += 1;
  if (verdict === "REJECT") {
    state.ng += 1;
    state.lastNg = { time: nowTime(), type: defects[0].cls };
    els.lastNgCard.classList.add("flash");
    setTimeout(() => els.lastNgCard.classList.remove("flash"), 700);
  }
  state.ok = state.total - state.ng;

  state.current = {
    verdict,
    confidence: +(Math.random() * 4 + 95.9).toFixed(1),
    defects,
    at: nowTime(),
  };

  paintStats();
  renderDetection();
}

function renderDetection() {
  const c = state.current;
  const ui = VERDICT_UI[c.verdict];
  els.camVerdict.textContent = ui.chip;
  els.camVerdict.className = "chip " + ui.chipCls;
  els.camDeteksi.textContent = ui.deteksi;
  els.camDeteksi.className = "chip " + ui.chipCls;

  els.bbox.innerHTML = "";
  if (!c.defects.length) {
    els.bbox.innerHTML =
      '<div class="bbox" style="left:26%;top:22%;width:48%;height:56%;border-color:var(--ok)">' +
      '<span class="bbox-label">PASS</span>' +
      '<span class="bbox-lock">&#128274;</span></div>';
    return;
  }
  c.defects.forEach((d) => {
    const b = document.createElement("div");
    b.className = "bbox ng";
    b.style.left = d.box.x + "%";
    b.style.top = d.box.y + "%";
    b.style.width = d.box.w + "%";
    b.style.height = d.box.h + "%";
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
  const ui = VERDICT_UI[c.verdict];
  els.verdictBig.textContent = ui.chip;
  els.verdictBig.className = "verdict-big " + ui.bigCls;
  els.mPart.textContent = $("partName").textContent;
  els.mTime.textContent = c.at || nowTime();
  els.mConf.textContent = c.confidence.toFixed(1) + "%";
  els.mCount.textContent = c.defects.length;

  if (!c.defects.length) {
    els.defectRows.innerHTML =
      '<tr class="empty-row"><td colspan="6">Tidak ada cacat terdeteksi - part PASS (ACCEPT)</td></tr>';
    return;
  }
  els.defectRows.innerHTML = c.defects
    .map(
      (d) =>
        "<tr><td><b>" +
        d.nama +
        '</b><br><small class="dc">' +
        d.cls +
        "</small></td><td>" +
        d.kategori +
        '</td><td><span class="sev sev-' +
        d.sev +
        '">' +
        SEVERITY[d.sev].label +
        "</span></td><td>" +
        d.area.toFixed(2) +
        "%</td><td>" +
        (d.conf != null ? (d.conf * 100).toFixed(0) + "%" : "-") +
        "</td><td>" +
        SEVERITY[d.sev].action +
        "</td></tr>"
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
  await startCam();
  setTimeout(() => {
    if (!state.running) return;
    els.badge.className = "badge-status running";
    els.statusLabel.textContent = "RUNNING";
    els.btnStart.disabled = true;
    els.btnStop.disabled = false;
    simulate();
    simTimer = setInterval(simulate, 1400);
  }, 700);
}

function stopInspection() {
  if (!state.running) return;
  state.running = false;
  clearInterval(simTimer);
  simTimer = null;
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
  state.current = { verdict: "ACCEPT", confidence: 0, defects: [], at: null };
  els.bbox.innerHTML = "";
  paintStats();
  renderDetection();
}

// ---------- events ----------
els.btnStart.addEventListener("click", startInspection);
els.btnStop.addEventListener("click", stopInspection);
els.btnReset.addEventListener("click", resetCounts);
els.btnDetail.addEventListener("click", openModal);
els.modalClose.addEventListener("click", closeModal);
els.modal.addEventListener("click", (e) => {
  if (e.target === els.modal) closeModal();
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && els.modal.classList.contains("open")) closeModal();
});

// init
paintStats();
renderDetection();
tickClock();
setInterval(tickClock, 1000);
