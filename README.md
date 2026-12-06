# TikTok Live Stream Key & OBS Auto-Sync

Skrip CLI untuk mengambil Server URL dan Stream Key dari TikTok Live Producer lalu memasangnya langsung ke OBS Studio.

## Isi Folder

- `tiktok_stream_key_fetcher.py`: file utama (`--auto`, `--start`, atau `--login`).
- `ambil_stream_key.bat`: shortcut CMD Windows dengan encoding UTF-8.
- `tiktok_live_settings.json`: pengaturan bawaan judul, topik, dan game.
- `src/config.py`: path folder, helper clipboard Windows, dan simpan/baca JSON pengaturan.
- `src/obs_sync.py`: penulisan `service.json` pada profil OBS dan update langsung lewat OBS WebSocket v5 (`ws://127.0.0.1:4455`, termasuk `keyint=60`).
- `src/tiktok_cdp.py`: kontrol Chrome via CDP untuk login pertama kali, menangkap kredensial stream, menekan Go LIVE saat OBS aktif, dan End LIVE saat OBS berhenti.
- `src/cli.py`: menu terminal, editor info live, dan loop pemantauan OBS.

## Syarat

- Windows dengan Google Chrome terpasang.
- Python 3.10+ dan modul `websockets` (`pip install -r requirements.txt`).
- OBS Studio dengan WebSocket Server aktif di port `4455` tanpa password bila ingin sinkronisasi langsung saat OBS terbuka.

## Cara Pakai

1. Jalankan `ambil_stream_key.bat` atau `python -B tiktok_stream_key_fetcher.py`.
2. Pada pemakaian pertama (saat `.tiktok_session` belum login), pilih `[2]` / `Enter` atau `[3]` (`--login`). Jendela Chrome akan terbuka agar Anda bisa login ke TikTok lebih dulu.
3. Pilih menu `[1]` untuk mengubah judul, topik, atau game sebelum live berjalan.
4. Setelah status siap muncul, klik **Start Streaming** di OBS Studio. Skrip akan menekan Go LIVE di TikTok saat sinyal masuk dan mengakhiri siaran TikTok saat OBS berhenti.

## Keamanan Data

Folder `.tiktok_session/` dan file `tiktok_last_stream_key.json` diabaikan oleh `.gitignore` agar cookies login maupun stream key tidak ikut ter-upload ke GitHub.

## Kredit

Dibuat oleh **Alwi Mubrom** ([@YozDarkSide](https://github.com/YozDarkSide)).
