"""
analisis.py  -  Analisis Q1 sampai Q5 dan konteks (Tugas Orang 2)

Letakkan di: 03_dataset_olahan/analisis/analisis.py
Membaca HANYA: dm_kabkot.csv dan dm_provinsi.csv (folder 03_dataset_olahan)
Menyimpan semua hasil sebagai CSV di folder yang sama dengan skrip ini.

Catatan tahun data (kamus_data.md):
  P0 dan PDRB = 2025 | penduduk, TPT, RLS, UHH, IPM = 2026
Korelasi hanya hipotesis: bukan sebab akibat dan bisa dua arah.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

OLAH = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent

# ---------------------------------------------------------------- nama kolom
P0, RLS, UHH, IPM = "p0_persen", "rls_2026", "uhh_2026", "ipm_2026"
EST, POP = "est_penduduk_miskin", "penduduk_total_2026"
P0_PROV = "p0_resmi_persen"
ADHB, ADHK = "pdrb_pk_adhb_ribu_rp", "pdrb_pk_adhk_ribu_rp"
TPT = "tpt_agustus_2026"

CAT_KAB = ("P0 tahun 2025; RLS, UHH, IPM tahun 2026 (selisih tahun). "
           "Korelasi bukan sebab akibat dan bisa dua arah.")
CAT_PROV = ("P0 dan PDRB tahun 2025; TPT tahun 2026 (selisih tahun). "
            "n kecil (38 atau 32 provinsi). Korelasi bukan sebab akibat.")
LABEL_NAS = "hitungan tim, bukan angka resmi BPS"

KELOMPOK = ["rendah_di_keduanya", "rendah_di_salah_satu", "tidak_rendah_di_keduanya"]
KEL_MAP = {2: KELOMPOK[0], 1: KELOMPOK[1], 0: KELOMPOK[2]}


def simpan(df, nama):
    df.to_csv(OUT / nama, index=False)
    print(f"  tersimpan: {nama}  ({len(df)} baris)")


# ------------------------------------------------------------- baca data
kab = pd.read_csv(OLAH / "dm_kabkot.csv")
prov = pd.read_csv(OLAH / "dm_provinsi.csv")

# nilai non-angka (misalnya "-") diubah jadi kosong supaya ketahuan di cek
for c in [P0, RLS, UHH, IPM, EST, POP]:
    kab[c] = pd.to_numeric(kab[c], errors="coerce")
for c in [P0_PROV, ADHB, ADHK, TPT, EST, POP]:
    prov[c] = pd.to_numeric(prov[c], errors="coerce")

papua_kab = kab["kelompok_wilayah"].astype(str).str.strip().str.lower().eq("papua")
papua_prov = prov["kelompok_wilayah"].astype(str).str.strip().str.lower().eq("papua")

print("Nilai kelompok_wilayah di dm_kabkot:")
print(kab["kelompok_wilayah"].value_counts().to_string())
print()

# ------------------------------------------------------------- sanity check
cek = []  # (pemeriksaan, target, hasil, lulus, kritis)


def catat(nama, target, hasil, ok, kritis=True):
    cek.append((nama, str(target), str(hasil), "Y" if ok else "N", kritis))


catat("Baris dm_kabkot", 514, len(kab), len(kab) == 514)
catat("kabkot_key unik", "0 duplikat", int(kab["kabkot_key"].duplicated().sum()),
      not kab["kabkot_key"].duplicated().any())
catat("Kab/kota tanpa Papua", 472, int((~papua_kab).sum()), int((~papua_kab).sum()) == 472)
catat("Baris dm_provinsi", 38, len(prov), len(prov) == 38)
catat("Provinsi tanpa Papua", 32, int((~papua_prov).sum()), int((~papua_prov).sum()) == 32)

kosong_kab = kab[[P0, RLS, UHH, IPM, EST, POP]].isna().sum().sum()
catat("Nilai kosong di kolom analisis dm_kabkot", 0, int(kosong_kab), kosong_kab == 0)
kosong_prov = prov[[P0_PROV, ADHB, ADHK, TPT, EST, POP]].isna().sum().sum()
catat("Nilai kosong di kolom analisis dm_provinsi", 0, int(kosong_prov), kosong_prov == 0)

est_kab = kab.groupby("provinsi")[EST].sum()
est_prov = prov.set_index("provinsi")[EST]
nama_sama = set(est_kab.index) == set(est_prov.index)
selisih_est = (est_kab - est_prov.reindex(est_kab.index)).abs().max() if nama_sama else np.nan
catat("Jumlah est_penduduk_miskin per provinsi sama dengan dm_provinsi",
      "selisih maks < 1", "nama provinsi beda" if not nama_sama else round(selisih_est, 4),
      nama_sama and selisih_est < 1, kritis=False)
catat("Total penduduk dm_kabkot", 287198383, int(kab[POP].sum()),
      int(kab[POP].sum()) == 287198383, kritis=False)

tabel_cek = pd.DataFrame(cek, columns=["pemeriksaan", "target", "hasil", "lulus", "kritis"])
print("=== SANITY CHECK ===")
print(tabel_cek.drop(columns="kritis").to_string(index=False))
print()
simpan(tabel_cek.drop(columns="kritis"), "hasil_sanity_check.csv")

if ((tabel_cek["lulus"] == "N") & tabel_cek["kritis"]).any():
    print("\nBERHENTI: ada pemeriksaan penting yang gagal (lihat baris lulus = N).")
    print("Kirim tampilan di atas ke Orang 1 / ke yang membantumu. Jangan ubah dm_* sendiri.")
    sys.exit(1)


# ------------------------------------------------------------- dua versi
def versi_kab():
    yield "dengan_papua", kab
    yield "tanpa_papua", kab[~papua_kab]


def versi_prov():
    yield "dengan_papua", prov
    yield "tanpa_papua", prov[~papua_prov]


def korelasi(d, x, y):
    d = d[[x, y]].dropna()
    sp = stats.spearmanr(d[x], d[y])
    pr = stats.pearsonr(d[x], d[y])
    return {"n": len(d), "spearman": sp[0], "p_spearman": sp[1],
            "pearson": pr[0], "p_pearson": pr[1]}


# ------------------------------------------------------------- P0 nasional
print("\n=== P0 nasional tertimbang ===")
rows = []
for cak, d in versi_kab():
    est, pop = d[EST].sum(), d[POP].sum()
    rows.append({"cakupan": cak, "n_kabkot": len(d), "est_penduduk_miskin": est,
                 "penduduk_total": pop, "p0_tertimbang_persen": est / pop * 100,
                 "label": LABEL_NAS, "catatan": CAT_KAB})
p0_nas = pd.DataFrame(rows)
print(p0_nas[["cakupan", "p0_tertimbang_persen"]].to_string(index=False))
simpan(p0_nas, "hasil_p0_nasional.csv")

# ------------------------------------------------------------- Q1
print("\n=== Q1 ===")
q1_rows, q1_kuartil = [], []
for cak, d in versi_kab():
    q1_rows.append({"cakupan": cak, "variabel_x": RLS, "variabel_y": P0,
                    **korelasi(d, RLS, P0), "catatan": CAT_KAB})
    d = d.assign(kuartil_rls=pd.qcut(d[RLS], 4, labels=["K1_RLS_terendah", "K2", "K3", "K4_RLS_tertinggi"]))
    g = (d.groupby("kuartil_rls", observed=True)
           .agg(n_kabkot=(P0, "size"), rls_min=(RLS, "min"), rls_maks=(RLS, "max"),
                p0_rata2=(P0, "mean"), p0_median=(P0, "median"))
           .reset_index())
    g.insert(0, "cakupan", cak)
    g["catatan"] = CAT_KAB
    q1_kuartil.append(g)
simpan(pd.DataFrame(q1_rows), "hasil_q1.csv")
simpan(pd.concat(q1_kuartil, ignore_index=True), "hasil_q1_kuartil.csv")


# ------------------------------------------------------------- Q2
def beri_tanda(d):
    """Ambang persentil ke-25 dihitung ulang di tiap versi."""
    a, b = d[RLS].quantile(0.25), d[UHH].quantile(0.25)
    d = d.copy()
    d["rendah_rls"] = (d[RLS] <= a).astype(int)
    d["rendah_uhh"] = (d[UHH] <= b).astype(int)
    d["kelompok"] = (d["rendah_rls"] + d["rendah_uhh"]).map(KEL_MAP)
    return d, a, b


TANDA = {cak: beri_tanda(d) for cak, d in versi_kab()}

print("\n=== Q2 ===")
dp, tp = TANDA["dengan_papua"][0], TANDA["tanpa_papua"][0]
q2k = kab[["kabkot_key"]].copy()
for suf, d in [("dp", dp), ("tp", tp)]:
    kecil = d[["kabkot_key", "rendah_rls", "rendah_uhh", "kelompok"]].rename(columns={
        "rendah_rls": f"rendah_rls_{suf}", "rendah_uhh": f"rendah_uhh_{suf}",
        "kelompok": f"kelompok_{suf}"})
    q2k = q2k.merge(kecil, on="kabkot_key", how="left")  # kolom _tp kosong untuk Papua
for c in ["rendah_rls_dp", "rendah_uhh_dp", "rendah_rls_tp", "rendah_uhh_tp"]:
    q2k[c] = q2k[c].astype("Int64")
q2k["catatan"] = CAT_KAB
simpan(q2k, "hasil_q2_kabkot.csv")

q2_rows = []
for cak, (d, a, b) in TANDA.items():
    for kel in KELOMPOK:
        s = d.loc[d["kelompok"] == kel, P0]
        q2_rows.append({
            "cakupan": cak, "kelompok": kel,
            "ambang_rls_p25": a, "ambang_uhh_p25": b,
            "n_kabkot": len(s), "total_kabkot_cakupan": len(d),
            "p0_rata2": s.mean(), "p0_median": s.median(),
            "peringatan": "kelompok kecil (n<30): jangan ditafsirkan berlebihan" if len(s) < 30 else "",
            "catatan": CAT_KAB})
q2_ring = pd.DataFrame(q2_rows)
simpan(q2_ring, "hasil_q2_ringkasan.csv")
for cak, g in q2_ring.groupby("cakupan"):
    print(f"  {cak}: jumlah tiga kelompok = {g['n_kabkot'].sum()} (harus {g['total_kabkot_cakupan'].iloc[0]})")

# ------------------------------------------------------------- Q3
print("\n=== Q3 ===")
pasangan = [
    (UHH, P0, "UHH vs P0"),
    (IPM, P0, "IPM vs P0 (hanya pembanding: IPM memuat RLS dan UHH)"),
    (RLS, UHH, "RLS vs UHH (melihat tumpang tindih)"),
]
q3_rows = []
for cak, d in versi_kab():
    for x, y, ket in pasangan:
        q3_rows.append({"cakupan": cak, "pasangan": ket, "variabel_x": x, "variabel_y": y,
                        **korelasi(d, x, y), "catatan": CAT_KAB})
simpan(pd.DataFrame(q3_rows), "hasil_q3.csv")

# ------------------------------------------------------------- Q4
print("\n=== Q4 (definisi usulan, diputuskan rapat G2) ===")
JML_KAB_PROV = kab.groupby("provinsi").size().rename("jumlah_kabkot_provinsi")
q4_pri, q4_prov = [], []
cat_q4 = CAT_KAB + " Definisi Q4 adalah usulan; diputuskan di rapat G2."
for cak, (d, a, b) in TANDA.items():
    p75 = d[P0].quantile(0.75)
    t = d[d[P0] > p75].copy()
    t["prioritas"] = (t["rendah_rls"] + t["rendah_uhh"]).map(
        {2: "Prioritas 1", 1: "Prioritas 2", 0: "P0 tinggi saja"})
    t = t.sort_values(EST, ascending=False)
    t.insert(0, "cakupan", cak)
    t.insert(1, "peringkat_beban", range(1, len(t) + 1))
    t["ambang_p0_p75"], t["ambang_rls_p25"], t["ambang_uhh_p25"] = p75, a, b
    t["catatan"] = cat_q4
    q4_pri.append(t[["cakupan", "peringkat_beban", "kabkot_key", "provinsi", "kabkot",
                     "kelompok_wilayah", P0, RLS, UHH, IPM, EST, POP,
                     "rendah_rls", "rendah_uhh", "prioritas",
                     "ambang_p0_p75", "ambang_rls_p25", "ambang_uhh_p25", "catatan"]])
    print(f"  {cak}: ambang P0 persentil 75 = {p75:.3f}; "
          f"P0 tinggi = {len(t)}; P1 = {(t['prioritas'] == 'Prioritas 1').sum()}; "
          f"P2 = {(t['prioritas'] == 'Prioritas 2').sum()}")

    t["est_prio12"] = t[EST].where(t["prioritas"].isin(["Prioritas 1", "Prioritas 2"]), 0)
    g = (t.groupby("provinsi")
           .agg(n_p0_tinggi=("kabkot_key", "size"),
                n_prioritas1=("prioritas", lambda s: int((s == "Prioritas 1").sum())),
                n_prioritas2=("prioritas", lambda s: int((s == "Prioritas 2").sum())),
                est_miskin_p0_tinggi=(EST, "sum"),
                est_miskin_prioritas12=("est_prio12", "sum"))
           .reset_index()
           .merge(JML_KAB_PROV.reset_index(), on="provinsi", how="left")
           .sort_values(["est_miskin_prioritas12", "est_miskin_p0_tinggi"], ascending=False))
    g["persen_kabkot_p0_tinggi"] = g["n_p0_tinggi"] / g["jumlah_kabkot_provinsi"] * 100
    g.insert(0, "cakupan", cak)
    g["catatan"] = cat_q4
    q4_prov.append(g)
simpan(pd.concat(q4_pri, ignore_index=True), "hasil_q4_prioritas.csv")
simpan(pd.concat(q4_prov, ignore_index=True), "hasil_q4_provinsi.csv")


# ------------------------------------------------------------- Q5 (provinsi)
print("\n=== Q5 (level provinsi) ===")


def pencilan_atas(d, col):
    """Pencilan atas aturan Tukey (Q3 + 1,5 x IQR) pada PDRB ADHB per kapita."""
    q1_, q3_ = d[col].quantile([0.25, 0.75])
    batas = q3_ + 1.5 * (q3_ - q1_)
    return d.loc[d[col] > batas, "provinsi"].tolist(), batas


pasangan5 = [
    (ADHB, P0_PROV, "PDRB ADHB vs P0 resmi (utama)"),
    (TPT, P0_PROV, "TPT Agustus vs P0 resmi (utama)"),
    (ADHK, P0_PROV, "PDRB ADHK vs P0 resmi (pembanding)"),
]
q5_rows = []
for cak, d in versi_prov():
    keluar, batas = pencilan_atas(d, ADHB)
    print(f"  {cak}: pencilan PDRB ADHB (batas {batas:,.0f}): {', '.join(keluar) or '-'}")
    for skenario, dd in [("semua_provinsi", d), ("tanpa_pencilan", d[~d["provinsi"].isin(keluar)])]:
        for x, y, ket in pasangan5:
            q5_rows.append({
                "cakupan": cak, "skenario": skenario, "pasangan": ket,
                "variabel_x": x, "variabel_y": y, **korelasi(dd, x, y),
                "provinsi_dikeluarkan": "; ".join(keluar) if skenario == "tanpa_pencilan" else "",
                "ambang_pencilan_adhb": batas,
                "catatan": CAT_PROV + " PDRB tinggi di provinsi tambang atau pusat jasa "
                                      "tidak berarti sejahtera."})
simpan(pd.DataFrame(q5_rows), "hasil_q5.csv")

# ------------------------------------------------------------- Konteks
print("\n=== Konteks ===")
kp = []
for cak, d in versi_prov():
    t = d[["provinsi", "kelompok_wilayah", "jumlah_kabkot", P0_PROV, "p0_tertimbang_persen",
           "p0_min_kabkot", "p0_median_kabkot", "p0_max_kabkot", "rentang_p0_pp", "p0_std_kabkot"]].copy()
    t["selisih_tertimbang_vs_resmi_pp"] = t["p0_tertimbang_persen"] - t[P0_PROV]
    t.insert(0, "peringkat_p0", t[P0_PROV].rank(ascending=False, method="min").astype(int))
    t.insert(0, "cakupan", cak)
    t["catatan"] = "P0 tahun 2025. Peringkat dihitung ulang di tiap versi."
    kp.append(t.sort_values("peringkat_p0"))
simpan(pd.concat(kp, ignore_index=True), "hasil_konteks_provinsi.csv")

kk = []
kolom_kk = ["kabkot_key", "provinsi", "kabkot", "kelompok_wilayah", P0, RLS, UHH, IPM, EST]
for cak, d in versi_kab():
    for jenis, asc in [("tertinggi", False), ("terendah", True)]:
        t = d.sort_values(P0, ascending=asc).head(10)[kolom_kk].copy()
        t.insert(0, "peringkat", range(1, len(t) + 1))
        t.insert(0, "jenis", jenis)
        t.insert(0, "cakupan", cak)
        t["catatan"] = CAT_KAB
        kk.append(t)
simpan(pd.concat(kk, ignore_index=True), "hasil_konteks_kabkot.csv")

print("\nSELESAI. Semua hasil ada di folder:", OUT)
