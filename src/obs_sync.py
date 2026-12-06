"""Sinkronisasi server RTMP dan stream key ke profil file serta WebSocket OBS v5."""

from __future__ import annotations

import json
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from .config import OBS_APPDATA

try:
    from websockets.sync.client import connect as ws_connect

    HAS_WEBSOCKETS = True
except ImportError:
    ws_connect = None  # type: ignore[assignment]
    HAS_WEBSOCKETS = False


def update_obs_service_files(
    server: str,
    key: str,
    obs_appdata: Path = OBS_APPDATA,
) -> tuple[bool, str]:
    """Tulis konfigurasi RTMP custom ke service.json di semua profil OBS."""
    if not server or not key or not str(key).strip():
        return False, "Server atau Key kosong"

    profiles_dir = obs_appdata / "basic" / "profiles"
    if not profiles_dir.exists():
        return False, "Folder profil OBS tidak ditemukan"

    service_data = {
        "type": "rtmp_custom",
        "settings": {
            "server": server,
            "use_auth": False,
            "bwtest": False,
            "key": key,
        },
    }

    updated_profiles: list[str] = []
    try:
        for profile_dir in sorted(profiles_dir.iterdir()):
            if not profile_dir.is_dir():
                continue
            service_file = profile_dir / "service.json"
            service_file.write_text(
                json.dumps(service_data, indent=2),
                encoding="utf-8",
            )
            updated_profiles.append(profile_dir.name)
    except Exception as exc:
        return False, f"Gagal update service.json: {exc}"

    if not updated_profiles:
        return False, "Folder profil OBS kosong"

    return True, f"Tersimpan di profil OBS ({', '.join(updated_profiles)})"


@contextmanager
def _obs_ws_session(port: int, timeout: float) -> Iterator[Any]:
    if not HAS_WEBSOCKETS or ws_connect is None:
        raise RuntimeError("Module websockets belum tersedia.")

    uri = f"ws://127.0.0.1:{port}"
    with ws_connect(uri, open_timeout=timeout, close_timeout=timeout) as ws:
        hello = json.loads(ws.recv(timeout=timeout))
        if hello.get("op") != 0:
            raise ValueError("Handshake WebSocket OBS tidak valid.")

        ws.send(json.dumps({"op": 1, "d": {"rpcVersion": 1}}))
        identified = json.loads(ws.recv(timeout=timeout))
        if identified.get("op") != 2:
            raise ValueError("Gagal identifikasi ke OBS WebSocket.")

        yield ws


def _obs_ws_request(
    ws: Any,
    request_type: str,
    request_id: str,
    request_data: dict[str, Any] | None = None,
    timeout: float = 1.5,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "requestType": request_type,
        "requestId": request_id,
    }
    if request_data is not None:
        payload["requestData"] = request_data

    ws.send(json.dumps({"op": 6, "d": payload}))
    while True:
        msg = json.loads(ws.recv(timeout=timeout))
        if msg.get("op") == 7 and msg.get("d", {}).get("requestId") == request_id:
            return msg.get("d", {})


def update_obs_websocket(
    server: str,
    key: str,
    port: int = 4455,
) -> tuple[bool, str]:
    """Kirim stream server, stream key, dan keyint=60 ke OBS yang sedang terbuka."""
    if not server or not key or not str(key).strip():
        return False, "Server atau Key kosong, tidak dikirim."
    if not HAS_WEBSOCKETS:
        return False, "Module websockets belum tersedia."

    try:
        with _obs_ws_session(port=port, timeout=1.5) as ws:
            resp = _obs_ws_request(
                ws,
                request_type="SetStreamServiceSettings",
                request_id="tiktok-fetcher-update",
                request_data={
                    "streamServiceType": "rtmp_custom",
                    "streamServiceSettings": {
                        "server": server,
                        "key": key,
                        "use_auth": False,
                        "bwtest": False,
                    },
                },
                timeout=1.5,
            )

            # Set keyframe interval 2 detik (60 frame pada 30fps / umum untuk x264)
            for req_id, param_name, param_value in (
                ("set_adv", "UseAdvanced", "true"),
                ("set_keyint", "CustomSettings", "keyint=60"),
            ):
                try:
                    ws.send(
                        json.dumps(
                            {
                                "op": 6,
                                "d": {
                                    "requestType": "SetProfileParameter",
                                    "requestId": req_id,
                                    "requestData": {
                                        "parameterCategory": "SimpleOutput",
                                        "parameterName": param_name,
                                        "parameterValue": param_value,
                                    },
                                },
                            }
                        )
                    )
                except Exception:
                    pass

            status = resp.get("requestStatus", {})
            if status.get("result"):
                return True, "OBS Studio aktif: pengaturan stream langsung diperbarui."
            return False, f"OBS menolak update: {status.get('comment', '')}"
    except ValueError as exc:
        return False, str(exc)
    except Exception as exc:
        return False, f"OBS WebSocket offline: {exc}"


def check_obs_stream_active(port: int = 4455) -> bool | None:
    """Cek apakah OBS sedang streaming. Mengembalikan None bila WebSocket tidak aktif."""
    if not HAS_WEBSOCKETS:
        return None

    try:
        with _obs_ws_session(port=port, timeout=0.8) as ws:
            data = _obs_ws_request(
                ws,
                request_type="GetStreamStatus",
                request_id="check_status",
                timeout=0.8,
            )
            return bool(data.get("responseData", {}).get("outputActive", False))
    except Exception:
        return None


def apply_to_obs(
    server: str,
    key: str,
    obs_appdata: Path = OBS_APPDATA,
    port: int = 4455,
) -> dict[str, Any]:
    """Terapkan server dan stream key ke file profil sekaligus WebSocket OBS."""
    if not server or not key:
        return {
            "file_ok": False,
            "file_msg": "Kosong",
            "ws_ok": False,
            "ws_msg": "Kosong",
        }

    file_ok, file_msg = update_obs_service_files(server, key, obs_appdata=obs_appdata)
    ws_ok, ws_msg = update_obs_websocket(server, key, port=port)
    return {
        "file_ok": file_ok,
        "file_msg": file_msg,
        "ws_ok": ws_ok,
        "ws_msg": ws_msg,
    }
