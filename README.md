# Peramalan Kunjungan Wisatawan Mancanegara ke Indonesia

Tugas Individu Peramalan *Time Series*, mata kuliah Sains Manajemen, Departemen Ilmu Komputer dan Elektronika, FMIPA, Universitas Gadjah Mada.

| | |
|---|---|
| Nama | Ananda Auliya Rahma |
| NIM | 24/533691/PA/22608 |
| Laporan | [`laporan/Laporan_24533691PA22608_AnandaAuliya.pdf`](laporan/Laporan_24533691PA22608_AnandaAuliya.pdf) |
| Notebook | [`notebook/forecasting.ipynb`](notebook/forecasting.ipynb) |

Repositori ini membandingkan tiga kelompok metode untuk meramalkan jumlah kunjungan wisatawan mancanegara (wisman) bulanan ke Indonesia:

- **Statistik klasik:** naive, seasonal naive, moving average, *simple exponential smoothing* (SES), Holt, Holt-Winters, dan regresi tren.
- **ARIMA/SARIMA:** prosedur Box-Jenkins.
- **Soft computing:** MLP dan LSTM.

Data mencakup Januari 2008 sampai Desember 2019 (144 observasi bulanan).

## Struktur repositori

```
.
├── README.md
├── requirements.txt                  versi pustaka run final
├── data/
│   ├── raw/bps_wisman_<tahun>.csv    CSV asli unduhan BPS, 2008–2019
│   ├── prepare_data.py               skrip penggabung CSV BPS menjadi seri bulanan
│   └── wisman_bulanan_2008_2019.csv  data bersih yang dibaca notebook
├── notebook/
│   └── forecasting.ipynb             notebook lengkap beserta output eksekusinya
├── outputs/                          hasil run final notebook (Google Colab)
│   ├── figures/                      semua gambar (01–16)
│   ├── metrik_uji.csv                MAE, RMSE, MAPE seluruh metode pada data uji
│   ├── ramalan_uji.csv               ramalan tiap metode per bulan data uji
│   ├── nn_runs.csv                   hasil per run MLP/LSTM (3 seed)
│   ├── *_tuning.csv                  hasil pemilihan hyperparameter
│   ├── sarima_*.csv                  kandidat, grid, dan interval ramalan SARIMA
│   ├── uji_stasioneritas.csv         hasil ADF dan KPSS
│   ├── koefisien_regresi.csv         koefisien regresi tren
│   ├── report_numbers.json           semua angka yang dikutip di laporan
│   └── env.txt                       versi pustaka saat run
└── laporan/
    └── Laporan_24533691PA22608_AnandaAuliya.pdf          laporan akhir
```

## Sumber data

Badan Pusat Statistik (BPS), tabel *Jumlah Kunjungan Wisatawan Mancanegara per bulan ke Indonesia Menurut Pintu Masuk, 2008 – sekarang*:
https://www.bps.go.id/id/statistics-table/2/MTE1MCMy/jumlah-kunjungan-wisatawan-mancanegara-ke-indonesia-menurut-pintu-masuk.html

Tabel diunduh per tahun (2008–2019) dalam format CSV dan disimpan apa adanya di `data/raw/`. Variabel yang dianalisis adalah baris **Total** (satuan: kunjungan). File `wisman_bulanan_2008_2019.csv` berisi kolom berikut:

| Kolom | Isi |
|---|---|
| `tanggal` | awal bulan (YYYY-MM-01) |
| `wisman` | total kunjungan wisman, variabel yang diramalkan |
| `jumlah_abc` | jumlah pintu udara, laut, dan darat |
| `lainnya` | baris "Lainnya" BPS (hanya terisi 2008–2016) |

Seri sengaja dihentikan pada Desember 2019 karena pandemi COVID-19 menimbulkan patahan struktural pada 2020–2022. 

## Protokol evaluasi

- Data dibagi secara kronologis tanpa pengacakan:
  - latih: 115 bulan (2008-01 s.d. 2017-07);
  - uji: 29 bulan (2017-08 s.d. 2019-12), yaitu 20% observasi terakhir.
- Parameter dan *hyperparameter* hanya dipilih dari data latih, dengan 24 bulan terakhirnya sebagai *hold-out* validasi.
- Normalisasi untuk jaringan saraf di-*fit* pada data latih saja.
- Semua metode meramalkan 29 bulan sekaligus dari titik asal yang sama (Juli 2017), tanpa memakai nilai aktual data uji.
- MLP dan LSTM masing-masing dijalankan 3 kali (seed 1, 2, 3), dan error yang dilaporkan adalah rata-ratanya.
- Tahap 5b di notebook (MLP/LSTM dengan representasi stasioner) adalah analisis **post-hoc**. Analisis ini dibuat setelah hasil uji diketahui dan tidak dipakai untuk memilih metode terbaik.

## Isi notebook

| Bagian notebook | Tahapan tugas | Bagian laporan |
|---|---|---|
| Tahap 1: Eksplorasi Data | Eksplorasi data dan pembagian data | 1–2 |
| Tahap 2: Metode Statistik Klasik | Naive, MA, SES, Holt/Holt-Winters, regresi tren | 3.2 |
| Tahap 3: ARIMA/SARIMA | Box-Jenkins dan diagnostik Ljung-Box | 3.3 |
| Tahap 4: Soft Computing | MLP dan LSTM, 3 run per model | 3.4 |
| Tahap 5: Evaluasi dan Perbandingan | Tabel MAE/RMSE/MAPE dan grafik | 4.1–4.3 |
| Tahap 5b: Analisis Post-hoc | Representasi stasioner | 4.4 |
| Tahap 6: Ringkasan | Interpretasi manajerial | 5 |

## Ringkasan hasil (data uji, 2017-08 s.d. 2019-12)

| Metode | MAE | RMSE | MAPE |
|---|---:|---:|---:|
| Moving average (n = 2) | 107.137 | 133.415 | 8,00% |
| Naive (baseline) | 112.297 | 138.388 | 9,05% |
| SES (α = 0,431) | 115.590 | 143.245 | 8,54% |
| Regresi log-linear + dummy musiman | 163.152 | 188.567 | 12,13% |
| LSTM (rata-rata 3 run) | 232.659 | 263.332 | 17,06% |
| Holt-Winters aditif | 313.544 | 362.513 | 24,21% |
| SARIMA(2,1,0)(0,1,1)₁₂ | 338.026 | 397.709 | 25,91% |
| MLP (rata-rata 3 run) | divergen | divergen | 21.625,69% |

Tabel lengkap 14 metode ada di `outputs/metrik_uji.csv`.

Metode yang direkomendasikan adalah **SES**, dengan MAE sebagai ukuran error utama untuk keputusan kapasitas layanan kedatangan internasional. Model yang meneruskan tren (Holt, Holt-Winters, SARIMA) melakukan *overforecast*, karena pertumbuhan melambat tajam setelah titik pembagian data (2018–2019).

## Cara menjalankan

### Google Colab (cara yang dipakai untuk run final)

1. Buka `notebook/forecasting.ipynb` di Colab, pilih runtime **CPU**.
2. Sediakan data dengan salah satu cara berikut:
   - unggah `data/wisman_bulanan_2008_2019.csv` ke panel *Files*; atau
   - isi variabel `DATA_URL` dengan URL raw file tersebut di repositori ini:
     `https://raw.githubusercontent.com/<user>/<repo>/main/data/wisman_bulanan_2008_2019.csv`
3. Jalankan *Runtime → Restart session and run all*. Durasinya sekitar 55–60 menit, sebagian besar untuk penyetelan MLP/LSTM. Biarkan tab tetap terbuka sampai selesai.
4. Semua hasil tersimpan di folder `outputs/` dan dikemas menjadi `outputs.zip`.

### Lokal

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd notebook
jupyter nbconvert --to notebook --execute forecasting.ipynb --output forecasting_lokal.ipynb
```

Notebook membaca data dari `../data/` secara otomatis. Hasil run lokal ditulis ke `notebook/outputs/`. Folder `outputs/` di akar repositori adalah salinan hasil run final di Colab yang dikutip laporan.

### Membangun ulang data dari CSV BPS (opsional)

```bash
python data/prepare_data.py data/raw/*.csv --out data/wisman_bulanan_2008_2019.csv
```

## Reprodusibilitas

- Seed Python `random`, NumPy, dan TensorFlow ditetapkan.
- TensorFlow dipaksa berjalan di CPU dengan operasi deterministik.
- Dua run berturut-turut di Colab menghasilkan angka jalur utama yang identik.
- Versi pustaka tercatat di `requirements.txt` dan `outputs/env.txt` (Python 3.13, TensorFlow 2.21.0, statsmodels 0.15.0).

## Laporan

PDF laporan ada di `laporan/`.

## Penggunaan AI

Pernyataan penggunaan asisten AI dicantumkan di akhir laporan, sesuai ketentuan tugas.
