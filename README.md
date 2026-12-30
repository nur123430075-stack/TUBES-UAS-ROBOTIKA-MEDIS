# TUBES-UAS-ROBOTIKA-MEDIS
Dokumentasi Tugas Besar UAS Robotika Medis - Night Patrol &amp; Emergency Bot Menggunakan ROS 2

> **Mata Kuliah:** Robotika Medis  
> **Dosen Pengampu:** Muhammad Wildan Gifari, Ph.D.  
> **Program Studi:** Teknik Biomedis  

Sistem simulasi robot patroli pengawas dan keamanan koridor rumah sakit berbasis **ROS 2**. Robot dapat berjalan dalam mode **patroli *looping* otomatis** mengelilingi 5 zona rawan (Lobi, IGD, Farmasi, Parkir, dan Ruang Server/Oksigen) serta menerima perintah **override DARURAT** dari petugas untuk langsung menghentikan rute reguler dan meluncur ke lokasi insiden dengan kecepatan lebih tinggi.

---

## 1. Profil Anggota Kelompok

| No | Nama Lengkap | NIM | Peran |
| :- | :----------- | :-- | :---- |
| 1 | Nur Halimah | 123430075 | **Ketua Kelompok & Perancangan Sistem ROS 2:** Instalasi & konfigurasi environment ROS 2 (`pixi`), perancangan arsitektur sistem, pembuatan seluruh node (`pos_keamanan_node`, `patroli_node`, `log_keamanan_node`), visualisasi Tkinter, serta pengujian sistem hingga berjalan penuh |
| 2 | Riya Dwi Sioni | 123430036 | **Dokumentasi GitHub:** Penyusunan deskripsi sistem, arsitektur komunikasi, dan perapihan README.md |
| 3 | Triya Wulandari | 123430024 | **Dokumentasi GitHub:** Pengumpulan, penataan aset *screenshot* pengujian (`docs/`), dan dokumentasi hasil log |
| 4 | Ulfah Zakiyah Saadah | 123430057 | **Dokumentasi GitHub:** Penyusunan analisis kendala & solusi, kesimpulan, saran, dan referensi pada README.md |

---

## 2. Pengenalan Proyek & Arsitektur Sistem

### A. Latar Belakang
Lingkungan rumah sakit memiliki sejumlah area vital yang membutuhkan pengawasan keamanan dan operasional secara terus-menerus, terutama pada malam hari ketika jumlah petugas berjaga terbatas. Area seperti **Lobi**, **IGD**, **Farmasi**, **Parkir**, serta **Ruang Server/Oksigen** memiliki risiko keamanan dan urgensi yang berbeda. Pengawasan manual rentan terhadap keterlambatan respons ketika terjadi keadaan darurat di salah satu zona saat petugas sedang berada di titik lain.

Oleh karena itu, proyek **Night Patrol & Emergency Bot** dirancang sebagai simulasi sistem robot patroli otonom berbasis **ROS 2 (Robot Operating System 2)** yang mampu melakukan patroli rutin secara *looping* otomatis sekaligus menerima interupsi (**override DARURAT**) secara *real-time* dari pos keamanan untuk segera menuju lokasi insiden.

### B. Tujuan Proyek
1. Mengimplementasikan arsitektur komunikasi **Publisher–Subscriber** pada ROS 2 menggunakan Python (`rclpy`) dan tipe pesan standar `std_msgs/msg/String`.
2. Membangun sistem kendali terdistribusi yang terdiri dari **3 node** saling terhubung melalui 2 topik berbeda (`/perintah_patroli` dan `/laporan_keamanan`).
3. Mensimulasikan mekanisme **prioritas/interupsi darurat** (*emergency override*) di mana robot menghentikan rute patroli reguler dan langsung meluncur ke zona insiden dengan kecepatan lebih tinggi.
4. Menyediakan antarmuka visualisasi berbasis **Tkinter** dan pencatatan log keamanan *real-time* lengkap dengan stempel waktu (`HH:MM:SS`) sebagai bukti audit aktivitas patroli.

### C. Arsitektur Komunikasi & Spesifikasi Node
Sistem bekerja dengan pola alur data satu arah berantai (*chained pub-sub*):

```text
[/pos_keamanan_node] ──(/perintah_patroli)──▶ [/patroli_node] ──(/laporan_keamanan)──▶ [/log_keamanan_node]
```

| Nama Node | File Program | Peran ROS 2 | Topik Terkait | Fungsi Utama |
| :--- | :--- | :--- | :--- | :--- |
| `/pos_keamanan_node` | `pos_keamanan_node.py` | Publisher | `/perintah_patroli` | Menerima input *keyboard* dari petugas keamanan dan mengirimkan instruksi kontrol (`MODE:PATROLI`, `MODE:JEDA`, `MODE:PULANG`, atau `DARURAT:<ZONA>`). |
| `/patroli_node` | `patroli_node.py` | Subscriber & Publisher | `/perintah_patroli` (Sub), `/laporan_keamanan` (Pub) | Memproses logika navigasi, menghitung pergerakan & jarak menuju target, merender simulasi kura-kura di **Tkinter**, serta mempublikasikan laporan status keamanan. |
| `/log_keamanan_node` | `log_keamanan_node.py` | Subscriber | `/laporan_keamanan` | Mencatat dan menampilkan seluruh laporan kondisi (**AMAN** / **WASPADA**) secara *real-time* di terminal lengkap dengan waktu kejadian. |

1. **`pos_keamanan_node.py` (Publisher / Kontrol Pos Keamanan)**
   - Berperan sebagai antarmuka input *keyboard* bagi petugas di pos keamanan.
   - Mempublikasikan perintah kontrol ke topik **`/perintah_patroli`** (`std_msgs/msg/String`).
   - Mendukung perintah: `MODE:PATROLI`, `MODE:JEDA`, `MODE:PULANG`, serta `DARURAT:<ZONA>`.

2. **`patroli_node.py` (Subscriber + Publisher + Visualisasi Kura-Kura)**
   - Berlangganan (*subscribe*) perintah dari topik **`/perintah_patroli`**.
   - Menggerakkan agen kura-kura pada antarmuka grafis **Tkinter** (pengganti `turtlesim` di environment `pixi` Windows) lengkap dengan jejak pergerakan, label zona, dan indikator warna status (hijau saat patroli normal, merah saat mode darurat).
   - Mengirimkan laporan status keamanan beserta koordinat/aktivitas secara otomatis ke topik **`/laporan_keamanan`** (`std_msgs/msg/String`).

3. **`log_keamanan_node.py` (Subscriber / Monitor Log Real-Time)**
   - Berlangganan (*subscribe*) laporan dari topik **`/laporan_keamanan`**.
   - Menampilkan seluruh riwayat status keamanan (**AMAN** / **WASPADA**) secara *real-time* di terminal lengkap dengan stempel waktu (`HH:MM:SS`).


### D. Mekanisme Kerja Sistem (Mode Patroli vs Mode Darurat)
- **Mode Patroli Loop (`MODE:PATROLI`):**  
  Agen bergerak secara otomatis mengelilingi 5 zona secara berurutan (`LOBI` → `IGD` → `FARMASI` → `PARKIR` → `SERVER/OKSIGEN`) dan kembali ke awal (*looping*). Kecepatan gerak normal adalah **0.18 satuan/siklus**, tempurung kura-kura berwarna **hijau**, jejak berwarna **biru muda**, dan setiap titik yang selesai diperiksa dilaporkan sebagai **`AMAN`**.
- **Mode Darurat / Override (`DARURAT:<ZONA>`):**  
  Saat petugas menekan **`D`** dan memilih zona insiden (`1–5`), sistem langsung memotong rute patroli reguler. Tempurung dan jejak kura-kura berubah menjadi **merah**, kecepatan meningkat menjadi **0.28 satuan/siklus** (sekitar 55% lebih cepat), dan status dilaporkan sebagai **`WASPADA`**. Setelah tiba di lokasi darurat, robot berhenti (*JEDA*) untuk menunggu instruksi lanjutan.
- **Mode Jeda (`MODE:JEDA`):**  
  Menghentikan pergerakan agen pada koordinat saat ini dan mengirimkan laporan **`WASPADA`** ke pos keamanan.
- **Mode Pulang (`MODE:PULANG`):**  
  Mengarahkan agen kembali menuju titik pusat **`POS` `(5.0, 5.0)`** untuk bersiaga (*standby*) dengan laporan **`AMAN`**.

### E. Daftar Koordinat Zona Rumah Sakit
Area simulasi dipetakan pada bidang koordinat **10 × 10**:

| Nama Zona | Koordinat (X, Y) | Urutan Patroli | Keterangan |
| :-------- | :--------------- | :------------: | :--------- |
| `POS` | `(5.0, 5.0)` | Titik Pusat | Posisi awal (*spawn*) & *standby* petugas |
| `LOBI` | `(2.0, 2.0)` | 1 | Area akses keluar-masuk utama rumah sakit |
| `IGD` | `(8.0, 2.0)` | 2 | Instalasi Gawat Darurat (prioritas tinggi) |
| `FARMASI` | `(8.0, 8.0)` | 3 | Area penyimpanan obat dan perbekalan medis |
| `PARKIR` | `(2.0, 8.0)` | 4 | Area parkir kendaraan rawan di malam hari |
| `SERVER/OKSIGEN` | `(5.0, 9.0)` | 5 | Ruang infrastruktur IT & suplai oksigen sentral |

## 3. Langkah Instalasi & Pembuatan Package/Node

Pada bagian ini dijelaskan secara rinci spesifikasi lingkungan pengembangan, tahapan aktivasi ROS 2 di Windows menggunakan `pixi`, struktur serta pembuatan package `night_patrol_bot`, hingga peran teknis dari ketiga node Python yang membangun sistem.

---

### A. Spesifikasi Environment & Dependensi Sistem

Seluruh proses pengembangan dan pengujian dilakukan pada sistem operasi Windows dengan manajemen lingkungan terisolasi melalui **`pixi`** (`conda`-based environment) agar dependensi ROS 2 dapat berjalan tanpa konflik dengan Python bawaan sistem.

| Komponen | Spesifikasi / Path | Keterangan |
| :--- | :--- | :--- |
| **Sistem Operasi** | Microsoft Windows (`Version 10.0.26300.10251`) | Platform eksekusi utama |
| **Direktori ROS 2 (`pixi`)** | `C:\pixi2\ros2-windows` | Lokasi konfigurasi & *lockfile* `pixi` |
| **Environment ROS 2** | `pixi_ros2_lyrical` | Shell aktif ROS 2 setelah `pixi shell` |
| **Workspace Proyek** | `C:\ros2_ws` | Direktori root workspace `colcon` |
| **Direktori Package** | `C:\ros2_ws\src\night_patrol_bot` | Folder utama package `ament_python` |
| **Bahasa Pemrograman** | Python 3 | Bahasa implementasi seluruh node |
| **Library ROS 2** | `rclpy`, `std_msgs` | Komunikasi node & tipe pesan `String` |
| **Library Standar / GUI** | `tkinter`, `threading`, `math`, `datetime` | Visualisasi 2D, *concurrency*, kalkulasi jarak, & stempel waktu |
| **Editor Kode** | Notepad (Windows) | Digunakan agar sintaks `.py` tersimpan bersih tanpa karakter khusus CMD |

---

### B. Alur Tahapan Pembuatan Sistem

Berikut adalah alur kerja mulai dari aktivasi lingkungan hingga ketiga node siap dijalankan:

```text
[1. Buka CMD]
     │
     ▼
[2. Aktivasi pixi shell + CONDA_OVERRIDE_CUDA=12.8]
     │
     ▼
[3. Source Environment (call local_setup.bat)]
     │
     ▼
[4. Pembuatan / Penulisan 3 File Node via Notepad]
     ├── pos_keamanan_node.py   (Publisher Kontrol)
     ├── patroli_node.py        (Sub + Pub + GUI Tkinter)
     └── log_keamanan_node.py   (Subscriber Log Real-Time)
     │
     ▼
[5. Verifikasi Struktur Package (tree /F /A) & Build (colcon)]
```

---

### C. Persiapan & Aktivasi Environment ROS 2 (Wajib di Setiap Tab Terminal)

Setiap kali membuka jendela atau tab **Command Prompt (CMD)** baru, variabel lingkungan ROS 2 belum otomatis termuat. Oleh karena itu, lakukan urutan perintah berikut pada **masing-masing tab terminal** sebelum menjalankan node:

```cmd
cd C:\pixi2\ros2-windows
set CONDA_OVERRIDE_CUDA=12.8
pixi shell
call local_setup.bat
```

**Penjelasan Tiap Baris Perintah:**
1. `cd C:\pixi2\ros2-windows` — Berpindah ke direktori instalasi proyek `pixi` ROS 2.
2. `set CONDA_OVERRIDE_CUDA=12.8` — Mengatur *override* versi CUDA agar resolusi lingkungan `conda`/`pixi` tetap berjalan mulus di Windows.
3. `pixi shell` — Masuk ke *virtual environment* **`pixi_ros2_lyrical`**. Prompt CMD akan berubah menjadi `(pixi_ros2_lyrical) C:\pixi2\ros2-windows>`.
4. `call local_setup.bat` — Memuat skrip konfigurasi ROS 2 sehingga library seperti `rclpy` dan `std_msgs` serta perintah `ros2` dapat dikenali.

### D. Pembuatan Package & Penulisan 3 File Node Python

Package `night_patrol_bot` berada di dalam workspace **`C:\ros2_ws\src\night_patrol_bot\`**. Seluruh logika sistem ditulis ke dalam **3 file node Python** di subfolder `C:\ros2_ws\src\night_patrol_bot\night_patrol_bot\` menggunakan **Notepad**:

```cmd
notepad C:\ros2_ws\src\night_patrol_bot\night_patrol_bot\pos_keamanan_node.py
notepad C:\ros2_ws\src\night_patrol_bot\night_patrol_bot\patroli_node.py
notepad C:\ros2_ws\src\night_patrol_bot\night_patrol_bot\log_keamanan_node.py
```

Penggunaan **Notepad** dipilih secara sengaja dibandingkan pembuatan file lewat perintah `echo` di CMD untuk menghindari pemotongan baris atau error akibat karakter khusus (`<`, `>`, `|`, tanda kutip).

#### Rincian Peran & Arsitektur Teknis Tiap File Node

| File Node | Nama Node ROS 2 | Peran Komunikasi | Topik Terkait | Mekanisme & Fitur Utama |
| :--- | :--- | :--- | :--- | :--- |
| `pos_keamanan_node.py` | `/pos_keamanan_node` | **Publisher** | Pub: `/perintah_patroli` | Membaca input interaktif petugas di terminal (`M`, `J`, `D`, `P`, `Q`), memvalidasi pilihan zona darurat (`1–5`), lalu mempublikasikan pesan string perintah (`MODE:PATROLI`, `MODE:JEDA`, `MODE:PULANG`, atau `DARURAT:<ZONA>`). |
| `patroli_node.py` | `/patroli_node` | **Subscriber & Publisher** | Sub: `/perintah_patroli`<br>Pub: `/laporan_keamanan` | Menerima perintah kontrol, menjalankan `rclpy.spin()` secara paralel bersama antarmuka grafis **Tkinter** (`threading`), menggerakkan simulasi agen kura-kura menuju koordinat zona (`math`), serta mengirimkan laporan status keamanan. |
| `log_keamanan_node.py` | `/log_keamanan_node` | **Subscriber** | Sub: `/laporan_keamanan` | Mendengarkan setiap pesan laporan masuk secara *real-time*, menambahkan stempel waktu (`HH:MM:SS` via `datetime`), dan mencetak riwayat kondisi (`AMAN` / `WASPADA`) di terminal. |

---

### E. Build Package (`colcon`) di Windows

Untuk memvalidasi struktur package di workspace ROS 2 Windows, proses *build* dilakukan tanpa opsi `--symlink-install` (untuk menghindari error hak akses *symbolic link* `[WinError 1314]` di Windows):

```cmd
cd C:\ros2_ws
colcon build --packages-select night_patrol_bot
```

> **Catatan Eksekusi:**  
> Mengingat keterbatasan wrapper `ros2 run` pada environment `pixi` Windows, pada tahap pengujian akhir ketiga node dieksekusi langsung menggunakan interpreter Python di dalam shell `pixi_ros2_lyrical` (`python <path_file>.py`), yang tetap terhubung penuh ke *graph* komunikasi ROS 2.

---

### F. Verifikasi Visual Tahap Instalasi & Inisialisasi Node

Setelah environment aktif dan `patroli_node.py` dijalankan untuk pertama kali, jendela antarmuka **Night Patrol Bot - Kura-Kura ROS2** akan terbuka pada kondisi *standby* di titik pusat **`POS`** (`MODE: JEDA | TARGET: POS`), menandakan instalasi `rclpy` dan `tkinter` telah berhasil.

![Aktivasi Pixi ROS2 & Tampilan Awal Node Patroli](docs/tampilan_awal_pos.png)

## 4. Cara Menjalankan Program & Pengujian Sistem

Sistem **Night Patrol & Emergency Bot** dijalankan menggunakan **3 tab Command Prompt (CMD)** secara bersamaan agar ketiga node dapat berkomunikasi secara *real-time* melalui topik ROS 2 (`/perintah_patroli` dan `/laporan_keamanan`).

---

### A. Persiapan Sebelum Menjalankan Node
Pastikan pada **setiap tab terminal (Tab 1, Tab 2, dan Tab 3)** sudah dilakukan aktivasi environment `pixi_ros2_lyrical` seperti pada Bagian 3.C:

```cmd
cd C:\pixi2\ros2-windows
set CONDA_OVERRIDE_CUDA=12.8
pixi shell
call local_setup.bat
```

---

### B. Urutan Menjalankan 3 Node (3 Tab Terminal)

| Urutan | Tab Terminal | Perintah Eksekusi | Tampilan / Output Awal |
| :-: | :--- | :--- | :--- |
| **1** | **Tab 1 — Visual Kura-Kura & Logika Patroli** (`patroli_node.py`) | `python C:\ros2_ws\src\night_patrol_bot\night_patrol_bot\patroli_node.py` | Jendela grafis **Night Patrol Bot - Kura-Kura ROS2** terbuka dengan agen berada di titik pusat **`POS`** (`MODE: JEDA \| TARGET: POS`). |
| **2** | **Tab 2 — Monitor Log Keamanan Real-Time** (`log_keamanan_node.py`) | `python C:\ros2_ws\src\night_patrol_bot\night_patrol_bot\log_keamanan_node.py` | Terminal menampilkan header `=== MONITOR LOG KEAMANAN REAL-TIME ===` dan menunggu laporan dari `patroli_node`. |
| **3** | **Tab 3 — Kontrol Pos Keamanan** (`pos_keamanan_node.py`) | `python C:\ros2_ws\src\night_patrol_bot\night_patrol_bot\pos_keamanan_node.py` | Terminal menampilkan menu interaktif `=== KONTROL POS KEAMANAN ===` dan siap menerima input `M/J/D/P/Q`. |

> **Catatan Urutan:** Disarankan menyalakan **Tab 1** dan **Tab 2** terlebih dahulu sebelum mengirim perintah dari **Tab 3** agar tidak ada laporan awal yang terlewat oleh monitor log.

---

### C. Panduan Kontrol Interaktif di Tab 3 (`pos_keamanan_node.py`)

| Tombol | Nama Perintah | Pesan ke `/perintah_patroli` | Respons pada Visual & Log Keamanan |
| :-: | :--- | :--- | :--- |
| **`M`** | Mulai Patroli Loop | `MODE:PATROLI` | Kura-kura berpatroli otomatis berurutan: `LOBI` → `IGD` → `FARMASI` → `PARKIR` → `SERVER/OKSIGEN` secara berulang (*looping*). Setiap pos selesai diperiksa dilaporkan **`AMAN`**. |
| **`D`** | **DARURAT (Override)** | `DARURAT:<ZONA>` | Sistem meminta input nomor zona (`1=LOBI`, `2=IGD`, `3=FARMASI`, `4=PARKIR`, `5=SERVER/OKSIGEN`). Rute reguler dipotong, agen langsung meluncur ke lokasi insiden, dan log melaporkan **`WASPADA`**. |
| **`J`** | Jeda (*Standby*) | `MODE:JEDA` | Menghentikan pergerakan agen pada koordinat saat ini dan menunggu perintah lanjutan. |
| **`P`** | Pulang ke `POS` | `MODE:PULANG` | Mengarahkan agen kembali menuju titik pusat **`POS`** dan melaporkan status **`AMAN`**. |
| **`Q`** | Keluar | — | Menghentikan dan menutup proses `pos_keamanan_node`. |

---

### D. Hasil Pengujian & Bukti Dokumentasi

Berikut adalah rangkaian pengujian yang telah dilakukan untuk memvalidasi komunikasi antar ketiga node:

#### 1. Output Kontrol Pos Keamanan (Tab 3)
Pada sesi pengujian, dilakukan skenario berurutan: memulai patroli *loop* (`M`), memanggil pulang ke pos (`P`), mengaktifkan *override* darurat ke **IGD** (`D` → `2`), kembali ke pos (`P`), lalu mengaktifkan *override* darurat ke **PARKIR** (`D` → `4`).

![Screenshot Kontrol Pos Keamanan](docs/kontrol_pos.png)

#### 2. Output Monitor Log Keamanan Real-Time (Tab 2)
Berikut adalah cuplikan log asli yang tercatat secara *real-time* selama pengujian berlangsung:

```text
=== MONITOR LOG KEAMANAN REAL-TIME ===
Menunggu laporan dari patroli_node...

 AMAN | Memulai patroli loop menuju LOBI
 AMAN | Cek pos LOBI selesai (kondisi aman)
 AMAN | Cek pos IGD selesai (kondisi aman)
 AMAN | Cek pos FARMASI selesai (kondisi aman)
 AMAN | Cek pos PARKIR selesai (kondisi aman)
 AMAN | Cek pos SERVER/OKSIGEN selesai (kondisi aman)
 AMAN | Cek pos LOBI selesai (kondisi aman)
 AMAN | Cek pos IGD selesai (kondisi aman)
 AMAN | Cek pos FARMASI selesai (kondisi aman)
 AMAN | Cek pos PARKIR selesai (kondisi aman)
 AMAN | Cek pos SERVER/OKSIGEN selesai (kondisi aman)
 AMAN | Kembali ke POS
 AMAN | Sudah tiba di POS (Standby)
 WASPADA | OVERRIDE DARURAT! Meluncur ke IGD
 WASPADA | Tiba di lokasi darurat IGD!
 AMAN | Kembali ke POS
 AMAN | Sudah tiba di POS (Standby)
 WASPADA | OVERRIDE DARURAT! Meluncur ke PARKIR
 WASPADA | Tiba di lokasi darurat PARKIR!
```

#### 3. Visualisasi Pergerakan Kura-Kura (Tab 1)
Tangkapan layar di bawah ini menunjukkan jejak lintasan patroli keliling 5 zona (garis biru muda) serta titik pemberhentian akhir agen di zona **PARKIR** setelah menerima perintah *override* darurat:

![Screenshot Demo Patroli & Darurat Berdampingan](docs/demo_patroli_darurat.png)
![Screenshot Close-Up Visual Kura-Kura di PARKIR](docs/demo_patroli_parkir.png)

## 5. Struktur Folder Package (`tree`)

Struktur direktori package `night_patrol_bot` diverifikasi menggunakan perintah bawaan Windows Command Prompt (`tree`) dengan opsi `/F` (menampilkan seluruh file) dan `/A` (menggunakan karakter ASCII agar rapi):

```cmd
tree /F /A C:\ros2_ws\src\night_patrol_bot
```

### A. Output Struktur Direktori
```text
C:\ROS2_WS\SRC\NIGHT_PATROL_BOT
|   package.xml
|   setup.cfg
|   setup.py
|
+---docs
+---night_patrol_bot
|       log_keamanan_node.py
|       patroli_node.py
|       pos_keamanan_node.py
|       publisher_keamanan.py
|       subscriber_kura.py
|       __init__.py
|
\---resource
        night_patrol_bot
```

### B. Penjelasan Fungsi File & Direktori
| File / Folder | Jenis | Fungsi / Peran dalam Package |
| :--- | :--- | :--- |
| `package.xml` | File Konfigurasi | Menyimpan metadata package ROS 2 (nama package, versi, deskripsi, lisensi) serta daftar dependensi (`rclpy`, `std_msgs`). |
| `setup.py` | File Konfigurasi | Skrip instalasi Python (`ament_python`) yang mengatur struktur modul package untuk proses *build* dengan `colcon`. |
| `setup.cfg` | File Konfigurasi | Mengatur lokasi instalasi skrip dan pustaka package pada direktori *build*/*install* workspace. |
| `docs/` | Direktori | Menyimpan aset gambar dokumentasi (seperti `tree_folder.png`, `rqt_graph.png`, dan tangkapan layar hasil pengujian) yang ditampilkan di `README.md`. |
| `night_patrol_bot/__init__.py` | File Python | Penanda bahwa folder `night_patrol_bot/` merupakan sebuah modul/package Python yang valid. |
| `night_patrol_bot/pos_keamanan_node.py` | Node Utama (Publisher) | Antarmuka input *keyboard* petugas di pos keamanan untuk mengirim perintah ke `/perintah_patroli`. |
| `night_patrol_bot/patroli_node.py` | Node Utama (Sub + Pub + GUI) | Logika navigasi patroli & *override* darurat, visualisasi kura-kura berbasis **Tkinter**, serta pengirim status ke `/laporan_keamanan`. |
| `night_patrol_bot/log_keamanan_node.py` | Node Utama (Subscriber) | Monitor log keamanan *real-time* di terminal yang menampilkan status `AMAN` / `WASPADA` beserta stempel waktu. |
| `resource/night_patrol_bot` | File Marker | Penanda indeks *ament resource* yang digunakan ROS 2 untuk mengenali keberadaan package `night_patrol_bot` di dalam workspace. |

> **Catatan:** Pada struktur folder terlihat pula berkas `publisher_keamanan.py` dan `subscriber_kura.py` yang merupakan berkas percobaan awal (*draft*). Sistem akhir yang aktif dan digunakan dalam pengujian ini sepenuhnya dijalankan melalui **3 node utama**: `pos_keamanan_node.py`, `patroli_node.py`, dan `log_keamanan_node.py`.

### C. Bukti Tangkapan Layar (`tree`)
![Screenshot Struktur Folder Package](docs/tree_folder.png)

## 6. RQT Graph & Alur Komunikasi Node

Visualisasi *node graph* digunakan untuk membuktikan bahwa ketiga node ROS 2 telah aktif secara bersamaan dan saling bertukar data melalui topik yang dirancang.

### A. Diagram Alur Komunikasi
```text
[/pos_keamanan_node] ──(/perintah_patroli)──▶ [/patroli_node] ──(/laporan_keamanan)──▶ [/log_keamanan_node]
```

### B. Penjelasan Tiap Elemen pada RQT Graph
| Elemen pada Grafik | Bentuk Simbol | Tipe | Peran & Aliran Data |
| :--- | :---: | :--- | :--- |
| **`/pos_keamanan_node`** | Elips | Node (Publisher) | Menerima input *keyboard* dari petugas di pos keamanan dan menerbitkan perintah kontrol. |
| **`/perintah_patroli`** | Persegi Panjang | Topik (`std_msgs/msg/String`) | Saluran komunikasi satu arah yang membawa instruksi (`MODE:PATROLI`, `MODE:JEDA`, `MODE:PULANG`, atau `DARURAT:<ZONA>`). |
| **`/patroli_node`** | Elips | Node (Sub & Pub) | Berlangganan instruksi dari `/perintah_patroli`, menjalankan simulasi navigasi kura-kura di **Tkinter**, lalu menerbitkan hasil pemeriksaan zona. |
| **`/laporan_keamanan`** | Persegi Panjang | Topik (`std_msgs/msg/String`) | Saluran komunikasi satu arah yang membawa laporan status keamanan (`AMAN` / `WASPADA`) beserta pesan kejadian. |
| **`/log_keamanan_node`** | Elips | Node (Subscriber) | Berlangganan laporan dari `/laporan_keamanan` dan menampilkannya secara *real-time* di terminal lengkap dengan stempel waktu (`HH:MM:SS`). |

### C. Perintah Verifikasi Aktifitas Node & Topik
Apabila perintah `rqt_graph` tidak dikenali langsung di `PATH` shell `pixi`, verifikasi node dan topik aktif dapat dilakukan melalui perintah alternatif berikut:
```cmd
ros2 run rqt_graph rqt_graph
```
Atau pengecekan berbasis teks di terminal:
```cmd
ros2 node list
ros2 topic list
```

### D. Bukti Tangkapan Layar (`rqt_graph`)
![Screenshot RQT Graph](docs/rqt_graph.png)

## 7. Kendala dan Solusinya

Selama proses instalasi, pengembangan, dan pengujian sistem **Night Patrol & Emergency Bot** pada environment ROS 2 Windows (`pixi`), ditemukan beberapa kendala teknis beserta solusi yang diterapkan:

| No | Kendala yang Ditemui | Penyebab Teknis | Solusi yang Diterapkan |
| :-: | :--- | :--- | :--- |
| **1** | `colcon build --symlink-install` gagal dengan pesan `[WinError 1314]` | Sistem operasi Windows membatasi pembuatan *symbolic link* tanpa hak akses administrator atau *Developer Mode* aktif. | Menjalankan build tanpa opsi *symlink*, yaitu `colcon build --packages-select night_patrol_bot`. |
| **2** | `ros2 run` dan `turtlesim_node` mengalami kegagalan proses di `pixi` Windows | Keterbatasan eksekusi wrapper `ros2 run` dan biner `turtlesim` pada environment `pixi_ros2_lyrical` di Windows. | Menjalankan ketiga node langsung via interpreter Python (`python <path_file>.py`) dan mengganti visualisasi `turtlesim` dengan antarmuka kura-kura kustom berbasis **Tkinter** yang tetap berkomunikasi penuh melalui topik ROS 2 (`rclpy`). |
| **3** | Perintah `rqt_graph` tidak dikenali langsung di CMD (`not recognized`) | Perintah `rqt_graph` belum terdaftar langsung pada `PATH` shell `pixi`. | Menggunakan perintah alternatif `ros2 run rqt_graph rqt_graph`, membuka `rqt` lalu memilih **Plugins → Introspection → Node Graph**, atau memverifikasi node dan topik aktif menggunakan `ros2 node list` dan `ros2 topic list`. |
| **4** | Kesalahan sintaks/path saat menulis file Python melalui command line | Karakter khusus pada perintah `echo` CMD memotong baris kode Python sehingga file rusak atau tidak terbaca. | Membuat dan menyimpan seluruh file `.py` langsung menggunakan **Notepad** agar kode tersimpan bersih dan bebas error format. |
| **5** | Muncul peringatan `RTI Connext DDS environment script not found` saat `call local_setup.bat` | Skrip environment middleware RTI Connext DDS tidak terpasang pada paket default `pixi_ros2_lyrical`. | Peringatan ini aman diabaikan karena ROS 2 tetap berjalan normal menggunakan middleware DDS bawaan lainnya yang sudah aktif. |

---

## 8. Kesimpulan & Saran

### A. Kesimpulan
1. Sistem simulasi **Night Patrol & Emergency Bot** berbasis **ROS 2** pada environment Windows (`pixi_ros2_lyrical`) telah berhasil dibangun dan diuji dengan arsitektur **3 node** (`pos_keamanan_node`, `patroli_node`, dan `log_keamanan_node`) yang saling berkomunikasi melalui 2 topik (`/perintah_patroli` dan `/laporan_keamanan`).
2. Mode **patroli *looping* otomatis** berhasil berjalan berurutan mengelilingi 5 zona rumah sakit (`LOBI` → `IGD` → `FARMASI` → `PARKIR` → `SERVER/OKSIGEN`) dengan pelaporan status **`AMAN`** secara *real-time*.
3. Fitur ***override* darurat** (`DARURAT:<ZONA>`) berhasil memotong rute patroli reguler secara instan, mengarahkan agen langsung ke zona insiden (teruji pada `IGD` dan `PARKIR`), serta mengirimkan peringatan **`WASPADA`** lengkap dengan stempel waktu (`HH:MM:SS`).
4. Penggunaan antarmuka grafis kustom berbasis **Tkinter** yang diintegrasikan dengan `rclpy` terbukti efektif menjadi alternatif visualisasi `turtlesim` di environment `pixi` Windows tanpa mengurangi fungsionalitas komunikasi ROS 2.

### B. Saran Pengembangan
1. **Navigasi & *Obstacle Avoidance*:** Menambahkan simulasi rintangan dinamis (seperti pasien/perawat atau ranjang dorong) di koridor serta algoritma penghindaran rintangan (*path planning* A* atau Dijkstra).
2. **Penyimpanan Log Permanen:** Mengembangkan `log_keamanan_node.py` agar tidak hanya menampilkan log di terminal, tetapi juga otomatis menyimpannya ke dalam file `.csv` atau `.txt` untuk kebutuhan audit keamanan rumah sakit.
3. **Antarmuka GUI Terpadu:** Menggabungkan kontrol pos keamanan (`pos_keamanan_node.py`) ke dalam panel tombol pada antarmuka visual agar petugas tidak perlu berpindah-pindah antara terminal dan jendela simulasi.
4. **Migrasi ke Linux / Robot Fisik:** Untuk implementasi lanjutan, sistem dapat dijalankan di lingkungan **Ubuntu Linux** agar kompatibel penuh dengan paket standar ROS 2 seperti `turtlesim`, **Gazebo**, dan **Nav2** pada platform robot fisik.

---

## 9. Referensi

1. **Open Robotics.** *ROS 2 Documentation (Tutorials, Core Concepts & rclpy API).* Diakses dari: https://docs.ros.org/
2. **ROS 2 `std_msgs` Package.** *Standard Message Definitions (`std_msgs/msg/String`).* Diakses dari: https://docs.ros.org/en/rolling/p/std_msgs/
3. **Prefix.dev (Pixi).** *Pixi Package Management & ROS 2 Windows Environment Documentation.* Diakses dari: https://pixi.sh/
4. **Python Software Foundation.** *Tkinter — Python Interface to Tcl/Tk Documentation.* Diakses dari: https://docs.python.org/3/library/tkinter.html
5. **Dokumentasi Perkuliahan.** *Materi & Modul Tugas Besar Mata Kuliah Robotika Medis*, Program Studi Teknik Biomedis.

---
