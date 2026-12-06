"""Konfigurasi path, helper sistem Windows, dan penyimpanan setting live."""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
import warnings
from pathlib import Path
from typing import Sequence

from .i18n import SUPPORTED_LANGUAGES, tr

warnings.filterwarnings("ignore", category=DeprecationWarning)

BASE_DIR = Path(__file__).resolve().parent.parent
PROFILE_DIR = BASE_DIR / ".tiktok_session"
CACHE_FILE = BASE_DIR / "tiktok_last_stream_key.json"
SETTINGS_FILE = BASE_DIR / "tiktok_live_settings.json"
OBS_APPDATA = Path(os.path.expandvars(r"%APPDATA%\obs-studio"))

CHROME_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe")),
]

DEFAULT_LIVE_SETTINGS: dict[str, str] = {
    "language": "",
    "title": "Live Gaming Stream",
    "topic": "Gaming",
    "game": "Roblox",
    "resolution": "9:16",
}

RESOLUTION_PRESETS: dict[str, tuple[int, int, str]] = {
    "9:16": (1080, 1920, "Portrait 9:16 (1080x1920)"),
    "16:9": (1920, 1080, "Landscape 16:9 (1920x1080)"),
}


def normalize_resolution(value: str | None) -> str:
    """Normalisasi nilai rasio live ke '9:16' atau '16:9'."""
    raw = (value or "").strip().lower()
    if raw in ("16:9", "19:6", "landscape", "horizontal"):
        return "16:9"
    return "9:16"


def get_resolution_spec(resolution: str | None) -> tuple[int, int, str]:
    """Ambil (width, height, label) dari preset resolusi aktif."""
    norm = normalize_resolution(resolution)
    return RESOLUTION_PRESETS[norm]

TOPIC_OPTIONS = [
    "Gaming",
    "Chat & Interview",
    "Music",
    "Dance",
    "Beauty & Fashion",
    "Fitness & Sports",
    "Food",
    "Education",
    "Shopping",
    "News & Event",
]

POPULAR_GAMES = [
    "Roblox",
    "Mobile Legends: Bang Bang",
    "Garena Free Fire",
    "PUBG Mobile",
    "Grand Theft Auto V",
    "Minecraft",
    "VALORANT",
    "Point Blank",
    "EA SPORTS FC Mobile",
    "Honor of Kings",
    "Clash of Clans",
    "Growtopia",
    "Genshin Impact",
]


def configure_console_utf8() -> None:
    """Pastikan stdout/stderr di Windows memakai UTF-8."""
    if sys.platform != "win32":
        return
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def clear_screen() -> None:
    """Bersihkan layar terminal saat dijalankan di console interaktif."""
    if not sys.stdout.isatty():
        return
    if sys.platform == "win32":
        os.system("cls")
    else:
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()


def render_screen(lines: Sequence[str], animate: bool = True, pre_delay: float = 0.15) -> None:
    """Bersihkan layar lalu tampilkan baris teks dengan animasi ketik dari atas ke bawah."""
    clear_screen()
    if not animate or not sys.stdout.isatty():
        for line in lines:
            print(line)
        return

    if pre_delay > 0:
        time.sleep(pre_delay)

    for line in lines:
        if not line:
            print()
            continue

        stripped = line.strip()
        is_border = len(stripped) >= 8 and set(stripped) <= {"=", "-"}
        rate = 950.0 if is_border else 240.0
        pos = 0
        total = len(line)
        started = time.perf_counter()

        while pos < total:
            time.sleep(0.01)
            elapsed = time.perf_counter() - started
            target = min(total, max(pos + 1, int(elapsed * rate)))
            sys.stdout.write(line[pos:target])
            sys.stdout.flush()
            pos = target
        sys.stdout.write("\n")
        sys.stdout.flush()


def show_notice(message: str, pause: float = 0.85) -> None:
    """Tampilkan pesan status sebentar lalu beri jeda sebelum layar dibersihkan."""
    if message:
        print(f"\n{message}")
    if sys.stdout.isatty() and pause > 0:
        time.sleep(pause)


def get_chrome_path() -> str | None:
    """Cari lokasi executable Google Chrome yang terpasang."""
    for candidate in CHROME_CANDIDATES:
        if candidate.exists():
            return str(candidate)
    return None


def find_free_port(start: int = 9222) -> int:
    """Cari port TCP lokal yang kosong untuk debugging Chrome."""
    for port in range(start, start + 50):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(0.2)
                if sock.connect_ex(("127.0.0.1", port)) != 0:
                    return port
        except OSError:
            continue
    return start


def set_clipboard(text: str) -> bool:
    """Salin teks ke clipboard Windows."""
    if not text:
        return False

    creationflags = 0x08000000 if sys.platform == "win32" else 0
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", "$input | Set-Clipboard"],
            input=text,
            text=True,
            encoding="utf-8",
            creationflags=creationflags,
            timeout=3,
            check=True,
        )
        return True
    except Exception:
        pass

    try:
        subprocess.run(
            ["clip"],
            input=text.encode("utf-8"),
            creationflags=creationflags,
            timeout=3,
            check=True,
        )
        return True
    except Exception:
        return False


def load_live_settings(settings_file: Path | None = None) -> dict[str, str]:
    """Baca bahasa, judul, topik, game, dan resolusi siaran dari file JSON."""
    target_file = settings_file or SETTINGS_FILE
    if not target_file.exists():
        return dict(DEFAULT_LIVE_SETTINGS)

    try:
        data = json.loads(target_file.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            return dict(DEFAULT_LIVE_SETTINGS)
        lang = str(data.get("language", "")).strip().lower()
        return {
            "language": lang if lang in SUPPORTED_LANGUAGES else "",
            "title": str(data.get("title", DEFAULT_LIVE_SETTINGS["title"])),
            "topic": str(data.get("topic", DEFAULT_LIVE_SETTINGS["topic"])),
            "game": str(data.get("game", DEFAULT_LIVE_SETTINGS["game"])),
            "resolution": normalize_resolution(str(data.get("resolution", DEFAULT_LIVE_SETTINGS["resolution"]))),
        }
    except Exception:
        return dict(DEFAULT_LIVE_SETTINGS)


def save_live_settings(
    settings: dict[str, str],
    settings_file: Path | None = None,
) -> bool:
    """Simpan pengaturan live ke file JSON."""
    target_file = settings_file or SETTINGS_FILE
    try:
        target_file.parent.mkdir(parents=True, exist_ok=True)
        target_file.write_text(
            json.dumps(settings, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        return True
    except Exception as exc:
        print(tr("save_settings_error", err=exc))
        return False
