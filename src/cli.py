"""Antarmuka CLI, pemilihan bahasa awal, editor info live, dan loop pemantauan OBS."""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Sequence

from . import __author__
from .config import (
    CACHE_FILE,
    POPULAR_GAMES,
    SETTINGS_FILE,
    TOPIC_OPTIONS,
    clear_screen,
    configure_console_utf8,
    get_resolution_spec,
    load_live_settings,
    normalize_resolution,
    save_live_settings,
    set_clipboard,
)
from .i18n import SUPPORTED_LANGUAGES, set_active_lang, tr
from .obs_sync import apply_to_obs, check_obs_stream_active
from .tiktok_cdp import (
    TikTokCDPEngine,
    confirm_instant_live_on_tiktok,
    end_live_via_cdp,
    has_saved_tiktok_profile,
    init_tiktok_live_session,
    login_tiktok_interactive,
)


def prompt_initial_language(
    settings: dict[str, str],
    settings_file: Path = SETTINGS_FILE,
) -> bool:
    """Tampilkan pilihan bahasa (Indonesia/English) pada pembukaan pertama lalu simpan."""
    saved_lang = settings.get("language", "")
    if saved_lang in SUPPORTED_LANGUAGES:
        set_active_lang(saved_lang)
        return True

    flash_msg = ""
    while True:
        clear_screen()
        if flash_msg:
            print(flash_msg)
        print("=" * 72)
        print(f"  {tr('lang_header', 'id')}")
        print("=" * 72)
        print(tr("lang_opt_1", "id"))
        print(tr("lang_opt_2", "id"))
        print("=" * 72)

        try:
            choice = input(tr("lang_prompt", "id")).strip()
        except (KeyboardInterrupt, EOFError):
            print(tr("exiting", "id"))
            return False

        if choice == "1":
            selected = "id"
            break
        if choice == "2":
            selected = "en"
            break
        if choice.lower() == "q":
            print(tr("exiting", "id"))
            return False
        flash_msg = tr("lang_invalid", "id")

    settings["language"] = selected
    set_active_lang(selected)
    save_live_settings(settings, settings_file=settings_file)
    clear_screen()
    print(tr("lang_saved", selected))
    return True


def _prompt_edit_title(settings: dict[str, str]) -> str:
    clear_screen()
    print("=" * 72)
    print(tr("edit_menu_1").strip())
    print("=" * 72)
    print(tr("edit_title_cur", title=settings.get("title")))
    print(tr("edit_title_hint"))
    print(tr("edit_title_keep"))
    try:
        new_title = input(tr("edit_title_input")).strip()
    except (KeyboardInterrupt, EOFError):
        return ""

    if not new_title:
        return tr("edit_title_unchanged")

    settings["title"] = new_title
    save_live_settings(settings)
    return tr("edit_title_done", title=new_title)


def _prompt_select_topic(settings: dict[str, str]) -> str:
    clear_screen()
    print("=" * 72)
    print(tr("edit_topic_header"))
    print("=" * 72)
    current = settings.get("topic", "").lower()
    for idx, topic in enumerate(TOPIC_OPTIONS, 1):
        marker = tr("marker_active") if topic.lower() == current else ""
        print(f"  [{idx:2d}] {topic}{marker}")
    manual_idx = len(TOPIC_OPTIONS) + 1
    print(tr("edit_topic_manual", idx=manual_idx))
    print("=" * 72)

    try:
        choice = input(tr("edit_topic_input", max_idx=manual_idx)).strip()
    except (KeyboardInterrupt, EOFError):
        return ""

    if not choice.isdigit():
        return tr("invalid_choice")

    idx = int(choice)
    if 1 <= idx <= len(TOPIC_OPTIONS):
        settings["topic"] = TOPIC_OPTIONS[idx - 1]
    elif idx == manual_idx:
        try:
            custom_topic = input(tr("edit_topic_custom")).strip()
        except (KeyboardInterrupt, EOFError):
            return ""
        if not custom_topic:
            return tr("edit_title_unchanged")
        settings["topic"] = custom_topic
    else:
        return tr("invalid_choice")

    save_live_settings(settings)
    return tr("edit_topic_done", topic=settings["topic"])


def _prompt_select_game(settings: dict[str, str]) -> str:
    clear_screen()
    print("=" * 72)
    print(tr("edit_game_header"))
    print("=" * 72)
    current = settings.get("game", "").lower()
    for idx, game in enumerate(POPULAR_GAMES, 1):
        marker = tr("marker_active") if game.lower() == current else ""
        print(f"  [{idx:2d}] {game}{marker}")
    manual_idx = len(POPULAR_GAMES) + 1
    print(tr("edit_game_manual", idx=manual_idx))
    print("=" * 72)

    try:
        choice = input(tr("edit_game_input", max_idx=manual_idx)).strip()
    except (KeyboardInterrupt, EOFError):
        return ""

    if not choice.isdigit():
        return tr("invalid_choice")

    idx = int(choice)
    if 1 <= idx <= len(POPULAR_GAMES):
        settings["game"] = POPULAR_GAMES[idx - 1]
    elif idx == manual_idx:
        try:
            custom_game = input(tr("edit_game_custom")).strip()
        except (KeyboardInterrupt, EOFError):
            return ""
        if not custom_game:
            return tr("edit_title_unchanged")
        settings["game"] = custom_game
    else:
        return tr("invalid_choice")

    settings["topic"] = "Gaming"
    save_live_settings(settings)
    return tr("edit_game_done", game=settings["game"])


def _prompt_select_resolution(settings: dict[str, str]) -> str:
    clear_screen()
    current = normalize_resolution(settings.get("resolution"))
    print("=" * 72)
    print(tr("edit_res_header"))
    print("=" * 72)
    print(tr("edit_res_opt_1", marker=tr("marker_active") if current == "9:16" else ""))
    print(tr("edit_res_opt_2", marker=tr("marker_active") if current == "16:9" else ""))
    print("=" * 72)

    try:
        choice = input(tr("edit_res_input")).strip()
    except (KeyboardInterrupt, EOFError):
        return ""

    if choice == "1":
        settings["resolution"] = "9:16"
    elif choice == "2":
        settings["resolution"] = "16:9"
    else:
        return tr("invalid_choice")

    save_live_settings(settings)
    _, _, label = get_resolution_spec(settings["resolution"])
    return tr("edit_res_done", label=label)


def edit_info_menu(settings: dict[str, str]) -> str:
    """Menu interaktif untuk mengubah judul, topik, game, dan resolusi siaran."""
    flash_msg = ""
    while True:
        clear_screen()
        if flash_msg:
            print(flash_msg)
            flash_msg = ""

        _, _, res_label = get_resolution_spec(settings.get("resolution"))
        print("=" * 72)
        print(tr("edit_menu_title"))
        print("=" * 72)
        print(tr("edit_menu_cur"))
        print(tr("edit_menu_label_title", val=settings.get("title")))
        print(tr("edit_menu_label_topic", val=settings.get("topic")))
        print(tr("edit_menu_label_game", val=settings.get("game")))
        print(tr("edit_menu_label_res", val=res_label))
        print("-" * 72)
        print(tr("edit_menu_actions"))
        print(tr("edit_menu_1"))
        print(tr("edit_menu_2"))
        print(tr("edit_menu_3"))
        print(tr("edit_menu_4"))
        print(tr("edit_menu_5"))
        print(tr("edit_menu_b"))
        print("=" * 72)

        try:
            choice = input(tr("edit_menu_prompt")).strip()
        except (KeyboardInterrupt, EOFError):
            return ""

        if choice == "1":
            flash_msg = _prompt_edit_title(settings)
        elif choice == "2":
            flash_msg = _prompt_select_topic(settings)
        elif choice == "3":
            flash_msg = _prompt_select_game(settings)
        elif choice == "4":
            flash_msg = _prompt_select_resolution(settings)
        elif choice.lower() in ("5", "b", "q", ""):
            save_live_settings(settings)
            return tr("edit_menu_saved")
        else:
            flash_msg = tr("invalid_choice")


def _prompt_main_menu(settings: dict[str, str], initial_msg: str = "") -> bool:
    flash_msg = initial_msg
    while True:
        clear_screen()
        if flash_msg:
            print(flash_msg)
            flash_msg = ""

        session_status = (
            tr("session_saved") if has_saved_tiktok_profile() else tr("session_unlogged")
        )
        _, _, res_label = get_resolution_spec(settings.get("resolution"))
        print("=" * 72)
        print("  TIKTOK TO OBS AUTO-SYNC (9:16 & 16:9)")
        print(f"  by {__author__}")
        print("=" * 72)
        print(tr("main_info_header"))
        print("-" * 72)
        print(tr("main_label_title", val=settings.get("title", "-")))
        print(tr("main_label_topic", val=settings.get("topic", "-")))
        print(tr("main_label_game", val=settings.get("game", "-")))
        print(tr("main_label_res", val=res_label))
        print(tr("main_label_session", val=session_status))
        print("-" * 72)
        print(tr("main_menu_header"))
        print(tr("main_opt_1"))
        print(tr("main_opt_2"))
        print(tr("main_opt_3"))
        print(tr("main_opt_q"))
        print("=" * 72)

        try:
            choice = input(tr("main_prompt")).strip()
        except (KeyboardInterrupt, EOFError):
            print(tr("exiting"))
            return False

        if choice == "1":
            flash_msg = edit_info_menu(settings)
            settings.update(load_live_settings())
        elif choice in ("2", ""):
            clear_screen()
            return True
        elif choice == "3":
            login_ok = login_tiktok_interactive(auto_close_on_ready=False)
            flash_msg = tr("login_saved") if login_ok else ""
        elif choice.lower() == "q":
            print(tr("exiting"))
            return False
        else:
            flash_msg = tr("main_invalid")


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
    ws_status = tr("dash_ws_ok") if obs_res.get("ws_ok") else tr("dash_ws_file")
    width, height, res_label = get_resolution_spec(settings.get("resolution"))
    norm_res = normalize_resolution(settings.get("resolution"))
    if obs_res.get("video_ws_ok"):
        res_status = tr("dash_res_live")
    elif not obs_res.get("ws_ok") and obs_res.get("video_file_ok"):
        res_status = tr("dash_res_file")
    else:
        res_status = tr("dash_res_manual")

    clear_screen()
    print("=" * 72)
    print(tr("dash_title", label=res_label.upper()))
    print("=" * 72)
    print(tr("dash_account"))
    print(tr("dash_info_title", val=settings.get("title")))
    print(tr("dash_info_topic_game", topic=settings.get("topic"), game=settings.get("game")))
    print(tr("dash_rtmp", val=server_url))
    print(tr("dash_key_attached", val=stream_key[:38]))
    print(tr("dash_obs_status", val=ws_status))
    print(tr("dash_res_line", width=width, height=height, res=norm_res, status=res_status))
    print(tr("dash_keyframe"))
    print(tr("dash_auto_end"))
    print("-" * 72)
    print(tr("dash_cta"))
    print("=" * 72)
    print(tr("mon_waiting"))
    print(tr("mon_stop_hint"))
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
            print(tr("mon_obs_detected"))
            print(tr("mon_waiting_golive"))

            live_ok = confirm_instant_live_on_tiktok(cdp, settings, max_wait=45)
            if live_ok:
                print(tr("mon_live_active"))
            else:
                print(tr("mon_golive_unconfirmed"))
            print(tr("mon_finish_hint"))

        elif is_active is False and has_streamed:
            print(tr("mon_obs_stopped"))
            print(tr("mon_closing_tiktok"))
            break

        if has_msvcrt and msvcrt.kbhit():
            msvcrt.getch()
            print(tr("mon_cmd_stop"))
            break

    end_live_via_cdp(cdp)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="tiktok_stream_key_fetcher",
        description=tr("cli_desc"),
    )
    parser.add_argument(
        "--auto",
        "--start",
        action="store_true",
        dest="auto_start",
        help=tr("cli_auto_help"),
    )
    parser.add_argument(
        "--login",
        action="store_true",
        help=tr("cli_login_help"),
    )
    parser.add_argument(
        "--resolution",
        "--res",
        choices=["9:16", "16:9", "19:6"],
        default=None,
        help=tr("cli_res_help"),
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    configure_console_utf8()
    settings = load_live_settings()
    if settings.get("language") in SUPPORTED_LANGUAGES:
        set_active_lang(settings["language"])

    args = parse_args(argv)
    if args.resolution:
        settings["resolution"] = normalize_resolution(args.resolution)

    had_lang = settings.get("language") in SUPPORTED_LANGUAGES
    if not args.auto_start and not prompt_initial_language(settings):
        return 0

    if args.login:
        return 0 if login_tiktok_interactive(auto_close_on_ready=False) else 1

    initial_msg = "" if had_lang or args.auto_start else tr("lang_saved")
    if not args.auto_start and not _prompt_main_menu(settings, initial_msg=initial_msg):
        return 0

    _, _, res_label = get_resolution_spec(settings.get("resolution"))
    print("\n" + "=" * 72)
    print(tr("starting_header"))
    print(tr("starting_title", val=settings.get("title")))
    print(tr("starting_topic", val=settings.get("topic")))
    print(tr("starting_game", val=settings.get("game")))
    print(tr("starting_res", val=res_label))
    print("=" * 72)

    cdp, server_url, stream_key, msg = init_tiktok_live_session(settings)
    if not cdp or not server_url or not stream_key:
        print(tr("fail_header", msg=msg))
        print("-" * 72)
        print(tr("fail_note_1"))
        print(tr("fail_note_2"))
        print("-" * 72)
        try:
            input(tr("press_enter_exit"))
        except (KeyboardInterrupt, EOFError):
            pass
        return 1

    try:
        print(tr("step_apply_obs"))
        obs_res = apply_to_obs(
            server_url,
            stream_key,
            resolution=settings.get("resolution", "9:16"),
        )
        print(f"[OK] {obs_res['ws_msg'] if obs_res['ws_ok'] else obs_res['file_msg']}")
        if obs_res["video_ws_ok"]:
            print(f"[OK] {obs_res['video_ws_msg']}")
        elif not obs_res["ws_ok"] and obs_res["video_file_ok"]:
            print(f"[OK] {obs_res['video_file_msg']}")
        else:
            print(f"[!] {obs_res['video_ws_msg']}")

        _save_stream_cache(server_url, stream_key)
        set_clipboard(stream_key)
        _print_standby_dashboard(settings, server_url, stream_key, obs_res)
        _monitor_obs_and_live(cdp, settings)
    finally:
        cdp.close()

    print(tr("session_finished"))
    time.sleep(3.0)
    return 0
