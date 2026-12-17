# Usulan parafrase BAB II — versi 16 Des 2026
Tujuan: menurunkan kemiripan BAB II terhadap draft lama (LAPORAN_CAPSTONE_..._20261206.docx).Status: **usulan**, belum ditimpakan ke dokumen.

## Paragraf 2

Bab ini hanya memuat teori yang benar-benar menopang rancangan sistem: klasifikasi citra dengan pembelajaran mendalam, DINOv2 selaku penyedia representasi visual, mesin aturan yang mengubah keluaran model menjadi keputusan mutu, mekanisme Retrieval-Augmented Generation (RAG) berpasangan dengan pencarian hibrida, dan standar mutu internasional yang dipakai menilai layak-tidaknya sebuah part. Uraiannya dibatasi pada hal yang dipakai implementasi sehingga tidak menjadi tinjauan pustaka umum.

## Paragraf 3

DINOv2 merupakan vision transformer yang pembelajaran awalnya tidak memerlukan label anotasi (self-supervised) dan dijalankan pada kumpulan citra berukuran besar, lalu menghasilkan representasi visual yang kokoh serta relatif kebal terhadap pergeseran domain (Oquab dkk., 2024). Sifat itu cocok bagi data pabrik yang jumlahnya terbatas dan karakteristiknya berbeda antar-part, karena fitur DINOv2 bisa langsung dipakai dengan pelatihan ringan di atasnya tanpa harus menyiapkan korpus beranotasi sebesar pelatihan dari nol. Pada ranah injection molding, El Ghadoui dkk. (2024) melaporkan akurasi 92%, recall 100%, dan F1 90% melalui transfer learning pada dataset terbatas; Zhou dkk. (2023) mencatat akurasi 90,2%-94,4% untuk short shot dengan teknik serupa. Temuan dua penulis itu menjadi alasan memilih fitur pra-latih alih-alih melatih penuh.

## Paragraf 4

Klasifikasi citra melabeli sebuah citra secara utuh, yaitu satu label, sedangkan deteksi objek menandai kotak pembatas (bounding box) plus label untuk tiap objek yang tampak. Bhatt dkk. (2021), dalam petanya atas literatur inspeksi permukaan, membedakan tiga sudut pandang dan menyimpulkan bahwa pilihan di antara keduanya tergantung kebiasaan pengguna: apakah lokasi cacat diperlukan atau cukup keputusan ada-tidaknya cacat. Rancangan ini mengikuti klasifikasi, sebab yang dibutuhkan operator adalah verdict mutu per unit produk; aspek explainability dipenuhi lewat aturan keputusan dan rujukan basis pengetahuan, bukan lewat koordinat piksel.

## Paragraf 5

Dua acuan standar dipakai sebagai batas penerimaan. Kerangka ISO 9001:2026 ditetapkan sebagai tuntunan sistem manajemen mutu, mencakup tata cara rekaman mutu disusun sekaligus diaudit, sementara ISO 20457:2026 merinci toleransi dan syarat kondisi penerimaan bagi produk plastik hasil cetak yang menjadi dasar pemisahan OK dari cacat. Kedua standar edisi 2026 ini menggantikan ISO 9001:2015 dan ISO 20457:2018 yang sudah ditarik (withdrawn), jadi seluruh rujukan di dokumen ini mengarah pada edisi terbaru.

## Paragraf 7

RAG memadukan pengetahuan parametrik yang melekat pada model bahasa dengan indeks eksternal non-parametrik, sehingga jawaban disusun dari dokumen yang benar-benar diambil alih-alih mengandalkan ingatan model (Lewis dkk., 2020). Pada sistem ini RAG dipakai untuk menyusun rekomendasi penyebab dan langkah perbaikan cacat, dengan basis pengetahuan berisi satu berkas Markdown per kelas cacat. Pencarian berjalan hibrida: BM25 menangani kecocokan istilah, dense embedding menangani kemiripan makna, lalu kedua peringkat digabung lewat Reciprocal Rank Fusion (Cormack dkk., 2009). Alasan memilih RRF adalah tanpa perlu penyelarasan skor antar-metode dan tunggalitasnya yang lebih baik dibandingkan cara penggabungan lain.


## Paragraf 8

Keluaran probabilistik sebuah model tidak bisa dipakai langsung sebagai keputusan mutu, sebab satu ambang tunggal tidak sanggup memisahkan cacat ringan dari cacat berat. Karena itu rancangan ini menempatkan mesin aturan yang menerjemahkan daftar cacat hasil deteksi menjadi skor 0-100 sekaligus menetapkan satu dari tiga keputusan: ACCEPT, REVIEW, atau REJECT. Tiga masukan yang dipertimbangkan aturan adalah tingkat keparahan (severity) kelas cacat, keyakinan model, dan luas area cacat; skor akhirnya dibatasi (capped) mengikuti kategori keputusan supaya tetap sejalan dengan verdict. Aturan eksplisit dipilih karena setiap keputusan dapat dilacak kembali ke aturan pemicunya, sehingga syarat explainability terpenuhi. Sebagai pembanding, XGBoost (Chen & Guestrin, 2016) dirujuk sebagai alternatif berbasis model tabular yang belum dipakai pada tahap ini.

## Paragraf 9

Antarmuka web dirancang agar bisa dipahami dalam hitungan detik, pada posisi berdiri dan di bawah pencahayaan area produksi. Acuan perancangannya adalah rasio data-ink yang tinggi, penolakan terhadap elemen dekoratif (Tufte, 2001), dan penyajian tabel serta angka yang dapat dibandingkan langsung tanpa perlu dibaca ulang (Few, 2012). Konsekuensi tata letaknya: layar utama cuma memuat umpan kamera, verdict, tiga angka agregat, dan satu tombol aksi utama.

## Paragraf 11

Ada empat kelompok studi yang bersinggungan langsung dengan rancangan ini. Studi atas inspeksi cacat injection molding dengan pembelajaran mendalam diwakili Ha dan Jeong (2021), yang menggabungkan CNN, edge computing, dan IIoT, lalu Bovo dkk. (2026) yang menguji sejumlah konfigurasi setup inspeksi dan menyoroti kendala pencahayaan di lapangan. Transfer learning untuk cacat tertentu dilaporkan El Ghadoui dkk. (2024) dan Zhou dkk. (2023), keduanya mencapai akurasi di rentang 90-94% walau dataset yang tersedia terbatas. Representasi visual pra-latih diwakili DINOv2 (Oquab dkk., 2024) yang menjadi penopang utama ekstraksi fitur. Terakhir, arsitektur pengambilan pengetahuan diwakili RAG (Lewis dkk., 2020) dan RRF (Cormack dkk., 2009) yang mendasari penyusunan rekomendasi berbasis dokumen.

## Paragraf 14

Rancangan ini berbeda dari studi sebelumnya pada tiga sisi. Hasilnya tidak berhenti di angka akurasi, melainkan mengubah keluaran model menjadi ketetapan mutu yang bisa ditelusuri jejaknya. Sistem juga membawa penjelasan berbasis aturan beserta rujukan pengetahuan proses, bukan sekadar label. Pengujiannya pun direncanakan pada dataset produksi nyata dari dua part dengan taksonomi lima kelas cacat yang dirumuskan bersama tim, bukan pada dataset publik. Studi terdahulu lazimnya berhenti pada pelaporan metrik model tanpa menyinggung bagaimana operator menerima dan memakai keputusan itu di lantai produksi.

## Paragraf 15

Kerangka pemikiran merangkai empat simpul yang saling bergantung. Titik tolaknya adalah persoalan nyata di lantai produksi, yakni pemeriksaan manual yang lamban, bergantung penilaian pribadi, dan tak meninggalkan jejak. Berikutnya tahap pengolahan data, mencakup audit integritas atas 2.234 citra produksi dan penyeragaman taksonomi lima kelas cacat serta satu kelas OK. Lapisan keputusan lalu menerjemahkan hasil klasifikasi menjadi skor dan verdict yang terlacak aturannya. Simpul penutup berupa antarmuka dan dashboard tempat operator dan supervisor menerima keputusan beserta rekapitulasinya, lalu seluruh rangkaian dinilai melalui metrik klasifikasi, uji kegunaan antarmuka, dan pemeriksaan konsistensi angka. Alur tersebut digambarkan pada Gambar 2.1.
