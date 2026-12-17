# QYROQ WINDOW

[**Unduh qyroq.zip**](https://github.com/gunrflxtion/QYROQ-WINDOW/releases/download/v0.3.33-wsl.1/qyroq.zip) · [Panduan instalasi](BACA-DULU.txt) · [SHA-256](qyroq.zip.sha256)

Qyroq adalah aplikasi desktop untuk percakapan AI, pekerjaan proyek, dan otomasi berbasis izin. Paket **pratinjau Windows x64** menjalankan aplikasi Linux melalui WSL2 dan WSLg. Pengujian langsung di Windows 10 dan 11 masih diperlukan.

## Mulai menggunakan Qyroq

1. Unduh **qyroq.zip** dari bagian **Assets** pada rilis. Di iPhone, simpan ZIP di Files dan pindahkan ke PC Windows.
2. Ekstrak seluruh ZIP. Ikuti BACA-DULU.txt untuk menyiapkan Ubuntu-24.04 di WSL2, WSLg dan pustaka grafis. Target minimum Windows 10 build 19044 atau Windows 11 x64.
3. Jalankan Qyroq.cmd sebagai pengguna biasa. Pilih penyedia model dan ruang kerja sebelum memberi tugas. Peluncur menggunakan ~/Qyroq-Workspace di Ubuntu.
4. Mulai dengan tugas baca seperti merangkum README. Periksa jurnal dan hasil sebelum mengizinkan perubahan berkas.

## Fitur aplikasi

| Fitur | Kegunaan dan batas |
| --- | --- |
| Chat dan agen | Pisahkan riwayat per agen. Gunakan Stop untuk menghentikan pekerjaan dan Resume untuk melanjutkan berdasarkan jurnal. Periksa efek langkah terakhir sebelum mengulang. |
| Perencanaan | Perintah /team melibatkan Planner dan Reviewer. Setiap putaran tambahan dapat memakai kuota model. |
| Terminal, Open File dan Review | Jalankan perintah, buka berkas dan tinjau perubahan di lingkungan Linux. Perubahan di /mnt/c dapat memengaruhi berkas Windows. |
| Browser | Pilih sesi sementara atau profil Chromium per agen. Impor JSON menyimpan alamat situs dan ID ekstensi. Login tetap di browser asal. |
| Tab bersama | Ekstensi Qyroq Tab menyediakan pembacaan tab dengan persetujuan. Ekstensi perlu dipasang terpisah. Sambungan ke browser Windows belum terverifikasi. |
| Hybrid | Mengarahkan pekerjaan tertentu ke Cloud Shell, Codespaces atau Cloud Run sesuai konfigurasi. Berkas dan Git tetap lokal. Periksa izin, kuota dan biaya penyedia. |

## Progres dan bukti

- **Paket** — Binary Linux x64 dipakai kembali tanpa kompilasi ulang. Peluncur memeriksa SHA-256 sebelum menjalankan salinannya. Uji berkas rusak menghasilkan penolakan.
- **Linux** — Antarmuka berhasil dibuka. Pengujian workspace sebelumnya mencatat 139 lulus, 3 dilewati dan 0 gagal. Uji impor contoh menyimpan 5 dari 6 situs.
- **Simulasi** — Host Rust dan antarmuka tab bersama diuji memakai API browser simulasi. Kebijakan administrator menghalangi uji ekstensi langsung.
- **Belum terverifikasi** — Peluncuran WSLg di kedua versi Windows, otomasi aplikasi Windows, penyimpanan kredensial dan tugas cloud dengan akun nyata. Paket ini tidak menyertakan EXE native.

## Prioritas peningkatan

| Prioritas | Pekerjaan | Kriteria penerimaan |
| --- | --- | --- |
| P0 | Verifikasi Windows 10 dan 11 | Pada instalasi bersih masing-masing OS, buka Qyroq.cmd dari folder dengan spasi, uji chat, terminal, penyimpanan proyek dan pemulihan setelah restart. |
| P0 | Perbaiki penghentian tugas dan persetujuan | Uji kalkulator dan penyuntingan skrip. Setelah hasil terverifikasi, agen berhenti tanpa meminta izin lagi. Tindakan di luar cakupan tetap meminta izin. |
| P0 | Audit keamanan | Jalankan cargo audit dan cargo deny, tinjau temuan, serta pastikan kredensial tidak muncul di jurnal. |
| P1 | Stabilkan Hybrid dan browser | Uji sambungan ulang setelah restart, penghentian Codespace setelah tugas selesai dan pencabutan akses tab. Catat kegagalan tanpa mengulang efek samping. |
| P1 | Sederhanakan instalasi | Deteksi WSLg dan dependensi yang kurang sebelum membuka aplikasi. Tampilkan langkah pemulihan yang sesuai. |
| P2 | Versi Windows native | Port integrasi desktop, terminal, penyimpanan rahasia dan komunikasi antarproses. Uji installer bertanda tangan tanpa WSL. |
