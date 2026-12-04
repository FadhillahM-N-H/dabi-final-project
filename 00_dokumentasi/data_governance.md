# Catatan Data Governance

Capstone DABI CAMP Batch 5 | Topik: Kemiskinan dan kualitas SDM antar kab/kota di Indonesia | Kelompok: [NAMA_KELOMPOK]

Catatan ini memuat enam poin dari brief. Draf ini dibuat dari keputusan desain data dan perlu diperiksa Orang 4 sebelum masuk laporan. Tautan tabel dan syarat pakai data BPS belum diverifikasi, jadi ditulis `[CEK DATA]`.

## 1. Periode dan cakupan

Persentase penduduk miskin (P0) dan PDRB per kapita memakai data 2025. Jumlah penduduk, tingkat pengangguran terbuka (TPT, Februari dan Agustus), rata-rata lama sekolah (RLS), umur harapan hidup (UHH), dan indeks pembangunan manusia (IPM) memakai data 2026. Luas wilayah memakai data 2025. Cakupan analisis adalah 38 provinsi dan 514 kabupaten/kota dalam satu periode per indikator, tanpa data tren.

## 2. Kualitas dan keterbatasan

- PDRB per kapita 2025 berstatus sementara. Tahun antar tabel tidak seragam: P0 dan PDRB 2025, sedangkan RLS, UHH, IPM, penduduk, dan TPT 2026. Selisih satu tahun antara P0 dan data SDM harus disebut di setiap hasil.
- PDRB, TPT, dan luas hanya tersedia di level provinsi, jadi nilainya menempel ke semua kab/kota di provinsi yang sama dan tidak boleh dikorelasikan dengan P0 kab/kota. RLS, UHH, dan IPM tersedia di level kab/kota.
- Hubungan pendidikan, kesehatan, dan kemiskinan bisa berjalan dua arah (pendidikan dan kesehatan memengaruhi pendapatan, dan kemiskinan membatasi akses pendidikan dan kesehatan). Data satu tahun tidak bisa memisahkan arahnya. Hasil dibaca sebagai hubungan, bukan sebab akibat.
- Hasil sangat dipengaruhi kab/kota di Papua (42 dari 514 kab/kota), karena banyak nilai Papua yang ekstrem. Semua analisis kab/kota dilaporkan dengan dan tanpa Papua, termasuk ambang kuartil.
- Ambang "rendah" (kuartil terendah RLS dan UHH) bersifat relatif terhadap 514 kab/kota ini. Itu bukan standar kebijakan.
- IPM disusun dari UHH, RLS, dan komponen lain `[CEK DATA: definisi BPS]`, sehingga tidak independen dari RLS dan UHH. IPM hanya dipakai sebagai pembanding.
- Hasil berlaku untuk wilayah, bukan untuk individu atau rumah tangga di dalamnya.
- Data hanya memuat P0, tanpa kedalaman dan keparahan kemiskinan (P1 dan P2). Karena hanya satu periode, laporan tidak membahas perubahan antar waktu.
- File RLS, UHH, dan IPM memakai seri metode baru (Long Form SP2020). Jangan dicampur dengan seri lain.
- Jumlah pulau kosong untuk Papua Pegunungan karena sumber menulis tanda strip. Kelompok wilayah (7 kelompok) adalah buatan tim, bukan dari BPS.

## 3. Transformasi

Nama wilayah distandarkan lewat tabel alias (misalnya `KEP. RIAU` menjadi `KEPULAUAN RIAU`, `Kotabaru` menjadi `Kota Baru`). Tujuh nama kab/kota di file RLS, UHH, dan IPM berbeda dari file P0 dan semuanya sudah ada di tabel alias. Pada file penduduk, 26 baris Papua ganda (provinsi lama dan baru) dibuang lewat join kunci provinsi dan kab/kota, dan baris yang dibuang dicatat di `log_dibuang_penduduk.csv`. Pada file RLS, UHH, dan IPM, 26 baris kab/kota Papua bernilai "-" (struktur sebelum pemekaran), dibuang dan dicatat di `log_dibuang_sdm.csv`. Tanda "-" dan "–" diubah menjadi kosong. Tipe data dikonversi, provinsi diturunkan ke baris kab/kota, lalu tabel digabung dan diagregasi ke level provinsi. Kolom turunan: jenis wilayah, kelompok umur, estimasi penduduk miskin, rentang P0, P0 tertimbang, dan kepadatan penduduk. Jumlah penduduk provinsi dihitung ulang dari kab/kota.

## 4. Data pribadi

Tidak ada data pribadi. Semua data berupa angka agregat per wilayah.

## 5. Penggunaan etis

Estimasi penduduk miskin dihitung tim dari P0 2025 dikali jumlah penduduk 2026. Angka ini perkiraan dan bukan angka resmi BPS, dan selalu diberi label "hitungan tim, bukan angka resmi BPS". Korelasi hanya ditulis sebagai hubungan dan bukan sebab akibat. Variabel provinsi (TPT, PDRB per kapita, luas) hanya dikorelasikan di level provinsi (n = 38). Daftar kab/kota prioritas dipakai untuk mendukung perencanaan, bukan untuk menstigma wilayah tertentu atau menilai kinerja pemerintah daerah.

## 6. Atribusi

Sumber data: Badan Pusat Statistik (BPS), diolah tim. Judul, tahun, tautan, dan tanggal akses tiap tabel dicatat di `01_data_mentah/README.md`. Tautan tabel `[CEK DATA]`. Syarat penggunaan data BPS `[CEK DATA]`.
