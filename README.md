⚡ E-Bike Market Intelligence Dashboard
Dashboard ini adalah aplikasi Business Intelligence sederhana berbasis **Streamlit** yang dirancang untuk menganalisis tren pasar sepeda listrik dan sepeda lipat. Aplikasi ini memungkinkan pengguna untuk memantau revenue, volume penjualan, dan persebaran harga secara real-time berdasarkan data CSV.

🚀 Fitur Utama
* **Premium UI/UX**: Tampilan gelap (Dark Mode) dengan background kustom dan tipografi modern menggunakan CSS Injection.
* **Market Filtering**: Filter data secara dinamis berdasarkan:
    * Kategori (Sepeda Listrik/Lipat).
    * Segmen Harga (Entry, Mid, Premium).
    * Nama Toko.
    * Rentang Harga & Rating Minimal.
* **Visualisasi Data**:
    * **Metric Cards**: Ringkasan Total Revenue, Unit Terjual, dan Rata-rata Harga.
    * **Scatter Chart**: Korelasi antara harga dan volume penjualan.
    * **Pie Chart**: Distribusi segmen pasar.
    * **Bar Charts**: Analisis pendapatan per segmen dan top 10 toko terbaik.
* **Top Sellers Gallery**: Galeri visual otomatis yang menampilkan 10 produk terlaris berdasarkan filter.

🛠️ Teknologi yang Digunakan

* **Python**: Bahasa pemrograman utama.
* **Streamlit**: Framework untuk membangun web dashboard.
* **Pandas**: Untuk pengolahan dan pembersihan data.
* **Plotly Express**: Untuk chart interaktif.
* **Requests & Base64**: Untuk penanganan gambar lokal dan URL.

## 📂 Struktur Folder
```text
.
├── app.py              # File utama aplikasi Streamlit
├── data/               # Folder tempat menyimpan file CSV (sepeda listrik.csv, dll)
├── assets/             # Folder untuk gambar background (Foto Sepeda Listrik.webp)
└── README.md           # Dokumentasi proyek
