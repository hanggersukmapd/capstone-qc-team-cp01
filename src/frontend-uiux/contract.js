/* Kontrak data bersama — mirror docs/defect_taxonomy.md
   Dipakai UI + (nanti) sanity check payload dari backend Rifan.
   Kalau taxonomy berubah: ubah di sini + docs, sepakati 3 orang. */

const SEVERITY = {
  kritis: { weight: 12.0, color: "#da1e28", label: "KRITIS", action: "REWORK / SCRAP" },
  mayor:  { weight: 6.0,  color: "#f1c21b", label: "MAYOR",  action: "CEK MANUAL – inspektur verifikasi" },
  minor:  { weight: 2.0,  color: "#0f62fe", label: "MINOR",  action: "LOLOS – pantau trend" },
};

const DEFECT_CLASSES = {
  short_shot:       { id: "D1", kategori: "Dimensional", nama: "Short Shot" },
  flash:            { id: "D2", kategori: "Dimensional", nama: "Flash" },
  silver_streak:    { id: "D3", kategori: "Surface",     nama: "Silver Streak" },
  filter_media_over:{ id: "D4", kategori: "Dimensional", nama: "Filter Media Over" },
  minus_collar:     { id: "D5", kategori: "Dimensional", nama: "Minus Collar" },
};

// severity per kelas (dari tabel taxonomy)
const CLASS_SEVERITY = {
  short_shot: "kritis", minus_collar: "kritis",
  flash: "mayor", filter_media_over: "mayor",
  silver_streak: "minor",
};

const COVERAGE_NG_PCT = 2.0;

// Aturan keputusan defect_taxonomy.md §"Aturan Keputusan" — urutan penting, stop di yang pertama cocok.
function decideVerdict(defects) {
  if (!defects.length) return "ACCEPT";
  if (defects.some((d) => CLASS_SEVERITY[d.cls] === "kritis")) return "REJECT";
  const coverage = defects.reduce((s, d) => s + d.area, 0);
  if (coverage >= COVERAGE_NG_PCT) return "REJECT";
  if (defects.some((d) => CLASS_SEVERITY[d.cls] === "mayor")) return "REVIEW";
  return "ACCEPT"; // minor saja
}
