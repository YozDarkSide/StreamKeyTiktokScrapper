"""Interactive CLI menu, live metadata editor, and OBS monitoring loop."""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from typing import Sequence

from .config import (
    CACHE_FILE,
    POPULAR_GAMES,
    TOPIC_OPTIONS,
    configure_console_utf8,
    load_live_settings,
    save_live_settings,
    set_clipboard,
)
from .obs_sync import apply_to_obs, check_obs_stream_active
from .tiktok_cdp import (
    TikTokCDPEngine,
    confirm_instant_live_on_tiktok,
    end_live_via_cdp,
    has_saved_tiktok_profile,
    init_tiktok_live_session,
    login_tiktok_interactive,
)


def _prompt_edit_title(settings: dict[str, str]) -> None:
    print("\n" + "-" * 72)
    print(f"Judul / Tagar saat ini: {settings.get('title')}")
    print("Ketik Deskripsi / Judul & Tagar baru Anda (Contoh: Mabar Seru Bareng Penonton #Roblox)")
    print("(Tekan ENTER langsung tanpa mengetik jika tidak ingin mengubah)")
    try:
        new_title = input(">> Judul baru: ").strip()
    except (KeyboardInterrupt, EOFError):
        return

    if not new_title:
        print("⚠️ Tidak ada perubahan.")
        return

    settings["title"] = new_title
    save_live_settings(settings)
    print(f'✅ Deskripsi/Judul berhasil diubah menjadi: "{new_title}"')


def _prompt_select_topic(settings: dict[str, str]) -> None:
    print("\n" + "-" * 72)
    print("PILIH KATEGORI TOPIK SIARAN TIKTOK:")
    current = settings.get("topic", "").lower()
    for idx, topic in enumerate(TOPIC_OPTIONS, 1):
        marker = " [AKTIF]" if topic.lower() == current else ""
        print(f"  [{idx:2d}] {topic}{marker}")
    manual_idx = len(TOPIC_OPTIONS) + 1
    print(f"  [{manual_idx:2d}] Tulis topik lainnya secara manual...")

    try:
        choice = input(f">> Pilih topik [1-{manual_idx}]: ").strip()
    except (KeyboardInterrupt, EOFError):
        return

    if not choice.isdigit():
        print("⚠️ Pilihan tidak valid.")
        return

    idx = int(choice)
    if 1 <= idx <= len(TOPIC_OPTIONS):
        settings["topic"] = TOPIC_OPTIONS[idx - 1]
    elif idx == manual_idx:
        try:
            custom_topic = input(">> Masukkan nama topik: ").strip()
        except (KeyboardInterrupt, EOFError):
            return
        if not custom_topic:
            return
        settings["topic"] = custom_topic
    else:
        print("⚠️ Pilihan tidak valid.")
        return

    save_live_settings(settings)
    print(f'✅ Topik berhasil diubah menjadi: "{settings["topic"]}"')


def _prompt_select_game(settings: dict[str, str]) -> None:
    print("\n" + "-" * 72)
    print("PILIH GAME TIKTOK:")
    current = settings.get("game", "").lower()
    for idx, game in enumerate(POPULAR_GAMES, 1):
        marker = " [AKTIF]" if game.lower() == current else ""
        print(f"  [{idx:2d}] {game}{marker}")
    manual_idx = len(POPULAR_GAMES) + 1
    print(f"  [{manual_idx:2d}] Tulis nama game lainnya secara manual...")

    try:
        choice = input(f">> Pilih game [1-{manual_idx}]: ").strip()
    except (KeyboardInterrupt, EOFError):
        return

    if not choice.isdigit():
        print("⚠️ Pilihan tidak valid.")
        return

    idx = int(choice)
    if 1 <= idx <= len(POPULAR_GAMES):
        settings["game"] = POPULAR_GAMES[idx - 1]
    elif idx == manual_idx:
        try:
            custom_game = input(">> Masukkan nama game: ").strip()
        except (KeyboardInterrupt, EOFError):
            return
        if not custom_game:
            return
        settings["game"] = custom_game
    else:
        print("⚠️ Pilihan tidak valid.")
        return

    settings["topic"] = "Gaming"
    save_live_settings(settings)
    print(f'✅ Game berhasil diubah menjadi: "{settings["game"]}" (Topik: Gaming)')


def edit_info_menu(settings: dict[str, str]) -> None:
    """Interactive submenu for editing stream title, topic, and game."""
    while True:
        print("\n" + "=" * 72)
        print("   ✏️   MENU EDIT INFORMASI LIVE TIKTOK")
        print("=" * 72)
        print("  Info Siaran Saat Ini:")
        print(f"  [1] Deskripsi / Judul & Tagar : {settings.get('title')}")
        print(f"  [2] Kategori Topik Siaran     : {settings.get('topic')}")
        print(f"  [3] Nama Game                 : {settings.get('game')}")
        print("-" * 72)
        print("  PILIH YANG INGIN DIEDIT:")
        print("  [1] Ubah Deskripsi / Judul & Tagar")
        print("  [2] Ubah Kategori Topik Siaran (Gaming, Music, Chat, dll)")
        print("  [3] Ubah Game (Roblox, MLBB, Free Fire, dll)")
        print("  [4] Simpan & Kembali ke Menu Utama")
        print("  [B] Kembali ke Menu Utama (Batal)")
        print("=" * 72)

        try:
            choice = input(">> Masukkan pilihan [1-4 / B]: ").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if choice == "1":
            _prompt_edit_title(settings)
        elif choice == "2":
            _prompt_select_topic(settings)
        elif choice == "3":
            _prompt_select_game(settings)
        elif choice.lower() in ("4", "b", "q", ""):
            save_live_settings(settings)
            print("💾 Pengaturan tersimpan. Kembali ke Menu Utama...")
            break


def _prompt_main_menu(settings: dict[str, str]) -> bool:
    """Display main menu. Return True to start live sync, False to exit."""
    while True:
        session_status = (
            "Tersimpan (.tiktok_session)"
            if has_saved_tiktok_profile()
            else "Belum Login (Chrome akan terbuka otomatis saat Mulai Live)"
        )
        print("\n" + "=" * 72)
        print("   🚀 TIKTOK TO OBS SYNC (FULL SCREEN 9:16 VERTICAL - AUTO SYNC)")
        print("   Mode CLI Otomatis: Anti-Kedorong & Ramah RAM/CPU (0 MB)")
        print("=" * 72)
        print("\n📋 INFORMASI SIARAN LIVE TIKTOK (TERSAVE):")
        print("-" * 72)
        print(f"  [1] Deskripsi / Judul & Tagar : {settings.get('title', '-')}")
        print(f"  [2] Kategori Topik Siaran     : {settings.get('topic', '-')}")
        print(f"  [3] Nama Game                 : {settings.get('game', '-')}")
        print(f"  [*] Status Sesi Login         : {session_status}")
        print("-" * 72)
        print("PILIHAN MENU:")
        print("  [1] ✏️  Edit Info Live (Ubah Deskripsi/Tagar, Topik, atau Game)")
        print("  [2] 🚀 Mulai Live (Gunakan info di atas & langsung sinkron ke OBS)")
        print("  [3] 🔐 Login / Ganti Akun TikTok (Buka jendela Chrome sesi lokal)")
        print("  [Q] ❌ Keluar")
        print("=" * 72)

        try:
            choice = input(">> Masukkan pilihan [1/2/3] (Tekan ENTER untuk langsung Mulai Live): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nKeluar dari program.")
            return False

        if choice == "1":
            edit_info_menu(settings)
            settings.update(load_live_settings())
        elif choice in ("2", ""):
            return True
        elif choice == "3":
            login_tiktok_interactive(auto_close_on_ready=False)
        elif choice.lower() == "q":
            print("\nKeluar dari program.")
            return False
        else:
            print("⚠️ Pilihan tidak valid. Silakan ketik 1, 2, 3, atau tekan ENTER.")


def _save_stream_cache(server_url: str, stream_key: str) -> None:
    try:
        CACHE_FILE.write_text(
            json.dumps(
                {
                    "server": server_url,
                    "key": stream_key,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                },
                indent=2,
            ),
            encoding="utf-8",
        )
    except Exception:
        pass


def _print_standby_dashboard(
    settings: dict[str, str],
    server_url: str,
    stream_key: str,
    obs_res: dict[str, object],
) -> None:
    ws_status = "[TERHUBUNG REALTIME]" if obs_res.get("ws_ok") else "[TERSIMPAN DI FILE PROFIL OBS]"
    print("\n" + "=" * 72)
    print("   🔴 OBS STUDIO SIAP LIVE - MODE FULL SCREEN VERTICAL HP")
    print("=" * 72)
    print("  Akun TikTok  : Sesi Chrome (.tiktok_session)")
    print(f"  Judul / Tagar: {settings.get('title')}")
    print(f"  Topik / Game : {settings.get('topic')} - {settings.get('game')}")
    print(f"  Server RTMP  : {server_url}")
    print(f"  Stream Key   : {stream_key[:38]}... [TERPASANG DI OBS]")
    print("  Format Mode  : FULL SCREEN 9:16 (PORTRAIT NATIVE - ANTI KEDORONG)")
    print(f"  Status OBS   : {ws_status}")
    print("  Keyframe OBS : 2.0 Detik (keyint=60) [TERKUNCI SEMPURNA]")
    print("  Delay Siaran : 0 DETIK (INSTANT HANDSHAKE AKTIF)")
    print("  Auto-End     : AKTIF (Live TikTok otomatis mati saat OBS 'Stop Streaming')")
    print("-" * 72)
    print("  ✅ SEMUANYA SUDAH SIAP!")
    print("  👉 Silakan buka OBS Studio dan langsung klik tombol [Start Streaming]!")
    print("=" * 72)
    print("\n[SISTEM MONITORING REAL-TIME AKTIF]")
    print("  Status: Menunggu Anda mengklik 'Start Streaming' di OBS Studio...")
    print("  💡 KETIKA SELESAI: Cukup klik 'Stop Streaming' di OBS,")
    print("     TikTok akan OTOMATIS dimatikan (tanpa perlu sentuh CMD ini).")
    print("  💡 (Atau Anda juga bisa tekan [ENTER] / [Q] di jendela ini kapan saja).")
    print("-" * 72)


def _monitor_obs_and_live(cdp: TikTokCDPEngine, settings: dict[str, str]) -> None:
    has_streamed = False
    try:
        import msvcrt

        has_msvcrt = True
    except ImportError:
        has_msvcrt = False

    while True:
        time.sleep(0.25)

        is_active = check_obs_stream_active()
        if is_active is True and not has_streamed:
            has_streamed = True
            print("\n🟢 [OBS AKTIF] Sinyal siaran OBS terdeteksi!")
            print("   ⚡ Menunggu TikTok menerima sinyal & otomatis menekan Go LIVE...")

            live_ok = confirm_instant_live_on_tiktok(cdp, settings, max_wait=45)
            if live_ok:
                print("   🚀 [ON-AIR] Siaran TikTok Anda LANGSUNG AKTIF dengan info live Anda!")
            else:
                print(
                    "   ⚠️ [PERHATIAN] Sinyal OBS aktif, namun tombol Go LIVE belum "
                    "terkonfirmasi otomatis (cek TikTok Producer)."
                )
            print("   👉 Saat selesai siaran, cukup klik 'Stop Streaming' di OBS.\n")

        elif is_active is False and has_streamed:
            print("\n🛑 [OBS BERHENTI] Tombol 'Stop Streaming' ditekan di OBS Studio!")
            print("[TIKTOK] Otomatis mematikan siaran live di TikTok sekarang...")
            break

        if has_msvcrt and msvcrt.kbhit():
            msvcrt.getch()
            print("\n⌨️  [CMD] Perintah penghentian manual diterima dari keyboard.")
            break

    end_live_via_cdp(cdp)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="tiktok_stream_key_fetcher",
        description="Ambil Server URL dan Stream Key TikTok Live lalu pasang otomatis ke OBS Studio.",
    )
    parser.add_argument(
        "--auto",
        "--start",
        action="store_true",
        dest="auto_start",
        help="Lewati menu interaktif dan langsung ambil key lalu sinkron ke OBS.",
    )
    parser.add_argument(
        "--login",
        action="store_true",
        help="Buka jendela Chrome sesi lokal untuk login atau ganti akun TikTok.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    configure_console_utf8()
    args = parse_args(argv)
    settings = load_live_settings()

    if args.login:
        return 0 if login_tiktok_interactive(auto_close_on_ready=False) else 1

    if not args.auto_start and not _prompt_main_menu(settings):
        return 0

    print("\n" + "=" * 72)
    print("   MEMULAI LIVE TIKTOK DENGAN INFORMASI:")
    print(f"   * Judul / Tagar : {settings.get('title')}")
    print(f"   * Topik Siaran  : {settings.get('topic')}")
    print(f"   * Game          : {settings.get('game')}")
    print("=" * 72)

    cdp, server_url, stream_key, msg = init_tiktok_live_session(settings)
    if not cdp or not server_url or not stream_key:
        print(f"\n[GAGAL] {msg}")
        print("-" * 72)
        print("PERHATIAN: Stream Key TikTok bersifat sekali pakai (one-time session).")
        print("Sistem tidak menggunakan cache lama agar live Anda tidak gagal.")
        print("Silakan tutup jendela ini dan jalankan ulang program.")
        print("-" * 72)
        try:
            input("\n>> Tekan [ENTER] untuk keluar...")
        except (KeyboardInterrupt, EOFError):
            pass
        return 1

    try:
        print("\n[4/4] Memasang otomatis ke OBS Studio...")
        obs_res = apply_to_obs(server_url, stream_key)
        print(f"[OK] {obs_res['ws_msg'] if obs_res['ws_ok'] else obs_res['file_msg']}")

        _save_stream_cache(server_url, stream_key)
        set_clipboard(stream_key)
        _print_standby_dashboard(settings, server_url, stream_key, obs_res)
        _monitor_obs_and_live(cdp, settings)
    finally:
        cdp.close()

    print("\n[OK] Siaran selesai dengan sukses. Sampai jumpa di live berikutnya!")
    time.sleep(3.0)
    return 0
