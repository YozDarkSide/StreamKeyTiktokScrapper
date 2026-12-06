"""Project paths, constants, system helpers, and live settings persistence."""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import warnings
from pathlib import Path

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
    "title": "Live Gaming Stream",
    "topic": "Gaming",
    "game": "Roblox",
}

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
    """Force UTF-8 stdout/stderr encoding on Windows consoles."""
    if sys.platform != "win32":
        return
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def get_chrome_path() -> str | None:
    """Return the first installed Google Chrome executable path, if any."""
    for candidate in CHROME_CANDIDATES:
        if candidate.exists():
            return str(candidate)
    return None


def find_free_port(start: int = 9222) -> int:
    """Find an unused local TCP port for Chrome remote debugging."""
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
    """Copy text to the Windows clipboard via PowerShell or clip fallback."""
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


def load_live_settings(settings_file: Path = SETTINGS_FILE) -> dict[str, str]:
    """Load TikTok live stream title, topic, and game from JSON."""
    if not settings_file.exists():
        return dict(DEFAULT_LIVE_SETTINGS)

    try:
        data = json.loads(settings_file.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return dict(DEFAULT_LIVE_SETTINGS)
        return {
            key: str(data.get(key, default_val))
            for key, default_val in DEFAULT_LIVE_SETTINGS.items()
        }
    except Exception:
        return dict(DEFAULT_LIVE_SETTINGS)


def save_live_settings(
    settings: dict[str, str],
    settings_file: Path = SETTINGS_FILE,
) -> bool:
    """Persist TikTok live stream settings to JSON."""
    try:
        settings_file.parent.mkdir(parents=True, exist_ok=True)
        settings_file.write_text(
            json.dumps(settings, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return True
    except Exception as exc:
        print(f"⚠️ Gagal menyimpan pengaturan: {exc}")
        return False
