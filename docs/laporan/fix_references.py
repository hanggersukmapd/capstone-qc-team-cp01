# -*- coding: utf-8 -*-
"""Perbaikan DAFTAR PUSTAKA + sitasi dalam teks (APA 7) untuk PROPOSAL_CAPSTONE_Sukma_20261214.docx.

Sumber kebenaran tiap entri: Crossref (api.crossref.org/works/<DOI>), arXiv API,
OpenAlex, openlibrary.org, halaman penerbit. Tidak ada field yang ditulis dari ingatan.
Bukti mentah: docs/laporan/_crossref_refs.json

Yang diperbaiki:
  Han et al. (2024)     -> Liang dkk. (2025), DOI 10.3390/s24216504 memang 404
  Hu et al. (2022)      -> Hu dkk. (2022) Sustainability 14(21) 14280 (entri lama tak ditemukan)
  Yang et al. (2024)    -> Li dkk. (2024), penulis sebenarnya Li, Wu, Shao
  Somtochukwu et al.    -> Thurston (2024), penulis tunggal
  Yuliyanto et al. 2024 -> 2022, jurnal/vol/halaman dikoreksi, +DOI
  Zhang et al.          -> artikel 30864 (bukan 31201)
  Bovo dkk.             -> 16(1), Article 24057
  Cormack dkk.          -> Buettcher (bukan Buttcher)
  Oquab dkk.            -> terbit di TMLR 2024 (bukan arXiv 2023 saja)
  Lewis dkk.            -> NeurIPS 2020 (teks menyebut 2021 -> 2020)
  Krevera Research      -> (n.d.), tanggal akses dicantumkan
  Semua entri: hanging indent 1,27 cm + nama jurnal/volume italic (APA 7)
  Tabel 2.1: "et al." -> "dkk.", nama & tahun disinkronkan

Jalankan: .venv/Scripts/python.exe docs/laporan/fix_references.py
"""
import copy
from pathlib import Path

import docx
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team")
DOCX = ROOT / "proposals" / "guide_captsone" / "PROPOSAL_CAPSTONE_Sukma_20261214.docx"
FONT = "Times New Roman"

# (paragraf, italic?) — italic untuk nama jurnal/buku + volume sesuai APA 7
REFS = [
    [("Bhatt, P. M., Malhan, R. K., Rajendran, P., Shah, B. C., Thakar, S., Yoon, Y. J., & Gupta, S. K. (2021). "
      "Image-based surface defect detection using deep learning: A review. ", 0),
     ("Journal of Computing and Information Science in Engineering, 21", 1),
     ("(4), Article 040801. https://doi.org/10.1115/1.4049535", 0)],
    [("Bovo, E., Wang, X. V., Lucchetta, G., & Wang, L. (2026). Evaluation of different defect-inspection setups "
      "for injection molding parts based on the deep learning method. ", 0),
     ("Scientific Reports, 16", 1),
     ("(1), Article 24057. https://doi.org/10.1038/s41598-026-52635-z", 0)],
    [("Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In ", 0),
     ("Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining", 1),
     (" (pp. 785\u2013794). https://doi.org/10.1145/2939672.2939785", 0)],
    [("Cormack, G. V., Clarke, C. L. A., & Buettcher, S. (2009). Reciprocal rank fusion outperforms Condorcet and "
      "individual rank learning methods. In ", 0),
     ("Proceedings of the 32nd International ACM SIGIR Conference on Research and Development in Information Retrieval", 1),
     (" (pp. 758\u2013759). https://doi.org/10.1145/1571941.1572114", 0)],
    [("El Ghadoui, M., Mouchtachi, A., & Majdoul, R. (2024). Smart defect detection using transfer learning in "
      "injection molding: A comparative exploration study of deep learning architectures. ", 0),
     ("The International Journal of Advanced Manufacturing Technology, 133", 1),
     ("(1\u20132), 625\u2013639. https://doi.org/10.1007/s00170-024-13768-5", 0)],
    [("Few, S. (2012). ", 0),
     ("Show me the numbers: Designing tables and graphs to enlighten", 1),
     (" (2nd ed.). Analytics Press.", 0)],
    [("Ha, H., & Jeong, J. (2021). CNN-based defect inspection for injection molding using edge computing and "
      "industrial IoT systems. ", 0),
     ("Applied Sciences, 11", 1),
     ("(14), Article 6378. https://doi.org/10.3390/app11146378", 0)],
    [("Hu, Z., Yin, Z., Qin, L., & Xu, F. (2022). A novel method of fault diagnosis for injection molding systems "
      "based on improved VGG16 and machine vision. ", 0),
     ("Sustainability, 14", 1),
     ("(21), Article 14280. https://doi.org/10.3390/su142114280", 0)],
    [("ISO 20457:2026. (2026). ", 0),
     ("Plastics moulded parts \u2014 Tolerances and acceptance conditions", 1),
     (" (2nd ed.). International Organization for Standardization.", 0)],
    [("ISO 9001:2026. (2026). ", 0),
     ("Quality management systems \u2014 Requirements", 1),
     (" (6th ed.). International Organization for Standardization.", 0)],
    [("Jocher, G., Chaurasia, A., & Qiu, J. (2023). ", 0),
     ("YOLO by Ultralytics", 1),
     (" (Version 8.0.0) [Computer software]. GitHub. https://github.com/ultralytics/ultralytics", 0)],
    [("Kim, G., Choi, J. G., Ku, M., Cho, H., & Lim, S. (2021). A multimodal deep learning-based fault detection "
      "model for a plastic injection molding process. ", 0),
     ("IEEE Access, 9", 1),
     (", 132455\u2013132467. https://doi.org/10.1109/ACCESS.2021.3115665", 0)],
    [("Krevera Research. (n.d.). ", 0),
     ("Common injection molding defects and how to detect them", 1),
     (". Retrieved December 15, 2026, from https://krevera.com/resources/common-injection-molding-defects", 0)],
    [("Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., K\u00fcttler, H., Lewis, M., "
      "Yih, W., Rockt\u00e4schel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for "
      "knowledge-intensive NLP tasks. In ", 0),
     ("Advances in Neural Information Processing Systems", 1),
     (" (Vol. 33). https://doi.org/10.48550/arXiv.2005.11401", 0)],
    [("Li, J., Wu, J., & Shao, Y. (2024). FSNB-YOLOv8: Improvement of object detection model for surface defects "
      "inspection in online industrial systems. ", 0),
     ("Applied Sciences, 14", 1),
     ("(17), Article 7913. https://doi.org/10.3390/app14177913", 0)],
    [("Liang, S., Xu, H., Liu, J., Li, J., & Pan, H. (2025). YOLOv8n-GSS-based surface defect detection method of "
      "bearing ring. ", 0),
     ("Sensors, 25", 1),
     ("(21), Article 6504. https://doi.org/10.3390/s25216504", 0)],
    [("Oquab, M., Darcet, T., Moutakanni, T., Vo, H., Szafraniec, M., Khalidov, V., Fernandez, P., Haziza, D., "
      "Massa, F., El-Nouby, A., Assran, M., Ballas, N., Galuba, W., Howes, R., Huang, P.-Y., Li, S.-W., Misra, I., "
      "Rabbat, M., Sharma, V., Synnaeve, G., Xu, H., J\u00e9gou, H., Mairal, J., Labatut, P., Joulin, A., & "
      "Bojanowski, P. (2024). DINOv2: Learning robust visual features without supervision. ", 0),
     ("Transactions on Machine Learning Research", 1),
     (". https://doi.org/10.48550/arXiv.2304.07193", 0)],
    [("Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You only look once: Unified, real-time object "
      "detection. In ", 0),
     ("2016 IEEE Conference on Computer Vision and Pattern Recognition (CVPR)", 1),
     (" (pp. 779\u2013788). https://doi.org/10.1109/CVPR.2016.91", 0)],
    [("Shi, Z., Fang, Y., & Song, H. (2024). Intelligent inspection method and system of plastic gear surface "
      "defects based on adaptive sample weighting deep learning model. ", 0),
     ("Sensors, 24", 1),
     ("(14), Article 4660. https://doi.org/10.3390/s24144660", 0)],
    [("Thurston, B. (2024). Defect detection in manufacturing: Leveraging YOLOv8 for real-time quality control on "
      "production lines. ", 0),
     ("Journal of Computer Science and Software Applications, 4", 1),
     ("(5), 1\u20137. https://www.mfacademia.org/index.php/jcssa/article/view/155", 0)],
    [("Tufte, E. R. (2001). ", 0),
     ("The visual display of quantitative information", 1),
     (" (2nd ed.). Graphics Press.", 0)],
    [("Yuliyanto, S., Amani, N. F., Akhyar, F., & Usman, K. (2022). Sistem inspeksi permukaan baja berbasis deep "
      "learning menggunakan metode anchor-free. ", 0),
     ("Jurnal Ilmiah Teknik Mesin, Elektro dan Komputer, 2", 1),
     ("(3), 184\u2013190. https://doi.org/10.51903/juritek.v2i3.364", 0)],
    [("Zhang, R., Li, Y., & Guan, Z. (2024). Research on injection molded parts defect detection algorithm based on "
      "multiplicative feature fusion and improved attention mechanism. ", 0),
     ("Scientific Reports, 14", 1),
     ("(1), Article 30864. https://doi.org/10.1038/s41598-024-81430-x", 0)],
    [("Zhou, Z.-W., Yang, H.-Y., Xu, B.-X., Ting, Y.-H., Chen, S.-C., & Jong, W.-R. (2023). Prediction of "
      "short-shot defects in injection molding by transfer learning. ", 0),
     ("Applied Sciences, 13", 1),
     ("(23), Article 12868. https://doi.org/10.3390/app132312868", 0)],
]

# Tabel 2.1: (No, Penulis & Tahun, Fokus) — hanya sel yang berubah
TABLE_FIX = {
    1: ("Kim dkk. (2021)", None),
    2: ("Hu dkk. (2022)", "Diagnosis gangguan proses injection molding berbasis machine vision (VGG16 termodifikasi)"),
    3: ("Jocher dkk. (2023)", None),
    4: ("Krevera Research (n.d.)", None),
    5: ("Shi dkk. (2024)", None),
    6: ("Zhang dkk. (2024)", None),
    7: ("Yuliyanto dkk. (2022)", None),
    8: ("Thurston (2024)", None),
    9: ("Li dkk. (2024)", "Peningkatan deteksi cacat permukaan (FSNB-YOLOv8)"),
    10: ("Liang dkk. (2025)", "Deteksi cacat permukaan bearing ring berbasis YOLOv8n-GSS"),
}

TEXT_FIX = [
    ("Lewis dkk., 2021", "Lewis dkk., 2020"),
    ("(Lewis dkk., 2021)", "(Lewis dkk., 2020)"),
    ("deteksi objek dengan YOLO.", "deteksi objek dengan YOLO (Redmon dkk., 2016)."),
]


def norm(t):
    return " ".join(t.split())


def set_cell(cell, text):
    p = cell.paragraphs[0]
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r._r.getparent().remove(r._r)
    else:
        p.add_run(text)


def fix_runs(p, pairs):
    """Ganti teks di tingkat run (aman untuk kalimat yang terpecah beberapa run)."""
    for old, new in pairs:
        hit = False
        for r in p.runs:
            if old in r.text:
                r.text = r.text.replace(old, new)
                hit = True
        if not hit and old in p.text:
            print("  ! peringatan: teks terpecah antar run, dilewati:", old)


doc = docx.Document(str(DOCX))
paras = doc.paragraphs

# --- 1. lokasi blok daftar pustaka: heading terakhir "DAFTAR PUSTAKA" sebelum LAMPIRAN
heads = [p for p in paras if p.style.name.startswith("Heading")]
idx_pustaka = max(i for i, p in enumerate(paras) if norm(p.text).upper() == "DAFTAR PUSTAKA")
idx_lampiran = next(i for i, p in enumerate(paras) if norm(p.text).upper() == "LAMPIRAN" and i > idx_pustaka)
old = [p for p in paras[idx_pustaka + 1: idx_lampiran] if norm(p.text)]
model = copy.deepcopy(old[0]._p)  # paragraf rujukan pertama = model format
for p in old:
    p._p.getparent().remove(p._p)

anchor = paras[idx_pustaka]._p
ref = anchor
for segs in REFS:
    el = copy.deepcopy(model)
    for r in el.findall(qn("w:r")):
        el.remove(r)
    ref.addnext(el)
    ref = el
    p = Paragraph(el, doc)
    for text, it in segs:
        run = p.add_run(text)
        run.font.name = FONT
        run.font.size = Pt(12)
        if it:
            run.italic = True
    p.alignment = old[0].alignment
    p.paragraph_format.space_after = old[0].paragraph_format.space_after
    p.paragraph_format.left_indent = Cm(1.27)
    p.paragraph_format.first_line_indent = Cm(-1.27)

# --- 2. Tabel 2.1
t = next(tb for tb in doc.tables if norm(tb.rows[0].cells[0].text) == "No"
         and "Penulis" in tb.rows[0].cells[1].text)
for no, (who, fokus) in TABLE_FIX.items():
    original = t.rows[no].cells[1].text
    set_cell(t.rows[no].cells[1], who)
    if fokus:
        set_cell(t.rows[no].cells[2], fokus)
    print("  tabel 2.1 baris", no, ":", original, "->", who)

# --- 3. sitasi dalam teks
for p in doc.paragraphs:
    if p.style.name.startswith("Heading"):
        continue
    fix_runs(p, TEXT_FIX)

doc.save(str(DOCX))
print("tersimpan:", DOCX)
