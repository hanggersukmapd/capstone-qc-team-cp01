// Screenshot helper: injects a fixed NG state so Bab IV figures are reproducible.
// Not loaded by index.html — only by loginject_*.html copies used for figure capture.
window.addEventListener("load", () => {
  const color = "#da1e28";
  const layer = document.getElementById("bboxLayer");
  layer.innerHTML = "";
  const b = document.createElement("div");
  b.className = "bbox ng";
  b.style.left = "26%"; b.style.top = "18%"; b.style.width = "48%"; b.style.height = "56%";
  b.style.borderColor = color; b.style.boxShadow = "0 0 18px " + color;
  b.innerHTML = '<span class="bbox-label" style="background:' + color + '">SHORT SHOT</span>' +
    '<span class="bbox-lock ng-lock" style="background:' + color + '">&#9888;</span>';
  layer.appendChild(b);

  const cv = document.getElementById("camVerdictChip");
  cv.textContent = "NG"; cv.className = "chip chip-fail";
  const cd = document.getElementById("camDeteksiChip");
  cd.textContent = "DETEKSI NG"; cd.className = "chip chip-fail";
  document.getElementById("statNg").textContent = "44";
  document.getElementById("lastNgType").textContent = "Short Shot";
  document.getElementById("lastNgTime").textContent = "14:31:02";

  if (new URLSearchParams(location.search).get("modal") === "1") {
    const vb = document.getElementById("verdictBig");
    vb.textContent = "NG"; vb.className = "verdict-big fail";
    document.getElementById("mTime").textContent = "14:31:02";
    document.getElementById("mConf").textContent = "92.0%";
    document.getElementById("mCount").textContent = "1";
    document.getElementById("defectRows").innerHTML =
      "<tr><td><b>Short Shot</b><br><small class=\"dc\">short_shot</small></td>" +
      "<td>Dimensional</td>" +
      "<td><span class=\"sev sev-kritis\">KRITIS</span></td>" +
      "<td>3.40%</td><td>92%</td>" +
      "<td>REWORK / SCRAP</td></tr>";
    const m = document.getElementById("modalBack");
    m.classList.add("open"); m.setAttribute("aria-hidden", "false");
  }
});
