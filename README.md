# TikTok Live Stream Key & OBS Auto-Sync

Skrip CLI untuk mengambil Server URL dan Stream Key dari TikTok Live Producer lalu memasangnya langsung ke OBS Studio.

## Isi Folder

- `tiktok_stream_key_fetcher.py`: file utama (`--auto`, `--start`, atau `--login`).
- `ambil_stream_key.bat`: shortcut CMD Windows dengan encoding UTF-8.
- `tiktok_live_settings.json`: penyimpanan pilihan bahasa (`id` / `en`), judul, topik, game, dan resolusi live (`9:16` / `16:9`).
- `src/i18n.py`: teks antarmuka CLI dalam Bahasa Indonesia dan English.
- `src/config.py`: path folder, helper clipboard Windows, dan simpan/baca JSON pengaturan.
- `src/obs_sync.py`: penulisan `service.json` & resolusi `[Video]` di `basic.ini` profil OBS serta update langsung lewat OBS WebSocket v5 (`ws://127.0.0.1:4455`, termasuk `keyint=60` dan `SetVideoSettings`).
- `src/tiktok_cdp.py`: kontrol Chrome via CDP untuk login pertama kali, menangkap kredensial stream, menekan Go LIVE saat OBS aktif, dan End LIVE saat OBS berhenti.
- `src/cli.py`: menu terminal, editor info live, dan loop pemantauan OBS.

## Syarat

- Windows dengan Google Chrome terpasang.
- Python 3.10+ dan modul `websockets` (`pip install -r requirements.txt`).
- OBS Studio dengan WebSocket Server aktif di port `4455` tanpa password bila ingin sinkronisasi langsung saat OBS terbuka.

## Cara Pakai

1. Jalankan `ambil_stream_key.bat` atau `python -B tiktok_stream_key_fetcher.py`.
2. Saat baru pertama kali dibuka, pilih bahasa (`[1] Bahasa Indonesia` atau `[2] English`). Pilihan tersimpan otomatis sehingga tidak ditanyakan ulang di pemakaian berikutnya.
3. Pada pemakaian pertama (saat `.tiktok_session` belum login), pilih `[2]` / `Enter` atau `[3]` (`--login`). Jendela Chrome akan terbuka agar Anda bisa login ke TikTok lebih dulu.
4. Pilih menu `[1]` untuk mengubah judul, topik, game, atau resolusi siaran (`9:16 Portrait 1080x1920` maupun `16:9 Landscape 1920x1080`) sebelum live berjalan. Catatan: perubahan resolusi mengatur ukuran kanvas & output OBS (`BaseCX/BaseCY/OutputCX/OutputCY`), sedangkan posisi sumber di scene OBS mengikuti tata letak scene Anda.
5. Setelah status siap muncul, klik **Start Streaming** di OBS Studio. Skrip akan menekan Go LIVE di TikTok saat sinyal masuk dan mengakhiri siaran TikTok saat OBS berhenti.

## Keamanan Data

Folder `.tiktok_session/` dan file `tiktok_last_stream_key.json` diabaikan oleh `.gitignore` agar cookies login maupun stream key tidak ikut ter-upload ke GitHub.

## Kredit

Dibuat oleh **Alwi Mubrom** ([@YozDarkSide](https://github.com/YozDarkSide)).
