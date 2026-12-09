# Desain Data dan ETL

Capstone DABI CAMP Batch 5 | Topik: Kemiskinan dan kualitas SDM antar kab/kota di Indonesia | Kelompok: [NAMA_KELOMPOK]

Semua angka target di dokumen ini sudah diuji dari file mentah kalian. Angka yang belum bisa dihitung ditulis `[CEK DATA]`.

## 1. Keputusan yang dipakai

| Hal | Keputusan | Alasan singkat |
|---|---|---|
| Topik | Kemiskinan dan kualitas SDM antar kab/kota (pendidikan dan kesehatan) | Studi kasus topik sebelumnya sudah ada. Bidang di brief tetap Kemiskinan dan Pemerataan Kesejahteraan. |
| Data SDM | RLS, UHH, dan IPM kab/kota 2026 (BPS, metode baru, seri Long Form SP2020) | Tersedia di level kab/kota, sama dengan P0. Jangan dicampur dengan seri IPM lain. |
| TPT | Agustus 2026 utama, Februari 2026 pembanding | Paling baru. Kolom "Tahunan" kosong semua. |
| PDRB per kapita | ADHB utama, ADHK pembanding | Satu tahun saja, jadi tidak perlu menghilangkan efek harga antar tahun. ADHK tetap disimpan. |
| Database | Tidak ada. Pentaho baca CSV, tulis CSV | Keputusan tim. |
| Papua ganda | Pertahankan baris di provinsi baru | File penduduk memuat nama Papua dua kali. File RLS, UHH, dan IPM menulis "-" pada baris provinsi lama. Keduanya dibuang. |
| Papua dalam analisis | Semua analisis kab/kota dilaporkan dengan dan tanpa Papua | Nilai Papua banyak yang ekstrem dan bisa menggeser hasil. "Papua" = `kelompok_wilayah = Papua` (6 provinsi, 42 kab/kota). |
| Alias | `Kotabaru` menjadi `Kota Baru`, ditambah enam variasi lain yang sudah ada di `alias_wilayah_v2.csv` | Tujuh nama di file RLS, UHH, dan IPM berbeda dari nama di file P0. Semuanya sudah tercakup. Tidak ada baris alias baru. |
| Deadline internal | Rabu, 16 Des 2026 | Cadangan 2 hari sebelum 18 Des 23:59 WIB. |
| Nama repo | `dabi-capstone-kemiskinan-sdm` | Pendek, huruf kecil, mudah diketik. |

Akibat tanpa database: folder `02_ddl` dan `04_sql_analisis` di struktur repo tidak dipakai. Script SQL (deliverable 8) dituliskan "tidak digunakan" di laporan. Struktur repo yang disarankan:

```
dabi-capstone-kemiskinan-sdm/
  README.md
  .gitignore
  00_dokumentasi/        README, kamus data, desain data dan ETL, data governance
  01_data_mentah/        delapan CSV BPS asli + README sumber dan syarat pakai
  02_etl/                .ktr, .kjb, alias_wilayah_v2.csv, ref_kelompok_wilayah.csv, kettle.properties.contoh
  03_dataset_olahan/     dm_kabkot.csv, dm_provinsi.csv, ref_nasional.csv; subfolder stg, log, analisis
  04_dashboard/          mockup PDF, .twbx, tautan Tableau Public
  05_screenshot/         bukti proses per langkah
```

## 2. Model data

Tanpa database, "lapisan" menjadi folder dan file CSV. Alur satu arah:

```
01_data_mentah (8 CSV)  ->  stg_*.csv  ->  clean_*.csv  ->  dm_*.csv (untuk Tableau)
```

Nomor file mentah: file 1 penduduk, 2 luas, 3 kemiskinan (P0), 4 TPT, 5 PDRB, 6 rata-rata lama sekolah (RLS), 7 umur harapan hidup (UHH), 8 indeks pembangunan manusia (IPM).

| Lapisan | File | Isi | Grain |
|---|---|---|---|
| stg | stg_penduduk_kabkot, stg_kemiskinan_kabkot, stg_kemiskinan_prov, stg_pdrb, stg_tpt, stg_luas, stg_sdm_kabkot, stg_sdm_prov | Hasil baca mentah: header dibuang, tipe dikonversi, provinsi diturunkan ke baris kab/kota, nama distandarkan | satu baris per wilayah per file |
| clean | clean_kabkot | Penduduk, P0, RLS, UHH, dan IPM sudah di-join, 514 baris | kab/kota |
| dm | dm_kabkot | Tabel analisis kab/kota | kab/kota (514) |
| dm | dm_provinsi | Tabel analisis provinsi, berisi PDRB, TPT, luas, nilai SDM resmi provinsi, dan ringkasan kab/kota | provinsi (38) |
| dm | ref_nasional | Baris INDONESIA dari file 1, 2, 4, 5, 6, 7, 8 sebagai pembanding | satu baris per indikator |
| ref | ref_kelompok_wilayah | 38 provinsi ke 7 kelompok wilayah (Sumatera, Jawa, Bali dan Nusa Tenggara, Kalimantan, Sulawesi, Maluku, Papua). Buatan tim, bukan dari BPS. Tulis begitu di laporan. | provinsi |

Kunci join:
- Provinsi: `provinsi` (UPPER, TRIM, lewat alias). Nama baku: `KEPULAUAN RIAU`, `KEPULAUAN BANGKA BELITUNG`, `DI YOGYAKARTA`, `PAPUA BARAT DAYA`.
- Kab/kota: kunci komposit `provinsi` + `kabkot`. Jangan pakai nama kab/kota saja. Alasannya: 26 nama Papua muncul dua kali di file penduduk (dan sebagai baris "-" di file 6 sampai 8), dan ada pasangan seperti `Bandung` / `Kota Bandung`, `Bima` / `Kota Bima` yang mudah tertukar kalau kolom jenis dibuang.

Di Tableau, `dm_kabkot` dan `dm_provinsi` dihubungkan lewat relationship pada kolom `provinsi`. Jangan korelasikan variabel provinsi (PDRB, TPT, luas) dengan P0 di level kab/kota. RLS, UHH, dan IPM adalah variabel kab/kota, jadi boleh.

## 3. Kamus data

### 3.1 dm_kabkot (514 baris)

| Kolom | Tipe | Isi | Asal |
|---|---|---|---|
| kabkot_key | teks | `PROVINSI\|Nama Kab/Kota` | turunan |
| provinsi | teks | nama baku, huruf besar | file 1, 3, 6, 7, 8 + alias |
| kabkot | teks | nama baku | file 1, 3, 6, 7, 8 + alias |
| jenis_wilayah | teks | Kabupaten atau Kota | turunan, lihat catatan |
| kelompok_wilayah | teks | 7 kelompok | ref_kelompok_wilayah |
| p0_persen | desimal | persentase penduduk miskin 2025 | file 3 |
| rls_2026 | desimal | rata-rata lama sekolah 2026 (tahun), metode baru | file 6 |
| uhh_2026 | desimal | umur harapan hidup saat lahir 2026 (tahun), Long Form SP2020 | file 7 |
| ipm_2026 | desimal | indeks pembangunan manusia 2026, Long Form SP2020 | file 8 |
| penduduk_total_2026 | integer | jumlah penduduk 2026 | file 1 |
| penduduk_0_14 | integer | jumlah kelompok 0-4, 5-9, 10-14 | file 1 |
| penduduk_15_64 | integer | jumlah kelompok 15-19 sampai 60-64 | file 1 |
| penduduk_65_plus | integer | jumlah kelompok 65-69, 70-74, 75+ | file 1 |
| est_penduduk_miskin | integer | `ROUND(p0_persen / 100 * penduduk_total_2026)`. Perkiraan, bukan angka resmi. P0 2025 dikali penduduk 2026. | turunan |
| p0_provinsi_resmi | desimal | P0 baris provinsi dari file 3 | file 3 |
| selisih_p0_vs_prov_pp | desimal | `p0_persen - p0_provinsi_resmi`, dalam poin persentase | turunan |

Catatan `jenis_wilayah`: aturan "diawali `Kota `" menghasilkan 99 baris, padahal kota hanya 98. Penyebabnya `Kota Baru` di Kalimantan Selatan, yang sebenarnya kabupaten. Tambahkan pengecualian: Kota jika nama diawali `Kota ` dan nama bukan `Kota Baru`. Hasil yang harus keluar: 416 kabupaten dan 98 kota.

Penanda "rendah" (kuartil terendah RLS dan UHH), kelompok masalah, dan kelompok prioritas **tidak** dihitung di Pentaho. Orang 2 menghitungnya di analisis dan menyimpannya di `hasil_q2_kabkot.csv` (514 baris, kunci `kabkot_key`). Ambangnya dilaporkan di `hasil_q2_ringkasan.csv`.

Kolom opsional, boleh dipakai untuk tooltip: rasio ketergantungan = `(penduduk_0_14 + penduduk_65_plus) / penduduk_15_64 * 100`. Hitung di Tableau saja.

Ranking kab/kota (nasional dan dalam provinsi) serta nama kab/kota tertinggi dan terendah per provinsi dihitung di Tableau (RANK, LOD), bukan di Pentaho.

### 3.2 dm_provinsi (38 baris)

| Kolom | Tipe | Isi | Asal |
|---|---|---|---|
| provinsi | teks | nama baku | semua file provinsi |
| kelompok_wilayah | teks | 7 kelompok | ref_kelompok_wilayah |
| jumlah_kabkot | integer | jumlah kab/kota | hitung dari clean_kabkot |
| penduduk_total_2026 | integer | **jumlah dari kab/kota**, bukan baris provinsi di file 1 | hitung |
| est_penduduk_miskin | integer | jumlah est_penduduk_miskin kab/kota | hitung |
| p0_resmi_persen | desimal | P0 baris provinsi 2025 | file 3 |
| p0_tertimbang_persen | desimal | `est_penduduk_miskin / penduduk_total_2026 * 100` | hitung |
| p0_min_kabkot | desimal | P0 terendah antar kab/kota | hitung |
| p0_max_kabkot | desimal | P0 tertinggi antar kab/kota | hitung |
| rentang_p0_pp | desimal | `p0_max - p0_min` | hitung |
| p0_median_kabkot | desimal | median P0 kab/kota | hitung |
| p0_std_kabkot | desimal | simpangan baku P0 kab/kota | hitung |
| rls_resmi_2026 | desimal | RLS baris provinsi 2026 | file 6 |
| uhh_resmi_2026 | desimal | UHH baris provinsi 2026 | file 7 |
| ipm_resmi_2026 | desimal | IPM baris provinsi 2026 | file 8 |
| pdrb_pk_adhb_ribu_rp | desimal | PDRB per kapita harga berlaku 2025, sementara | file 5 |
| pdrb_pk_adhk_ribu_rp | desimal | PDRB per kapita harga konstan 2010 2025, sementara | file 5 |
| tpt_agustus_2026 | desimal | TPT Agustus 2026 | file 4 |
| tpt_februari_2026 | desimal | TPT Februari 2026 | file 4 |
| luas_km2 | desimal | luas wilayah | file 2 |
| jumlah_pulau | integer, boleh kosong | kosong untuk Papua Pegunungan (sumber menulis "–") | file 2 |
| kepadatan_per_km2 | desimal | `penduduk_total_2026 / luas_km2` | hitung |

Penduduk provinsi harus dihitung ulang karena baris PAPUA (4.656.334) dan PAPUA BARAT (1.242.005) di file 1 masih memuat kab/kota dari provinsi pemekaran. Hasil yang benar setelah dedup: PAPUA 1.086.454, PAPUA BARAT 596.461, PAPUA BARAT DAYA 645.544.

### 3.3 ref_nasional (satu baris per indikator)

Kolom: `indikator`, `nilai`, `satuan`, `tahun`, `sumber`. Isi dari baris INDONESIA: PDRB ADHB 83.747,73 dan ADHK 47.744,98 (ribu rupiah), TPT Februari 4,68 dan Agustus 4,75, luas 1.890.179,78 km2, jumlah pulau 17.380, penduduk 287.198.383, RLS 9,16 tahun, UHH 74,68 tahun, IPM 76,59 (RLS, UHH, dan IPM tahun 2026). P0 nasional tidak ada di file, jadi jangan ditulis dari ingatan. Kalau dibutuhkan, hitung tertimbang dari kab/kota dan beri label "hitungan tim, bukan angka resmi BPS". Kalau ingin angka resmi: `[CEK DATA]` dari tabel BPS lain.

## 4. Desain ETL Pentaho

Satu transformation per file (atau per kelompok file sejenis), satu transformation bersama untuk standardisasi nama, satu job yang menjalankan semuanya berurutan. Parameter path disimpan di `kettle.properties` (isi hanya path folder, tidak ada kredensial). Commit hanya `kettle.properties.contoh`.

Parameter: `${DIR_MENTAH}`, `${DIR_ETL}`, `${DIR_STG}`, `${DIR_OLAHAN}`.

Pengaturan umum di semua step Text file input:
- Encoding UTF-8, pemisah koma, tanda kutip `"`.
- Kolom angka: format `#.#`, simbol desimal `.`, pemisah ribuan `,`. Atur eksplisit supaya hasilnya sama di komputer berlokal Indonesia.
- Kolom tipe teks untuk nilai yang mengandung "-" atau "–" dibaca sebagai String dulu, lalu diganti ke kosong dengan Value Mapper, lalu dikonversi.

| Kode | Nama | Alur step | Keluaran | Dikerjakan |
|---|---|---|---|---|
| M01 | map_standardisasi_nama (sub-transformation) | Mapping input, Modified Java Script Value (TRIM, spasi ganda dirapikan, UPPER untuk provinsi), Stream lookup ke `alias_wilayah_v2.csv` (cari dengan `jenis` + `variasi_nama` setelah di-UPPER untuk provinsi), Modified Java Script Value (pakai nama asli kalau tidak ketemu), Mapping output | nama_baku | Orang 1 (dipakai T01. Transformation lain memuat langkah yang sama langsung) |
| T01 | stg_penduduk | Text file input (lewati **4** baris atas, 18 kolom), Filter rows: baris `INDONESIA` diarahkan ke `stg_nasional_penduduk.csv` (satu baris, dipakai T09), Modified Java Script Value (lihat 4.1), Filter rows `is_prov`: Y keluar ke tabel provinsi (dibuang), N lanjut, Mapping M01 (provinsi dan kab/kota), Select values (rename, tipe Integer), Text file output | stg_penduduk_kabkot.csv (540 baris), stg_nasional_penduduk.csv (1 baris) | Orang 1 |
| T02 | stg_kemiskinan | Text file input (lewati **3** baris), Modified Java Script Value (sama), pencarian alias langsung di dalam transformation (Modified Java Script Value merapikan nama, Stream lookup ke `alias_wilayah_v2.csv` dengan `jenis` + `variasi_nama`, nama asli dipakai bila tidak ketemu), Filter rows pecah dua: baris provinsi ke `stg_kemiskinan_prov.csv` (38 baris), baris kab/kota ke `stg_kemiskinan_kabkot.csv` (514). Tanpa memanggil M01 | stg_kemiskinan_kabkot.csv (514), stg_kemiskinan_prov.csv (38) | Orang 1 |
| T03 | stg_pdrb | Text file input (lewati **4** baris), pencarian alias langsung di dalam transformation (Modified Java Script Value merapikan nama, Stream lookup ke `alias_wilayah_v2.csv` dengan `jenis` + `variasi_nama`, nama asli dipakai bila tidak ketemu), Filter rows pisahkan `INDONESIA`, Select values (2 kolom angka, Number), Text file output | stg_pdrb.csv (38), stg_nasional_pdrb.csv (INDONESIA, untuk T09) | Orang 1 |
| T04 | stg_tpt | Text file input (lewati **4** baris), kolom Tahunan tidak dibawa ke keluaran, pencarian alias langsung di dalam transformation (Modified Java Script Value merapikan nama, Stream lookup ke `alias_wilayah_v2.csv` dengan `jenis` + `variasi_nama`, nama asli dipakai bila tidak ketemu), pisahkan INDONESIA, Number | stg_tpt.csv (38), stg_nasional_tpt.csv | Orang 1 |
| T05 | stg_luas | Text file input (lewati **1** baris, nama kolom diisi manual, semua String), Filter rows `ibu_kota = 'NaN'` (membuang baris catatan kaki dan baris kosong), Modified Java Script Value (luas ke Number, tanda `–` pada jumlah pulau menjadi kosong lalu Integer), pencarian alias langsung di dalam transformation (Modified Java Script Value merapikan nama, Stream lookup ke `alias_wilayah_v2.csv` dengan `jenis` + `variasi_nama`, nama asli dipakai bila tidak ketemu), (menangani `Papua Barat Daya1`), pisahkan INDONESIA, Text file output | stg_luas.csv (38), stg_nasional_luas.csv | Orang 1 |
| T11 | stg_sdm | Tiga Text file input (RLS, UHH, IPM; lewati **3** baris atas; kolom `nama_asal` dan nilai, tanda `-` dibaca kosong), Filter rows pisahkan `INDONESIA` (diberi konstanta indikator, disimpan ke `stg_nasional_sdm.csv`), Modified Java Script Value (skrip 4.1), baris kab/kota bernilai kosong ke `log_dibuang_sdm.csv` (26 baris per indikator), Stream lookup pada `provinsi_asal` dan `nama_asal` menggabungkan RLS, UHH, dan IPM, pencarian alias langsung di dalam transformation (Modified Java Script Value merapikan nama, Stream lookup ke `alias_wilayah_v2.csv` dengan `jenis` + `variasi_nama`, nama asli dipakai bila tidak ketemu), Filter rows `is_prov`: Y ke aliran provinsi, N ke aliran kab/kota. Output | stg_sdm_kabkot.csv (514), stg_sdm_prov.csv (38), stg_nasional_sdm.csv (3), log_dibuang_sdm.csv (78) | Orang 1 |
| T06 | clean_kabkot | Text file input x3 (penduduk, kemiskinan, sdm), Sort rows (kunci: provinsi, kabkot), Merge Join **FULL OUTER** penduduk dengan kemiskinan, Filter rows tiga arah: (a) kedua sisi ada ke aliran utama, (b) hanya penduduk ke `log_dibuang_penduduk.csv` (semua log ditulis ke `03_dataset_olahan/log`), (c) hanya kemiskinan ke `log_tidak_cocok_kemiskinan.csv`. Lalu Merge Join **FULL OUTER** hasilnya dengan `stg_sdm_kabkot`, Filter rows tiga arah: (a) kedua sisi ada, (b) hanya clean ke `log_tanpa_sdm.csv`, (c) hanya sdm ke `log_sdm_tidak_cocok.csv`. Modified Java Script Value (jenis_wilayah, est_penduduk_miskin, penduduk per kelompok umur), Text file output | clean_kabkot.csv (514), empat file log | Orang 1 |
| T07 | dm_provinsi | Text file input clean_kabkot, Group by provinsi (count, sum penduduk, sum est miskin, min, max, median, standard deviation P0), Merge Join (LEFT OUTER) dengan stg_kemiskinan_prov, stg_sdm_prov, stg_pdrb, stg_tpt, stg_luas, ref_kelompok_wilayah (masing-masing diurutkan), Modified Java Script Value (rentang, p0_tertimbang, kepadatan), Select values, Text file output | dm_provinsi.csv (38) | Orang 1 |
| T08 | dm_kabkot | Text file input clean_kabkot, Stream lookup ke dm_provinsi (ambil p0_resmi_persen dan kelompok_wilayah), Modified Java Script Value selisih_p0_vs_prov_pp, kabkot_key, Select values (urutan kolom sesuai kamus), Text file output | dm_kabkot.csv (514) | Orang 1 |
| T09 | ref_nasional | Text file input lima file `stg_nasional_*.csv` (penduduk dari T01, PDRB dari T03, TPT dari T04, luas dari T05, sdm dari T11), Row Normaliser (kolom menjadi baris indikator), Add constants (satuan, tahun, sumber), Text file output | ref_nasional.csv | Orang 2 |
| T10 | validasi | Text file input dm_*, Group by (count, sum), Filter rows terhadap angka target di bagian 5, Write to log, Abort bila gagal | validasi_hasil.csv | Orang 2 |
| J00 | job_utama.kjb | Start, T03, T04, T05, T11, T01, T02 (boleh paralel), T06, T07, T08, T09, T10, Success. Tiap transformation diberi "Abort job on failure" aktif. | semua | Orang 1 |

Urutan pengerjaan: Orang 1 mengerjakan M01, T01, T02, lalu T03, T04, T05, dan T11 (diambil dari Orang 2 pada 9 Des 2026 supaya T06 sampai T08 tidak menunggu), kemudian T06, T07, T08, dan J00. Orang 2 mengerjakan T09 dan T10 serta analisis. T06 menunggu T01, T02, dan T11. T07 menunggu T03 sampai T05 dan T11. T10 menunggu dm_kabkot dan dm_provinsi dari Orang 1. Orang 4 bisa menyiapkan README sumber BPS, tautan tabel, dan kamus data di laporan.

Catatan pelaksanaan: sub-transformation M01 hanya dipanggil dari T01. Pemanggilan M01 dari T02 membuat baris kab/kota berhenti tanpa pesan error (cabang tulis 0 baris), jadi T02 sampai T05 dan T11 memuat pencarian alias yang sama langsung di dalam transformation. Aturan dan hasilnya sama dengan M01. Semua log (`log_*.csv`) ditulis ke `03_dataset_olahan/log`. Path di `kettle.properties` ditulis dengan garis miring `/`.

### 4.1 Skrip carry-forward provinsi (Modified Java Script Value)

Start script:

```javascript
var prov_now = "";
```

Transformation script (kolom masukan `nama_asal`):

```javascript
var nm = trim(nama_asal);
var is_prov = (nm == nm.toUpperCase()) ? "Y" : "N";
if (is_prov == "Y") { prov_now = nm; }
var provinsi_asal = prov_now;
```

Aturan "huruf besar semua = provinsi" sudah diuji: tepat 38 baris terdeteksi di file 1, 3, 6, 7, dan 8, tidak ada kab/kota yang tertangkap. Output fields: `is_prov` (String), `provinsi_asal` (String).

Urutan baris wajib dipertahankan. Jangan memakai "Change number of copies to start" lebih dari 1, dan jangan menaruh Sort rows sebelum step ini. Di file 6 sampai 8, baris `INDONESIA` ada di akhir. Pisahkan lebih dulu dengan Filter rows.

### 4.2 Alias

Pakai `alias_wilayah_v2.csv`. Dua baris yang ditambahkan sebelumnya dibanding file lama:

```
kabkot,penduduk,Kotabaru,Kota Baru
provinsi,luas,PAPUA BARAT DAYA1,PAPUA BARAT DAYA
```

File 6, 7, dan 8 memakai tujuh variasi nama kab/kota yang berbeda dari file P0. Ketujuhnya sudah ada di `alias_wilayah_v2.csv` (kolom `sumber` = `penduduk`):

| Nama di file 6, 7, 8 | Nama baku |
|---|---|
| Kota Makasar | Kota Makassar |
| Maluku Tenggara Barat / Kepulauan Tanimbar | Maluku Tenggara Barat |
| Mamuju Utara / Pasangkayu | Mamuju Utara |
| Toba Samosir / Toba | Toba Samosir |
| Kep. Seribu | Kepulauan Seribu |
| Kotabaru | Kota Baru |
| Pangkajene dan Kepulauan | Pangkajene Dan Kepulauan |

Stream lookup (di M01 dan di pencarian alias langsung) mencari dengan `jenis` + `variasi_nama` dan tidak memakai kolom `sumber`, jadi tidak perlu baris alias baru. Jangan menambah baris dengan `variasi_nama` yang sama, karena kunci lookup menjadi ganda.

Baris berjenis `pasar` dari topik lama tidak terpakai. Boleh dibiarkan. Stream lookup di Pentaho membedakan huruf besar kecil, karena itu nama provinsi di-UPPER dulu sebelum lookup, dan baris alias provinsi memakai huruf besar.

## 5. Validasi yang harus lulus (angka target)

| # | Pemeriksaan | Target |
|---|---|---|
| 1 | Baris stg_penduduk_kabkot | 540 |
| 2 | Baris stg_kemiskinan_kabkot | 514 |
| 3 | Baris clean_kabkot dan dm_kabkot | 514 |
| 4 | `log_dibuang_penduduk.csv` | 26 baris, semua provinsi PAPUA atau PAPUA BARAT |
| 5 | `log_tidak_cocok_kemiskinan.csv` | 0 baris |
| 6 | Total penduduk dm_kabkot | 287.198.383, sama dengan baris INDONESIA di file 1 |
| 7 | Penduduk PAPUA, PAPUA BARAT, PAPUA BARAT DAYA | 1.086.454, 596.461, 645.544 |
| 8 | jenis_wilayah | 416 Kabupaten, 98 Kota |
| 9 | dm_provinsi | 38 baris, tidak ada nama kosong atau ganda |
| 10 | PDRB, TPT, luas | masing-masing 38 provinsi cocok, tidak ada kunci kosong |
| 11 | Jumlah luas 38 provinsi | 1.890.179,83 km2 vs baris INDONESIA 1.890.179,78 (selisih pembulatan, toleransi 0,1) |
| 12 | Kolom kosong yang wajar | hanya jumlah_pulau Papua Pegunungan |
| 13 | Banding: jumlah kab/kota dm_provinsi | total 514 |
| 14 | Banding: p0_tertimbang_persen vs p0_resmi_persen | catat selisih per provinsi, tidak harus nol. Alasan selisih: tahun penduduk beda, metode resmi BPS beda. |
| 15 | Baris `stg_sdm_kabkot` | 514 |
| 16 | `log/log_dibuang_sdm.csv` | 78 baris (26 per indikator), semua provinsi PAPUA (20) atau PAPUA BARAT (6) |
| 17 | `log_tanpa_sdm.csv` dan `log_sdm_tidak_cocok.csv` | masing-masing 0 baris |
| 18 | `stg_sdm_prov` dan nilai SDM provinsi di `dm_provinsi` | 38 baris, tidak ada yang kosong |
| 19 | rls_2026, uhh_2026, ipm_2026 di `dm_kabkot` | tidak ada nilai kosong dan tidak ada "-" |
| 20 | Banding: nilai kab/kota vs nasional | catat rentang min dan maks tiap indikator, dan bandingkan dengan RLS, UHH, IPM nasional di `ref_nasional`. Hanya untuk dibaca, tidak ada target |

Nilai acuan untuk uji cepat setelah join: ACEH RLS 10,26, UHH 73,63, IPM 76,87 (baris provinsi). Simeulue RLS 10,42, UHH 70,12, IPM 72,73.

## 6. Mockup dashboard

Mockup lama dibuat untuk topik sebelumnya dan **tidak berlaku**. Orang 3 membuat mockup baru. Ringkasan pemetaan pertanyaan ke halaman:

| Halaman | Alur cerita | Pertanyaan | Visual utama |
|---|---|---|---|
| 1 Gambaran | Context, Problem | Konteks (peringkat P0), Q4 | KPI, peta provinsi dengan pilihan P0, RLS, atau UHH, bar peringkat provinsi |
| 2 SDM dan kemiskinan | Analysis | Q1, Q3 | scatter RLS vs P0 dan UHH vs P0 per kab/kota, garis ambang kuartil terendah, pilihan dengan atau tanpa Papua |
| 3 Kelompok masalah | Analysis | Q2, Q5 | bar rata-rata P0 per kelompok, tabel ambang dan jumlah kab/kota, scatter PDRB dan TPT vs P0 (38 provinsi) |
| 4 Prioritas | Insight, Recommendation | Q4 | tabel kab/kota prioritas, bar estimasi penduduk miskin, panel insight dan rekomendasi |

Larangan yang diikuti mockup: tidak ada grafik garis atau tren, tidak ada peta kab/kota (pakai bar peringkat atau scatter).

## 7. Risiko yang perlu dites lebih awal

1. **Peta provinsi baru di Tableau.** Tableau Public punya daftar wilayah bawaan yang belum tentu memuat Papua Selatan, Papua Tengah, Papua Pegunungan, dan Papua Barat Daya. Tes sekarang: buat peta dengan `provinsi` sebagai Geographic Role (State/Province, Country: Indonesia). Kalau empat provinsi itu tidak muncul, ada dua jalan: (a) peta simbol dengan kolom `lat`, `lon` per provinsi yang diisi tim dari sumber yang bisa diverifikasi, ditandai `[CEK DATA]` sampai terisi, atau (b) ganti peta dengan bar peringkat dan treemap. Jangan menunda tes ini sampai minggu terakhir.
2. **Median di Pentaho Group by.** Opsi median hanya ada di versi tertentu. Kalau tidak ada, hitung p0_median_kabkot di Tableau (`{FIXED [provinsi] : MEDIAN([p0_persen])}`) dan hapus kolomnya dari dm_provinsi.
3. **Lokal Indonesia.** Kalau angka desimal terbaca ribuan di Pentaho (45770.4 menjadi 457704), atur ulang simbol desimal di field, bukan di sistem operasi.
4. **Papua memengaruhi hasil.** Kab/kota Papua hanya 42 dari 514, tetapi porsinya di kuartil terendah RLS dan UHH jauh lebih besar. Semua hasil kab/kota dihitung dua kali: dengan dan tanpa Papua. Ambang kuartil dilaporkan untuk kedua versi.
5. **Kelompok kecil.** Kelompok "rendah di keduanya" bisa berisi sedikit kab/kota. Laporkan jumlah kab/kota tiap kelompok di samping rata-ratanya, dan jangan menarik kesimpulan dari rata-rata tanpa jumlahnya.
6. **IPM tidak independen.** IPM disusun dari UHH, harapan lama sekolah, RLS, dan pengeluaran per kapita `[CEK DATA: definisi BPS]`. Pakai IPM hanya sebagai pembanding, bukan bukti terpisah.
