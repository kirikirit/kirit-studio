# Kirit Studio · FrameClean

[Mulai di Google Colab](https://colab.research.google.com/github/kirikirit/kirit-studio/blob/main/tools/frameclean/FrameClean.ipynb)

Di iPhone, buka tautan di Safari dan masuk ke Google. Jalankan sel 01 untuk memilih video SDR, 02 untuk membandingkan cuplikan, lalu 03 untuk mengunduh hasil. Ulangi 02 setelah mengubah pengaturan. Jika pilihan berkas tidak tampil, coba tampilan situs desktop. Notebook juga bisa dibuka dari Drive dengan Google Colaboratory. Notebook memuat seluruh mesin tanpa perlu mengunduh skrip tambahan.

Video masuk ke runtime Colab. Simpan hasil sebelum sesi berakhir. Unggahan besar membutuhkan banyak memori. Gunakan CLI lokal untuk file besar atau pribadi.

## Komputer

Python 3.9+ dan FFmpeg dengan ffprobe, libx264, hqdn3d, deband, deflicker dan unsharp di PATH. Tanpa paket pip.

```sh
python3 frameclean.py input.mov cek.mp4 --target 1080 --preview
python3 frameclean.py input.mov reels.mp4 --target 1080
python3 frameclean.py input.mov bersih.mp4 --target source --profile light --flicker --detail 0
python3 frameclean.py input.mov besar.mp4 --target 2x --profile off --detail 0
python3 frameclean.py --help
```

Gunakan nama keluaran baru. MP4 H.264 SDR 8-bit dengan trek audio pertama dalam AAC bila tersedia. Subtitle, trek tambahan dan metadata asli tidak dijamin ikut tersimpan. Simpan sumber asli.

- Target angka menetapkan sisi pendek ke 720, 1080, 1440 atau 2160 piksel, termasuk mengecilkan sumber yang lebih besar. Rasio tampilan dipertahankan dengan pembulatan ke piksel genap. Untuk 9:16, 2160 menghasilkan 2160 × 3840. Gunakan source untuk pembersihan saja.
- Lanczos memperbesar tanpa model generatif. Tidak memulihkan detail yang hilang. Profil light mengurangi noise spasial dan temporal. Balanced dan strong juga memperhalus gradasi berpita. Kurangi kekuatan jika detail kulit, air atau daun terlihat luntur.
- Flicker meratakan perubahan terang global selama lima frame. Matikan saat ada kilat, transisi, atau potongan adegan. Tidak memperbaiki anatomi, objek yang berubah bentuk atau kamera goyang.
- Detail mengatur penajaman secara terpisah. Turunkan jika timbul garis putih di tepi. CRF 17 adalah awal yang baik. Pratinjau memakai encoder lebih cepat sehingga kompresi akhir dapat sedikit berbeda.
- Alat ini menangani artefak visual dan tidak menjamin hasil tertentu dari detektor AI. Gunakan sumber SDR. Deteksi HDR berdasarkan tag tidak mencakup semua format.
