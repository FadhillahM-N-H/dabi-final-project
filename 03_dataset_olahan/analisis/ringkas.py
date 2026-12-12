"""
ringkas.py - menampilkan hasil penting dari CSV hasil analisis dalam tabel ringkas.
Letakkan di folder 03_dataset_olahan/analisis, jalankan setelah analisis.py selesai.
Hanya membaca file hasil_*.csv, tidak mengubah apa pun.
"""
from pathlib import Path

import pandas as pd

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 50)
pd.set_option("display.max_colwidth", 60)
D = Path(__file__).resolve().parent


def tampil(judul, nama, kolom=None, per_cakupan=None):
    df = pd.read_csv(D / nama, dtype={"target": str, "hasil": str})
    if per_cakupan:
        df = df.groupby("cakupan", sort=False).head(per_cakupan)
    if kolom:
        df = df[kolom]
    print("\n" + "=" * 10, judul, f"[{nama}]")
    print(df.round(3).to_string(index=False))


tampil("SANITY CHECK", "hasil_sanity_check.csv")
tampil("P0 nasional tertimbang (hitungan tim, bukan angka resmi BPS)", "hasil_p0_nasional.csv",
       ["cakupan", "n_kabkot", "p0_tertimbang_persen"])
tampil("Q1 korelasi RLS vs P0", "hasil_q1.csv",
       ["cakupan", "n", "spearman", "p_spearman", "pearson", "p_pearson"])
tampil("Q1 P0 per kuartil RLS", "hasil_q1_kuartil.csv",
       ["cakupan", "kuartil_rls", "n_kabkot", "rls_min", "rls_maks", "p0_rata2", "p0_median"])
tampil("Q2 kelompok rendah RLS dan UHH", "hasil_q2_ringkasan.csv",
       ["cakupan", "kelompok", "ambang_rls_p25", "ambang_uhh_p25", "n_kabkot", "p0_rata2", "p0_median"])
tampil("Q3 korelasi", "hasil_q3.csv", ["cakupan", "pasangan", "n", "spearman", "pearson"])
tampil("Q4 prioritas (8 beban terbesar per cakupan)", "hasil_q4_prioritas.csv",
       ["cakupan", "peringkat_beban", "kabkot_key", "p0_persen", "rls_2026", "uhh_2026",
        "est_penduduk_miskin", "prioritas"], per_cakupan=8)
tampil("Q4 beban per provinsi (8 teratas per cakupan)", "hasil_q4_provinsi.csv",
       ["cakupan", "provinsi", "n_p0_tinggi", "n_prioritas1", "n_prioritas2",
        "est_miskin_prioritas12"], per_cakupan=8)
tampil("Q5 provinsi", "hasil_q5.csv",
       ["cakupan", "skenario", "pasangan", "n", "spearman", "p_spearman", "pearson", "p_pearson"])
tampil("Konteks: 10 kab/kota P0 tertinggi dan terendah (5 pertama tiap jenis)", "hasil_konteks_kabkot.csv",
       ["cakupan", "jenis", "peringkat", "kabkot_key", "p0_persen"])