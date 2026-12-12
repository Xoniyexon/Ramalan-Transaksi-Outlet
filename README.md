# Ramalan Transaksi Outlet · IS389 Kelompok 2

Dashboard Streamlit mendemonstrasikan perencanaan shift dengan ramalan transaksi tujuh hari untuk SHOP001, SHOP002, dan SHOP003. Pengguna dapat memilih periode uji 3–9, 10–16, 17–23, atau 24–30 September 2025. Peramalan untuk tiap periode menggunakan riwayat sampai hari sebelum tanggal mulai.

- **Rencana Shift** menampilkan ramalan transaksi per shift, pola jam historis, serta unduhan CSV.
- **Evaluasi Model** membandingkan empat model anggota (Holt–Winters, Autoregresi Musiman, Random Forest, Ridge Regression) dan empat baseline. Grafik memperlihatkan transaksi aktual dan ramalan untuk pilihan outlet, periode, dan metode.

Rata-rata per outlet memiliki MAE per jam terendah pada validasi, sehingga dipakai di halaman Rencana Shift. Halaman ini memakai hasil yang telah dihitung dalam notebook. Setiap minggu yang tersedia merupakan simulasi historis. Untuk peramalan periode baru, tambahkan data transaksi dan jalankan ulang proses peramalan dengan titik awal baru. Untuk mengonversi volume transaksi menjadi jumlah staf, dibutuhkan data kapasitas layanan.

## Menjalankan di komputer sendiri

Buka terminal di folder yang berisi `app.py`, lalu jalankan:

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Menerbitkan melalui Streamlit Community Cloud

1. Unggah `app.py`, `dashboard_data.py`, `requirements.txt`, `.streamlit/config.toml`, dan seluruh folder `data/` ke satu repositori GitHub. Pertahankan struktur folder. Sertakan README sebagai panduan.
2. Masuk ke [Streamlit Community Cloud](https://share.streamlit.io/), pilih **Create app**, dan pilih repositori serta branch yang berisi berkas aplikasi.
3. Isi **Main file path** dengan `app.py`, lalu pilih **Deploy**.
4. Setelah aplikasi terbuka, coba setiap outlet, pindah periode, unduh CSV, dan bandingkan salah satu model dengan data aktual. Salin URL `*.streamlit.app` aktif untuk pengumpulan Week 13.

## Data yang dipakai aplikasi

- `data/forecast.csv` berisi aktual dan hasil peramalan transaksi per jam untuk empat periode uji tetap.
- `data/profile.csv` berisi pola historis hari dan jam dari riwayat sebelum awal setiap periode.
- `data/metrics.json` berisi hasil validasi dan pengujian serta pilihan metode.
- Pola dan hasil peramalan merupakan agregasi dari [Anonymous Transactional Dataset](https://doi.org/10.17632/kcgf45y24m.2), versi 2, Mendeley Data, CC BY 4.0. Peramalan dan evaluasi dapat ditelusuri di `IS389_FinalProject_Notebook_4_Model.ipynb`.
