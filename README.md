# TikTok Live Stream Key & OBS Auto-Sync

Alat CLI untuk mengambil Server URL dan Stream Key dari TikTok Live Producer secara otomatis lalu langsung menempelkannya ke OBS Studio.

## Struktur Folder

- `tiktok_stream_key_fetcher.py`: titik masuk CLI (`--auto` atau `--start` untuk langsung jalan tanpa menu).
- `ambil_stream_key.bat`: peluncur Windows untuk menjalankan skrip dengan encoding UTF-8.
- `tiktok_live_settings.json`: pengaturan default judul, topik, dan game siaran.
- `src/config.py`: path proyek, helper clipboard Windows, dan simpan/muat pengaturan JSON.
- `src/obs_sync.py`: penulisan `service.json` di profil OBS serta update real-time lewat OBS WebSocket v5 (`ws://127.0.0.1:4455`, termasuk `keyint=60`).
- `src/tiktok_cdp.py`: koneksi headless Chrome via CDP untuk menangkap kredensial stream, menekan tombol Go LIVE otomatis saat OBS mulai mengirim sinyal, dan menekan End LIVE saat OBS berhenti.
- `src/cli.py`: menu interaktif, editor info live, dashboard standby, dan loop pemantauan OBS.

## Kebutuhan

- Windows dengan Google Chrome terpasang.
- Python 3.10+ dan paket `websockets` (`pip install -r requirements.txt`).
- OBS Studio dengan WebSocket Server aktif di port `4455` tanpa password (jika ingin sinkronisasi real-time saat OBS terbuka).

## Cara Pakai

1. Jalankan `ambil_stream_key.bat` atau `python -B tiktok_stream_key_fetcher.py`.
2. Pada pemakaian pertama (saat `.tiktok_session` belum ada), pilih **Mulai Live** (`2` / `Enter`) atau menu `[3]` (`--login`). Jendela Chrome akan terbuka otomatis supaya Anda bisa login ke TikTok terlebih dahulu.
3. Pilih menu `[1]` untuk mengubah judul, topik, atau game sebelum live dimulai.
4. Setelah status standby muncul, klik **Start Streaming** di OBS Studio. Skrip akan otomatis menekan Go LIVE di TikTok dan menyudahi siaran TikTok saat OBS berhenti.

## Catatan Keamanan

Folder `.tiktok_session/` dan file `tiktok_last_stream_key.json` berisi kredensial sesi pribadi dan tidak disertakan dalam salinan bersih ini.
