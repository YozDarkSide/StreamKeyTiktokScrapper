"""Kamus terjemahan antarmuka CLI (Bahasa Indonesia & English)."""

from __future__ import annotations

SUPPORTED_LANGUAGES = ("id", "en")

_ACTIVE_LANG = "id"

MESSAGES: dict[str, dict[str, str]] = {
    "lang_header": {
        "id": "PILIH BAHASA / CHOOSE LANGUAGE",
        "en": "CHOOSE LANGUAGE / PILIH BAHASA",
    },
    "lang_opt_1": {
        "id": "  [1] Bahasa Indonesia",
        "en": "  [1] Bahasa Indonesia",
    },
    "lang_opt_2": {
        "id": "  [2] English",
        "en": "  [2] English",
    },
    "lang_prompt": {
        "id": ">> Pilih bahasa [1/2]: ",
        "en": ">> Choose language [1/2]: ",
    },
    "lang_invalid": {
        "id": "[!] Pilihan tidak valid. Ketik 1 (Indonesia) atau 2 (English).",
        "en": "[!] Invalid choice. Enter 1 (Indonesia) or 2 (English).",
    },
    "lang_saved": {
        "id": "[OK] Bahasa diatur ke Bahasa Indonesia.",
        "en": "[OK] Language set to English.",
    },
    "save_settings_error": {
        "id": "[!] Gagal menyimpan pengaturan: {err}",
        "en": "[!] Failed to save settings: {err}",
    },
    "obs_empty_creds": {
        "id": "Server atau Key kosong",
        "en": "Server or Key is empty",
    },
    "obs_empty_ws": {
        "id": "Server atau Key kosong, tidak dikirim.",
        "en": "Server or Key is empty, not sent.",
    },
    "obs_profiles_missing": {
        "id": "Folder profil OBS tidak ditemukan",
        "en": "OBS profiles folder not found",
    },
    "obs_service_error": {
        "id": "Gagal update service.json: {err}",
        "en": "Failed to update service.json: {err}",
    },
    "obs_profiles_empty": {
        "id": "Folder profil OBS kosong",
        "en": "OBS profiles folder is empty",
    },
    "obs_service_saved": {
        "id": "Tersimpan di profil OBS ({profiles})",
        "en": "Saved to OBS profiles ({profiles})",
    },
    "obs_websockets_missing": {
        "id": "Module websockets belum tersedia.",
        "en": "The websockets package is not installed.",
    },
    "obs_ws_invalid_handshake": {
        "id": "Handshake WebSocket OBS tidak valid.",
        "en": "Invalid OBS WebSocket handshake.",
    },
    "obs_ws_identify_failed": {
        "id": "Gagal identifikasi ke OBS WebSocket.",
        "en": "Failed to authenticate with OBS WebSocket.",
    },
    "obs_ws_updated": {
        "id": "OBS Studio aktif: pengaturan stream langsung diperbarui.",
        "en": "OBS Studio active: stream settings updated in real time.",
    },
    "obs_ws_rejected": {
        "id": "OBS menolak update: {comment}",
        "en": "OBS rejected update: {comment}",
    },
    "obs_ws_offline": {
        "id": "OBS WebSocket offline: {err}",
        "en": "OBS WebSocket offline: {err}",
    },
    "obs_video_saved": {
        "id": "Resolusi {label} disimpan ke basic.ini OBS ({profiles})",
        "en": "Resolution {label} saved to OBS basic.ini ({profiles})",
    },
    "obs_video_missing": {
        "id": "File basic.ini profil OBS tidak ditemukan",
        "en": "OBS profile basic.ini file not found",
    },
    "obs_video_error": {
        "id": "Gagal update resolusi di basic.ini: {err}",
        "en": "Failed to update resolution in basic.ini: {err}",
    },
    "obs_ws_video_updated": {
        "id": "Resolusi OBS langsung diubah ke {width}x{height} ({res})",
        "en": "OBS resolution updated live to {width}x{height} ({res})",
    },
    "obs_ws_video_rejected": {
        "id": "OBS menolak ubah resolusi (pastikan belum live/recording): {comment}",
        "en": "OBS rejected resolution change (ensure output is stopped): {comment}",
    },
    "empty_word": {
        "id": "Kosong",
        "en": "Empty",
    },
    "chrome_missing": {
        "id": "Google Chrome tidak ditemukan di PC.",
        "en": "Google Chrome was not found on this PC.",
    },
    "cdp_connect_failed": {
        "id": "Gagal menghubungkan Chrome CDP.",
        "en": "Failed to connect to Chrome CDP.",
    },
    "login_header": {
        "id": "  LOGIN AKUN TIKTOK (.tiktok_session)",
        "en": "  TIKTOK ACCOUNT LOGIN (.tiktok_session)",
    },
    "login_step_1": {
        "id": "  1. Jendela Google Chrome akan terbuka ke TikTok Live Center.",
        "en": "  1. A Google Chrome window will open to TikTok Live Center.",
    },
    "login_step_2": {
        "id": "  2. Silakan login ke akun TikTok kamu (QR, Email, atau Google).",
        "en": "  2. Log in to your TikTok account (QR, Email, or Google).",
    },
    "login_step_3_auto_a": {
        "id": "  3. Setelah masuk ke TikTok Live Producer, jendela akan tertutup",
        "en": "  3. Once TikTok Live Producer loads, the window closes",
    },
    "login_step_3_auto_b": {
        "id": "     otomatis dalam beberapa detik (atau tutup Chrome / tekan ENTER).",
        "en": "     automatically in a few seconds (or close Chrome / press ENTER).",
    },
    "login_step_3_manual_a": {
        "id": "  3. Setelah selesai login atau ganti akun, tutup jendela Chrome",
        "en": "  3. After logging in or switching accounts, close Chrome",
    },
    "login_step_3_manual_b": {
        "id": "     (atau tekan ENTER di sini) untuk menyimpan sesi.",
        "en": "     (or press ENTER here) to save the session.",
    },
    "login_chrome_error": {
        "id": "[!] Gagal membuka jendela Chrome untuk login: {err}",
        "en": "[!] Failed to open Chrome for login: {err}",
    },
    "login_chrome_closed": {
        "id": "[OK] Jendela Chrome ditutup. Sesi login tersimpan.",
        "en": "[OK] Chrome closed. Login session saved.",
    },
    "login_detected": {
        "id": "[OK] Login TikTok terdeteksi. Melanjutkan pengambilan key...",
        "en": "[OK] TikTok login detected. Fetching stream key...",
    },
    "login_saved": {
        "id": "[OK] Sesi Chrome disimpan.",
        "en": "[OK] Chrome session saved.",
    },
    "login_cancelled": {
        "id": "[!] Login dibatalkan oleh pengguna.",
        "en": "[!] Login cancelled by user.",
    },
    "login_timeout": {
        "id": "[!] Waktu tunggu login habis (5 menit).",
        "en": "[!] Login timed out (5 minutes).",
    },
    "first_login_needed": {
        "id": "[INFO] Belum ada sesi login TikTok tersimpan. Membuka Chrome untuk login pertama kali...",
        "en": "[INFO] No saved TikTok login session found. Opening Chrome for first-time login...",
    },
    "login_aborted": {
        "id": "Login TikTok dibatalkan atau belum selesai.",
        "en": "TikTok login was cancelled or not completed.",
    },
    "session_loading": {
        "id": "[1/4] Memuat TikTok Live Center...",
        "en": "[1/4] Loading TikTok Live Center...",
    },
    "session_expired_relogin": {
        "id": "[INFO] Sesi TikTok belum login atau kadaluarsa. Membuka Chrome untuk login...",
        "en": "[INFO] TikTok session is logged out or expired. Opening Chrome to log in...",
    },
    "session_expired": {
        "id": "Sesi TikTok belum login atau sudah kadaluarsa.",
        "en": "TikTok session is not logged in or has expired.",
    },
    "session_preparing": {
        "id": "[2/4] Menyiapkan opsi auto-end & info siaran...",
        "en": "[2/4] Preparing auto-end option & stream info...",
    },
    "session_fetching": {
        "id": "[3/4] Mengambil Stream Key ({game} | {title})...",
        "en": "[3/4] Fetching Stream Key ({game} | {title})...",
    },
    "session_fallback_login": {
        "id": "[INFO] Kredensial belum muncul (kemungkinan belum login). Membuka Chrome untuk login...",
        "en": "[INFO] Credentials not found (likely not logged in). Opening Chrome to log in...",
    },
    "session_fetch_failed": {
        "id": "Gagal mendapatkan Stream Key dari TikTok. Pastikan akun sudah login & tidak terkena limit siaran.",
        "en": "Failed to retrieve Stream Key from TikTok. Make sure your account is logged in and eligible to stream.",
    },
    "session_init_error": {
        "id": "Terjadi kesalahan inisialisasi: {err}",
        "en": "Initialization error: {err}",
    },
    "live_already_off": {
        "id": "[OK] Siaran live TikTok sudah dalam posisi non-aktif.",
        "en": "[OK] TikTok LIVE stream is already offline.",
    },
    "live_ended_ok": {
        "id": "[OK] Siaran live TikTok resmi diakhiri.",
        "en": "[OK] TikTok LIVE stream ended.",
    },
    "live_stop_sent": {
        "id": "[INFO] Sinyal penghentian sudah dikirim ke TikTok.",
        "en": "[INFO] Stop signal sent to TikTok.",
    },
    "live_stop_note": {
        "id": "[INFO] Penghentian live: {err}",
        "en": "[INFO] Ending stream: {err}",
    },
    "live_fallback_closing": {
        "id": "\n[INFO] Menghubungi TikTok Live Center untuk mematikan siaran live...",
        "en": "\n[INFO] Contacting TikTok Live Center to end the LIVE stream...",
    },
    "edit_title_cur": {
        "id": "Judul / Tagar saat ini: {title}",
        "en": "Current Title / Hashtags: {title}",
    },
    "edit_title_hint": {
        "id": "Ketik Deskripsi / Judul & Tagar baru (Contoh: Mabar Seru #Roblox)",
        "en": "Enter a new Stream Title / Hashtags (Example: Chill Gaming #Roblox)",
    },
    "edit_title_keep": {
        "id": "(Tekan ENTER langsung jika tidak ingin mengubah)",
        "en": "(Press ENTER without typing to keep current title)",
    },
    "edit_title_input": {
        "id": ">> Judul baru: ",
        "en": ">> New title: ",
    },
    "edit_title_unchanged": {
        "id": "[INFO] Tidak ada perubahan.",
        "en": "[INFO] No changes made.",
    },
    "edit_title_done": {
        "id": '[OK] Deskripsi/Judul diubah menjadi: "{title}"',
        "en": '[OK] Title updated to: "{title}"',
    },
    "edit_topic_header": {
        "id": "PILIH KATEGORI TOPIK SIARAN TIKTOK:",
        "en": "CHOOSE TIKTOK STREAM TOPIC:",
    },
    "marker_active": {
        "id": " [AKTIF]",
        "en": " [ACTIVE]",
    },
    "edit_topic_manual": {
        "id": "  [{idx:2d}] Tulis topik lainnya secara manual...",
        "en": "  [{idx:2d}] Enter another topic manually...",
    },
    "edit_topic_input": {
        "id": ">> Pilih topik [1-{max_idx}]: ",
        "en": ">> Choose topic [1-{max_idx}]: ",
    },
    "edit_topic_custom": {
        "id": ">> Masukkan nama topik: ",
        "en": ">> Enter topic name: ",
    },
    "edit_topic_done": {
        "id": '[OK] Topik diubah menjadi: "{topic}"',
        "en": '[OK] Topic updated to: "{topic}"',
    },
    "edit_game_header": {
        "id": "PILIH GAME TIKTOK:",
        "en": "CHOOSE TIKTOK GAME:",
    },
    "edit_game_manual": {
        "id": "  [{idx:2d}] Tulis nama game lainnya secara manual...",
        "en": "  [{idx:2d}] Enter another game manually...",
    },
    "edit_game_input": {
        "id": ">> Pilih game [1-{max_idx}]: ",
        "en": ">> Choose game [1-{max_idx}]: ",
    },
    "edit_game_custom": {
        "id": ">> Masukkan nama game: ",
        "en": ">> Enter game name: ",
    },
    "edit_game_done": {
        "id": '[OK] Game diubah menjadi: "{game}" (Topik: Gaming)',
        "en": '[OK] Game updated to: "{game}" (Topic: Gaming)',
    },
    "edit_res_header": {
        "id": "PILIH RESOLUSI / RASIO LIVE TIKTOK:",
        "en": "CHOOSE LIVE STREAM RESOLUTION / ASPECT RATIO:",
    },
    "edit_res_opt_1": {
        "id": "  [1] Portrait 9:16  (1080x1920 - Vertikal HP){marker}",
        "en": "  [1] Portrait 9:16  (1080x1920 - Vertical Mobile){marker}",
    },
    "edit_res_opt_2": {
        "id": "  [2] Landscape 16:9 (1920x1080 - Widescreen PC){marker}",
        "en": "  [2] Landscape 16:9 (1920x1080 - Widescreen Desktop){marker}",
    },
    "edit_res_input": {
        "id": ">> Pilih resolusi [1/2]: ",
        "en": ">> Choose resolution [1/2]: ",
    },
    "edit_res_done": {
        "id": "[OK] Resolusi live diatur ke: {label}",
        "en": "[OK] Live resolution set to: {label}",
    },
    "invalid_choice": {
        "id": "[!] Pilihan tidak valid.",
        "en": "[!] Invalid choice.",
    },
    "edit_menu_title": {
        "id": "  MENU EDIT INFORMASI LIVE TIKTOK",
        "en": "  EDIT TIKTOK LIVE INFO",
    },
    "edit_menu_cur": {
        "id": "  Info Siaran Saat Ini:",
        "en": "  Current Stream Info:",
    },
    "edit_menu_label_title": {
        "id": "  [1] Deskripsi / Judul & Tagar : {val}",
        "en": "  [1] Title / Hashtags          : {val}",
    },
    "edit_menu_label_topic": {
        "id": "  [2] Kategori Topik Siaran     : {val}",
        "en": "  [2] Stream Topic              : {val}",
    },
    "edit_menu_label_game": {
        "id": "  [3] Nama Game                 : {val}",
        "en": "  [3] Game Name                 : {val}",
    },
    "edit_menu_label_res": {
        "id": "  [4] Resolusi Live             : {val}",
        "en": "  [4] Live Resolution           : {val}",
    },
    "edit_menu_actions": {
        "id": "  PILIH YANG INGIN DIEDIT:",
        "en": "  SELECT FIELD TO EDIT:",
    },
    "edit_menu_1": {
        "id": "  [1] Ubah Deskripsi / Judul & Tagar",
        "en": "  [1] Change Title / Hashtags",
    },
    "edit_menu_2": {
        "id": "  [2] Ubah Kategori Topik Siaran (Gaming, Music, Chat, dll)",
        "en": "  [2] Change Stream Topic (Gaming, Music, Chat, etc.)",
    },
    "edit_menu_3": {
        "id": "  [3] Ubah Game (Roblox, MLBB, Free Fire, dll)",
        "en": "  [3] Change Game (Roblox, MLBB, Free Fire, etc.)",
    },
    "edit_menu_4": {
        "id": "  [4] Ubah Resolusi Live (9:16 Portrait / 16:9 Landscape)",
        "en": "  [4] Change Live Resolution (9:16 Portrait / 16:9 Landscape)",
    },
    "edit_menu_5": {
        "id": "  [5] Simpan & Kembali ke Menu Utama",
        "en": "  [5] Save & Back to Main Menu",
    },
    "edit_menu_b": {
        "id": "  [B] Kembali ke Menu Utama (Batal)",
        "en": "  [B] Back to Main Menu",
    },
    "edit_menu_prompt": {
        "id": ">> Masukkan pilihan [1-5 / B]: ",
        "en": ">> Enter choice [1-5 / B]: ",
    },
    "edit_menu_saved": {
        "id": "[OK] Pengaturan tersimpan. Kembali ke Menu Utama...",
        "en": "[OK] Settings saved. Returning to Main Menu...",
    },
    "session_saved": {
        "id": "Tersimpan (.tiktok_session)",
        "en": "Saved (.tiktok_session)",
    },
    "session_unlogged": {
        "id": "Belum Login (Chrome akan terbuka otomatis saat Mulai Live)",
        "en": "Not Logged In (Chrome opens automatically on Start Live)",
    },
    "main_info_header": {
        "id": "\nINFORMASI SIARAN LIVE (TERSAVE):",
        "en": "\nSAVED LIVE STREAM SETTINGS:",
    },
    "main_label_title": {
        "id": "  Judul / Tagar      : {val}",
        "en": "  Title / Hashtags   : {val}",
    },
    "main_label_topic": {
        "id": "  Topik Siaran       : {val}",
        "en": "  Stream Topic       : {val}",
    },
    "main_label_game": {
        "id": "  Nama Game          : {val}",
        "en": "  Game Name          : {val}",
    },
    "main_label_res": {
        "id": "  Resolusi Live      : {val}",
        "en": "  Live Resolution    : {val}",
    },
    "main_label_session": {
        "id": "  Status Sesi Login  : {val}",
        "en": "  Login Session      : {val}",
    },
    "main_menu_header": {
        "id": "PILIHAN MENU:",
        "en": "MENU:",
    },
    "main_opt_1": {
        "id": "  [1] Edit Info Live (Judul/Tagar, Topik, Game, Resolusi)",
        "en": "  [1] Edit Live Info (Title/Hashtags, Topic, Game, Resolution)",
    },
    "main_opt_2": {
        "id": "  [2] Mulai Live (Ambil Stream Key & sinkron ke OBS)",
        "en": "  [2] Start Live (Fetch Stream Key & sync to OBS)",
    },
    "main_opt_3": {
        "id": "  [3] Login / Ganti Akun TikTok (Buka Chrome sesi lokal)",
        "en": "  [3] Login / Switch TikTok Account (Open Chrome session)",
    },
    "main_opt_q": {
        "id": "  [Q] Keluar",
        "en": "  [Q] Quit",
    },
    "main_prompt": {
        "id": ">> Masukkan pilihan [1/2/3] (ENTER untuk langsung Mulai Live): ",
        "en": ">> Enter choice [1/2/3] (press ENTER to Start Live): ",
    },
    "main_invalid": {
        "id": "[!] Pilihan tidak valid. Ketik 1, 2, 3, Q, atau tekan ENTER.",
        "en": "[!] Invalid choice. Enter 1, 2, 3, Q, or press ENTER.",
    },
    "exiting": {
        "id": "\nKeluar dari program.",
        "en": "\nExiting program.",
    },
    "dash_title": {
        "id": "  OBS STUDIO SIAP LIVE ({label})",
        "en": "  OBS STUDIO READY TO STREAM ({label})",
    },
    "dash_res_line": {
        "id": "  Resolusi OBS : {width}x{height} ({res}) [{status}]",
        "en": "  OBS Video    : {width}x{height} ({res}) [{status}]",
    },
    "dash_res_live": {
        "id": "TERAPKAN REALTIME",
        "en": "APPLIED LIVE",
    },
    "dash_res_file": {
        "id": "TERSIMPAN DI basic.ini",
        "en": "SAVED TO basic.ini",
    },
    "dash_res_manual": {
        "id": "CEK SETTINGS > VIDEO OBS",
        "en": "CHECK OBS SETTINGS > VIDEO",
    },
    "dash_account": {
        "id": "  Akun TikTok  : Sesi Chrome (.tiktok_session)",
        "en": "  TikTok Auth  : Chrome Session (.tiktok_session)",
    },
    "dash_info_title": {
        "id": "  Judul / Tagar: {val}",
        "en": "  Title / Tags : {val}",
    },
    "dash_info_topic_game": {
        "id": "  Topik / Game : {topic} - {game}",
        "en": "  Topic / Game : {topic} - {game}",
    },
    "dash_rtmp": {
        "id": "  Server RTMP  : {val}",
        "en": "  RTMP Server  : {val}",
    },
    "dash_key_attached": {
        "id": "  Stream Key   : {val}... [TERPASANG DI OBS]",
        "en": "  Stream Key   : {val}... [APPLIED TO OBS]",
    },
    "dash_ws_ok": {
        "id": "TERHUBUNG REALTIME",
        "en": "CONNECTED REALTIME",
    },
    "dash_ws_file": {
        "id": "TERSIMPAN DI FILE PROFIL OBS",
        "en": "SAVED TO OBS PROFILE FILE",
    },
    "dash_obs_status": {
        "id": "  Status OBS   : [{val}]",
        "en": "  OBS Status   : [{val}]",
    },
    "dash_keyframe": {
        "id": "  Keyframe OBS : 2 detik (keyint=60)",
        "en": "  OBS Keyframe : 2 seconds (keyint=60)",
    },
    "dash_auto_end": {
        "id": "  Auto-End     : AKTIF (TikTok ikut berhenti saat OBS Stop Streaming)",
        "en": "  Auto-End     : ACTIVE (TikTok ends when OBS stops streaming)",
    },
    "dash_cta": {
        "id": "  Silakan buka OBS Studio lalu klik [Start Streaming].",
        "en": "  Open OBS Studio and click [Start Streaming].",
    },
    "mon_waiting": {
        "id": "\n[MONITOR] Menunggu 'Start Streaming' di OBS Studio...",
        "en": "\n[MONITOR] Waiting for 'Start Streaming' in OBS Studio...",
    },
    "mon_stop_hint": {
        "id": "  Saat selesai, klik 'Stop Streaming' di OBS (atau tekan tombol apa saja di sini).",
        "en": "  When done, click 'Stop Streaming' in OBS (or press any key here).",
    },
    "mon_obs_detected": {
        "id": "\n[OBS] Sinyal streaming OBS terdeteksi.",
        "en": "\n[OBS] OBS stream signal detected.",
    },
    "mon_waiting_golive": {
        "id": "[LIVE] Menunggu TikTok menerima sinyal dan menekan Go LIVE...",
        "en": "[LIVE] Waiting for TikTok to detect signal and press Go LIVE...",
    },
    "mon_live_active": {
        "id": "[LIVE] Siaran TikTok aktif.",
        "en": "[LIVE] TikTok LIVE is active.",
    },
    "mon_golive_unconfirmed": {
        "id": "[!] Sinyal OBS aktif, tetapi Go LIVE belum terkonfirmasi otomatis (cek TikTok Producer).",
        "en": "[!] OBS signal is active, but Go LIVE was not confirmed automatically (check TikTok Producer).",
    },
    "mon_finish_hint": {
        "id": "    Klik 'Stop Streaming' di OBS saat ingin selesai.\n",
        "en": "    Click 'Stop Streaming' in OBS when ready to finish.\n",
    },
    "mon_obs_stopped": {
        "id": "\n[OBS] Stop Streaming terdeteksi di OBS Studio.",
        "en": "\n[OBS] Stop Streaming detected in OBS Studio.",
    },
    "mon_closing_tiktok": {
        "id": "[LIVE] Mematikan siaran di TikTok...",
        "en": "[LIVE] Ending TikTok LIVE stream...",
    },
    "mon_cmd_stop": {
        "id": "\n[CMD] Penghentian manual diterima dari keyboard.",
        "en": "\n[CMD] Manual stop received from keyboard.",
    },
    "starting_header": {
        "id": "  MEMULAI LIVE TIKTOK:",
        "en": "  STARTING TIKTOK LIVE:",
    },
    "starting_title": {
        "id": "  * Judul / Tagar : {val}",
        "en": "  * Title / Tags  : {val}",
    },
    "starting_topic": {
        "id": "  * Topik Siaran  : {val}",
        "en": "  * Stream Topic  : {val}",
    },
    "starting_game": {
        "id": "  * Game          : {val}",
        "en": "  * Game          : {val}",
    },
    "starting_res": {
        "id": "  * Resolusi      : {val}",
        "en": "  * Resolution    : {val}",
    },
    "fail_header": {
        "id": "\n[GAGAL] {msg}",
        "en": "\n[FAILED] {msg}",
    },
    "fail_note_1": {
        "id": "Catatan: Stream Key TikTok bersifat sekali pakai (one-time session).",
        "en": "Note: TikTok Stream Keys are single-use (one-time session).",
    },
    "fail_note_2": {
        "id": "Skrip tidak memakai cache lama supaya live tidak gagal.",
        "en": "Old cached keys are not reused so streams do not fail.",
    },
    "press_enter_exit": {
        "id": "\n>> Tekan [ENTER] untuk keluar...",
        "en": "\n>> Press [ENTER] to exit...",
    },
    "step_apply_obs": {
        "id": "\n[4/4] Memasang ke OBS Studio...",
        "en": "\n[4/4] Applying settings to OBS Studio...",
    },
    "session_finished": {
        "id": "\n[OK] Sesi siaran selesai.",
        "en": "\n[OK] Stream session finished.",
    },
    "cli_desc": {
        "id": "Ambil Server URL dan Stream Key TikTok Live lalu pasang ke OBS Studio.",
        "en": "Fetch TikTok Live Server URL and Stream Key and apply them to OBS Studio.",
    },
    "cli_auto_help": {
        "id": "Lewati menu dan langsung ambil key lalu sinkron ke OBS.",
        "en": "Skip menu and immediately fetch stream key and sync to OBS.",
    },
    "cli_login_help": {
        "id": "Buka jendela Chrome sesi lokal untuk login atau ganti akun TikTok.",
        "en": "Open local Chrome session window to log in or switch TikTok account.",
    },
    "cli_res_help": {
        "id": "Pilih rasio resolusi siaran OBS ('9:16' atau '16:9').",
        "en": "Choose OBS broadcast aspect ratio ('9:16' or '16:9').",
    },
}


def set_active_lang(lang: str) -> str:
    """Aktifkan bahasa pilihan ('id' atau 'en')."""
    global _ACTIVE_LANG
    _ACTIVE_LANG = lang if lang in SUPPORTED_LANGUAGES else "id"
    return _ACTIVE_LANG


def get_active_lang() -> str:
    """Ambil kode bahasa yang sedang aktif."""
    return _ACTIVE_LANG


def tr(key: str, lang: str | None = None, **kwargs: object) -> str:
    """Ambil teks terjemahan berdasarkan key dan bahasa aktif."""
    chosen = lang if lang in SUPPORTED_LANGUAGES else _ACTIVE_LANG
    entry = MESSAGES.get(key)
    if entry is None:
        return key
    template = entry.get(chosen) or entry.get("id") or key
    return template.format(**kwargs) if kwargs else template
