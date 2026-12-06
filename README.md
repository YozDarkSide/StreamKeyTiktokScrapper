![StreamKeyTiktokScrapper banner](assets/hero-dark.svg)

# StreamKeyTiktokScrapper

**Bahasa / Language:** [Bahasa Indonesia](#bahasa-indonesia) · [English](#english)

---

<a id="bahasa-indonesia"></a>

## Bahasa Indonesia

**StreamKeyTiktokScrapper** adalah alat CLI Windows untuk mengambil Server URL dan Stream Key dari TikTok Live Producer secara otomatis, lalu langsung menempelkannya ke OBS Studio tanpa salin-tempel manual. Program ini juga mengatur resolusi kanvas dan output OBS (`9:16` Portrait atau `16:9` Landscape), menekan **Go LIVE** saat OBS mulai streaming, dan mengakhiri siaran TikTok begitu OBS berhenti.

### Preview

![Preview Alur Kerja StreamKeyTiktokScrapper](assets/preview-workflow.svg)

### Kegunaan Utama

- **Ambil RTMP otomatis**: menjalankan Chrome via Chrome DevTools Protocol (CDP) untuk menangkap Server URL dan Stream Key sekali pakai langsung dari TikTok Live Producer.
- **Sinkron langsung ke OBS Studio**: memperbarui pengaturan stream (`rtmp_custom`), keyframe interval `keyint=60`, serta file profil OBS secara otomatis lewat `service.json` maupun OBS WebSocket v5.
- **Pilih resolusi `9:16` atau `16:9`**: mendukung mode vertikal HP (`1080x1920`) dan horizontal desktop (`1920x1080`), yang diterapkan ke `basic.ini` OBS maupun `SetVideoSettings` WebSocket.
- **Login & bahasa tersimpan**: meminta pilihan bahasa (`Indonesia` / `English`) dan login Chrome pertama kali saja, lalu menyimpannya untuk pemakaian berikutnya.
- **Auto Go LIVE & Auto End LIVE**: memantau status streaming OBS setiap 0,25 detik untuk mengisi judul/topik/game lalu menekan Go LIVE saat OBS aktif, serta menekan End LIVE saat OBS klik *Stop Streaming*.
- **100% aman dan berjalan lokal**: seluruh cache, cookies sesi Chrome, pengaturan live, maupun stream key disimpan dan diproses sepenuhnya secara lokal di komputer Anda. Koneksi keluar hanya mengarah langsung ke halaman resmi `livecenter.tiktok.com` lewat browser Chrome milik Anda dan ke OBS Studio lokal (`127.0.0.1:4455`), tanpa pelacakan atau pengiriman data ke server pihak ketiga mana pun.

### Kebutuhan Sistem

- **Sistem Operasi**: Windows 10 / 11
- **Browser**: Google Chrome terpasang di path standar Windows
- **Python**: versi 3.10 atau lebih baru
- **Paket Python**: `websockets` (`>=12.0`, tersedia di [requirements.txt](requirements.txt))
- **OBS Studio**: aktifkan **WebSocket Server** di menu **Tools → WebSocket Server Settings** (port `4455`, tanpa password untuk sinkronisasi real-time saat OBS terbuka)
- **Akun TikTok**: akun yang sudah memiliki akses **TikTok Live Producer** (`livecenter.tiktok.com`)

### Cara Instalasi

1. Clone repositori ini lalu masuk ke foldernya:
   ```powershell
   git clone https://github.com/YozDarkSide/StreamKeyTiktokScrapper.git
   cd StreamKeyTiktokScrapper
   ```
2. Pasang dependensi Python yang dibutuhkan:
   ```powershell
   pip install -r requirements.txt
   ```

### Cara Pakai

1. Jalankan [ambil_stream_key.bat](ambil_stream_key.bat) atau ketik di terminal:
   ```powershell
   python -B tiktok_stream_key_fetcher.py
   ```
2. Pada pembukaan pertama, pilih bahasa (`[1] Bahasa Indonesia` atau `[2] English`). Pengaturan tersimpan otomatis sehingga tidak ditanyakan ulang di buka berikutnya.
3. Pilih `[1]` di Menu Utama jika ingin mengubah **Judul/Tagar**, **Topik**, **Game**, atau **Resolusi (`9:16` / `16:9`)**.
4. Pilih `[2]` (atau tekan `Enter`) untuk mulai mengambil Stream Key. Jika belum login ke TikTok, jendela Chrome akan terbuka otomatis agar Anda bisa login satu kali, lalu proses langsung lanjut menyinkronkan ke OBS Studio.
5. Setelah status standby tampil, klik **Start Streaming** di OBS Studio. Saat selesai, cukup klik **Stop Streaming** di OBS agar siaran TikTok ikut berhenti otomatis.

Opsi baris perintah tambahan:
- `--auto` atau `--start`: lewati menu dan langsung ambil key lalu sinkron ke OBS.
- `--login`: buka jendela Chrome sesi lokal untuk login atau ganti akun TikTok.
- `--resolution 9:16` / `--resolution 16:9`: tentukan rasio resolusi OBS langsung dari CLI.

### Pembuat & Lisensi

Dibuat dan dirawat oleh **Alwi Mubrom** ([@YozDarkSide](https://github.com/YozDarkSide)) di bawah [Lisensi MIT](LICENSE).

---

<a id="english"></a>

## English

**StreamKeyTiktokScrapper** is a Windows CLI tool that fetches your TikTok Live RTMP Server URL and Stream Key automatically from TikTok Live Producer and applies them straight to OBS Studio. It also configures OBS canvas/output resolution (`9:16` Portrait or `16:9` Landscape), clicks **Go LIVE** when OBS begins streaming, and ends the TikTok broadcast as soon as OBS stops.

### Preview

![StreamKeyTiktokScrapper Animated Preview](assets/preview-workflow.svg)

### Key Features

- **Automatic RTMP credential capture**: uses Chrome DevTools Protocol (CDP) to grab single-use Server URL and Stream Key directly from TikTok Live Producer.
- **Direct OBS Studio sync**: writes `service.json` profiles offline and pushes live updates via OBS WebSocket v5 (`SetStreamServiceSettings` and `keyint=60`).
- **Switchable `9:16` and `16:9` resolution**: supports Vertical Mobile (`1080x1920`) and Widescreen Desktop (`1920x1080`), updating OBS `basic.ini` and live `SetVideoSettings`.
- **Saved first-run setup**: prompts once for UI language (`Bahasa Indonesia` or `English`) and opens Chrome automatically for your initial TikTok login.
- **Hands-free Go LIVE & End LIVE**: watches OBS streaming status, fills title/topic/game and confirms Go LIVE once the encoder signal arrives, and ends the TikTok stream when OBS stops.
- **100% safe and runs locally**: all cache, Chrome session cookies, stream settings, and stream keys stay stored and processed locally on your PC. Network traffic goes strictly to the official `livecenter.tiktok.com` page through your local Chrome browser and to your local OBS Studio (`127.0.0.1:4455`), with zero tracking or third-party servers.

### Requirements

- **OS**: Windows 10 / 11
- **Browser**: Google Chrome installed in a standard Windows path
- **Python**: 3.10+
- **Python package**: `websockets` (`>=12.0`, listed in [requirements.txt](requirements.txt))
- **OBS Studio**: WebSocket Server enabled under **Tools → WebSocket Server Settings** (port `4455`, authentication disabled for real-time sync while OBS is open)
- **TikTok Account**: account with **TikTok Live Producer** access (`livecenter.tiktok.com`)

### Installation

1. Clone this repository and move into the directory:
   ```powershell
   git clone https://github.com/YozDarkSide/StreamKeyTiktokScrapper.git
   cd StreamKeyTiktokScrapper
   ```
2. Install the Python dependency:
   ```powershell
   pip install -r requirements.txt
   ```

### Usage

1. Run [ambil_stream_key.bat](ambil_stream_key.bat) or start from your terminal:
   ```powershell
   python -B tiktok_stream_key_fetcher.py
   ```
2. On first launch, choose `[1] Bahasa Indonesia` or `[2] English`. Your selection is saved so future launches open straight into the main menu.
3. Choose `[1]` in the main menu to edit **Title/Hashtags**, **Topic**, **Game**, or **Resolution (`9:16` / `16:9`)**.
4. Choose `[2]` (or press `Enter`) to fetch your Stream Key. If no login session exists yet, Chrome opens automatically for a one-time login and then resumes syncing to OBS Studio.
5. Once the standby screen appears, click **Start Streaming** in OBS Studio. When finished, click **Stop Streaming** in OBS and the TikTok stream ends automatically.

Optional CLI flags:
- `--auto` or `--start`: skip menus and immediately sync stream settings to OBS.
- `--login`: open the local Chrome session window to log in or switch TikTok accounts.
- `--resolution 9:16` / `--resolution 16:9`: set the OBS resolution preset directly from CLI.

### Author & License

Created and maintained by **Alwi Mubrom** ([@YozDarkSide](https://github.com/YozDarkSide)) under the [MIT License](LICENSE).
