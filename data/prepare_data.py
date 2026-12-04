import argparse
import csv
import re
import sys
from pathlib import Path

import pandas as pd

BULAN = {"januari": 1, "februari": 2, "maret": 3, "april": 4, "mei": 5, "juni": 6,
         "juli": 7, "agustus": 8, "september": 9, "oktober": 10, "november": 11,
         "desember": 12}
BARIS = {"total": "wisman", "jumlah (a+b+c)": "jumlah_abc", "lainnya": "lainnya"}


def _num(cell):
    """Ubah sel teks menjadi angka; '-' atau kosong menjadi NaN."""
    v = cell.strip().replace(" ", "")
    if v in ("", "-", "..."):
        return float("nan")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", v):  
        v = v.replace(".", "")
    return float(v.replace(",", "."))


def parse_file(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    # baris header = baris yang memuat >= 6 nama bulan
    hi = next(i for i, r in enumerate(rows)
              if sum(c.strip().lower() in BULAN for c in r) >= 6)
    header = rows[hi]
    
    years = [None] * len(header)
    for j in range(hi - 1, -1, -1):
        cand = rows[j]
        if any(re.fullmatch(r"(19|20)\d{2}", c.strip()) for c in cand):
            cur = None
            for k in range(len(header)):
                c = cand[k].strip() if k < len(cand) else ""
                if re.fullmatch(r"(19|20)\d{2}", c):
                    cur = int(c)
                years[k] = cur
            break
    records = {}
    for r in rows[hi + 1:]:
        if not r:
            continue
        label = r[0].strip().lower()
        if label not in BARIS:
            continue
        col = BARIS[label]
        for k, h in enumerate(header):
            m = BULAN.get(h.strip().lower())
            if m is None or years[k] is None or k >= len(r):
                continue
            key = pd.Timestamp(year=years[k], month=m, day=1)
            records.setdefault(key, {})[col] = _num(r[k])
    df = pd.DataFrame.from_dict(records, orient="index").sort_index()
    df.index.name = "tanggal"
    df["sumber_berkas"] = Path(path).name
    return df


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", default="data/wisman_bulanan_2008_2019.csv")
    ap.add_argument("--start", default="2008-01-01")
    ap.add_argument("--end", default="2019-12-01")
    a = ap.parse_args(argv)

    parts = [parse_file(p) for p in a.files]
    allp = pd.concat(parts).sort_index()
   
    dup = allp.index[allp.index.duplicated()].unique()
    for d in dup:
        vals = allp.loc[[d], "wisman"].dropna().unique()
        if len(vals) > 1:
            sys.exit(f"Nilai berbeda untuk {d:%Y-%m} di beberapa berkas: {vals}")
    allp = allp[~allp.index.duplicated(keep="first")]
    allp = allp.dropna(subset=["wisman"])

    sel = allp.loc[a.start:a.end].drop(columns="sumber_berkas")
    expected = pd.date_range(a.start, a.end, freq="MS")
    missing = expected.difference(sel.index)
    print(f"Bulan terbaca: {len(allp)} ({allp.index.min():%Y-%m} s.d. {allp.index.max():%Y-%m})")
    print(f"Jendela {a.start[:7]} s.d. {a.end[:7]}: {len(sel)} observasi; bulan hilang: {len(missing)}")
    if len(missing):
        print("  ", [f"{d:%Y-%m}" for d in missing])
    sel.reset_index().to_csv(a.out, index=False, date_format="%Y-%m-%d")
    print(f"Tersimpan: {a.out}")


if __name__ == "__main__":
    main()
