# Kamus Data

Capstone DABI CAMP Batch 5 | Topik: Kemiskinan dan kualitas SDM antar kab/kota di Indonesia

Sumber tabel: BPS, diolah tim. Tahun data: P0 dan PDRB 2025, penduduk, TPT, RLS, UHH, dan IPM 2026, luas 2025.

Kolom "Asal" memakai nomor file mentah: file 1 penduduk, file 2 luas wilayah, file 3 kemiskinan (P0), file 4 TPT, file 5 PDRB per kapita, file 6 rata-rata lama sekolah (RLS), file 7 umur harapan hidup (UHH), file 8 indeks pembangunan manusia (IPM). File 6 sampai 8 memakai metode baru, seri Long Form SP2020.

## 1. dm_kabkot (514 baris)

| Kolom | Tipe | Isi | Asal |
|---|---|---|---|
| kabkot_key | teks | `PROVINSI\|Nama Kab/Kota` | turunan |
| provinsi | teks | nama baku, huruf besar | file 1, 3, 6, 7, 8 + alias |
| kabkot | teks | nama baku | file 1, 3, 6, 7, 8 + alias |
| jenis_wilayah | teks | Kabupaten atau Kota | turunan, lihat catatan |
| kelompok_wilayah | teks | 7 kelompok | ref_kelompok_wilayah |
| p0_persen | desimal | persentase penduduk miskin 2025 | file 3 |
| rls_2026 | desimal | rata-rata lama sekolah 2026 (tahun) | file 6 |
| uhh_2026 | desimal | umur harapan hidup saat lahir 2026 (tahun) | file 7 |
| ipm_2026 | desimal | indeks pembangunan manusia 2026 | file 8 |
| penduduk_total_2026 | integer | jumlah penduduk 2026 | file 1 |
| penduduk_0_14 | integer | jumlah kelompok 0-4, 5-9, 10-14 | file 1 |
| penduduk_15_64 | integer | jumlah kelompok 15-19 sampai 60-64 | file 1 |
| penduduk_65_plus | integer | jumlah kelompok 65-69, 70-74, 75+ | file 1 |
| est_penduduk_miskin | integer | `ROUND(p0_persen / 100 * penduduk_total_2026)`. Perkiraan, bukan angka resmi. P0 2025 dikali penduduk 2026. | turunan |
| p0_provinsi_resmi | desimal | P0 baris provinsi dari file 3 | file 3 |
| selisih_p0_vs_prov_pp | desimal | `p0_persen - p0_provinsi_resmi`, dalam poin persentase | turunan |

Catatan `jenis_wilayah`: aturan "diawali `Kota `" menghasilkan 99 baris, padahal kota hanya 98. Penyebabnya `Kota Baru` di Kalimantan Selatan, yang sebenarnya kabupaten. Tambahkan pengecualian: Kota jika nama diawali `Kota ` dan nama bukan `Kota Baru`. Hasil yang harus keluar: 416 kabupaten dan 98 kota.

Penanda "rendah" (kuartil terendah RLS dan UHH), kelompok masalah, dan kelompok prioritas tidak dihitung di Pentaho. Orang 2 menghitungnya di analisis dan menyimpannya di `hasil_q2_kabkot.csv` (514 baris, kunci `kabkot_key`). Ambangnya dilaporkan di `hasil_q2_ringkasan.csv`.

Kolom opsional, boleh dipakai untuk tooltip: rasio ketergantungan = `(penduduk_0_14 + penduduk_65_plus) / penduduk_15_64 * 100`. Hitung di Tableau saja.

Ranking kab/kota (nasional dan dalam provinsi) serta nama kab/kota tertinggi dan terendah per provinsi dihitung di Tableau (RANK, LOD), bukan di Pentaho.

## 2. dm_provinsi (38 baris)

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

## 3. ref_nasional (satu baris per indikator)

Kolom: `indikator`, `nilai`, `satuan`, `tahun`, `sumber`. Isi dari baris INDONESIA: PDRB ADHB 83.747,73 dan ADHK 47.744,98 (ribu rupiah), TPT Februari 4,68 dan Agustus 4,75, luas 1.890.179,78 km2, jumlah pulau 17.380, penduduk 287.198.383, RLS 9,16 tahun, UHH 74,68 tahun, IPM 76,59 (RLS, UHH, dan IPM tahun 2026). P0 nasional tidak ada di file, jadi jangan ditulis dari ingatan. Kalau dibutuhkan, hitung tertimbang dari kab/kota dan beri label "hitungan tim, bukan angka resmi BPS". Kalau ingin angka resmi: `[CEK DATA]` dari tabel BPS lain.
