"""Sinkronisasi RTMP dan resolusi video ke profil file serta WebSocket OBS v5."""

from __future__ import annotations

import json
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from .config import OBS_APPDATA, get_resolution_spec, normalize_resolution
from .i18n import tr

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
        return False, tr("obs_empty_creds")

    profiles_dir = obs_appdata / "basic" / "profiles"
    if not profiles_dir.exists():
        return False, tr("obs_profiles_missing")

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
        return False, tr("obs_service_error", err=exc)

    if not updated_profiles:
        return False, tr("obs_profiles_empty")

    return True, tr("obs_service_saved", profiles=", ".join(updated_profiles))


def _update_ini_video_section(ini_text: str, width: int, height: int) -> str:
    """Perbarui BaseCX/BaseCY/OutputCX/OutputCY di bagian [Video] tanpa merusak baris lain."""
    desired = {
        "BaseCX": str(width),
        "BaseCY": str(height),
        "OutputCX": str(width),
        "OutputCY": str(height),
    }
    newline = "\r\n" if "\r\n" in ini_text else "\n"
    lines = ini_text.splitlines()

    result: list[str] = []
    in_video = False
    found_video = False
    written_keys: set[str] = set()

    def flush_missing() -> None:
        for k, v in desired.items():
            if k not in written_keys:
                result.append(f"{k}={v}")
                written_keys.add(k)

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            if in_video:
                flush_missing()
            in_video = stripped.lower() == "[video]"
            if in_video:
                found_video = True
            result.append(line)
            continue

        if in_video and "=" in line and not stripped.startswith((";", "#")):
            key_name = line.split("=", 1)[0].strip()
            if key_name in desired:
                result.append(f"{key_name}={desired[key_name]}")
                written_keys.add(key_name)
                continue

        result.append(line)

    if in_video:
        flush_missing()
    elif not found_video:
        if result and result[-1] != "":
            result.append("")
        result.append("[Video]")
        for k, v in desired.items():
            result.append(f"{k}={v}")

    return newline.join(result) + (newline if ini_text.endswith(("\n", "\r")) or not ini_text else newline)


def update_obs_video_files(
    resolution: str = "9:16",
    obs_appdata: Path = OBS_APPDATA,
) -> tuple[bool, str]:
    """Tulis resolusi canvas dan output ke basic.ini di semua profil OBS."""
    profiles_dir = obs_appdata / "basic" / "profiles"
    if not profiles_dir.exists():
        return False, tr("obs_profiles_missing")

    width, height, label = get_resolution_spec(resolution)
    updated_profiles: list[str] = []
    try:
        for profile_dir in sorted(profiles_dir.iterdir()):
            if not profile_dir.is_dir():
                continue
            ini_file = profile_dir / "basic.ini"
            existing = ini_file.read_text(encoding="utf-8") if ini_file.exists() else ""
            updated_ini = _update_ini_video_section(existing, width=width, height=height)
            ini_file.write_text(updated_ini, encoding="utf-8")
            updated_profiles.append(profile_dir.name)
    except Exception as exc:
        return False, tr("obs_video_error", err=exc)

    if not updated_profiles:
        return False, tr("obs_video_missing")

    return True, tr("obs_video_saved", label=label, profiles=", ".join(updated_profiles))


@contextmanager
def _obs_ws_session(port: int, timeout: float) -> Iterator[Any]:
    if not HAS_WEBSOCKETS or ws_connect is None:
        raise RuntimeError(tr("obs_websockets_missing"))

    uri = f"ws://127.0.0.1:{port}"
    with ws_connect(uri, open_timeout=timeout, close_timeout=timeout) as ws:
        hello = json.loads(ws.recv(timeout=timeout))
        if hello.get("op") != 0:
            raise ValueError(tr("obs_ws_invalid_handshake"))

        ws.send(json.dumps({"op": 1, "d": {"rpcVersion": 1}}))
        identified = json.loads(ws.recv(timeout=timeout))
        if identified.get("op") != 2:
            raise ValueError(tr("obs_ws_identify_failed"))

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


def _sync_obs_websocket(
    server: str,
    key: str,
    resolution: str = "9:16",
    port: int = 4455,
) -> tuple[bool, str, bool, str]:
    """Kirim konfigurasi stream dan resolusi video sekaligus dalam satu sesi WebSocket OBS."""
    if not server or not key or not str(key).strip():
        msg = tr("obs_empty_ws")
        return False, msg, False, msg
    if not HAS_WEBSOCKETS:
        msg = tr("obs_websockets_missing")
        return False, msg, False, msg

    norm_res = normalize_resolution(resolution)
    width, height, _ = get_resolution_spec(norm_res)

    try:
        with _obs_ws_session(port=port, timeout=1.5) as ws:
            stream_resp = _obs_ws_request(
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

            # Set keyframe interval 2 detik (60 frame)
            for req_id, param_name, param_value in (
                ("set_adv", "UseAdvanced", "true"),
                ("set_keyint", "CustomSettings", "keyint=60"),
            ):
                try:
                    _obs_ws_request(
                        ws,
                        request_type="SetProfileParameter",
                        request_id=req_id,
                        request_data={
                            "parameterCategory": "SimpleOutput",
                            "parameterName": param_name,
                            "parameterValue": param_value,
                        },
                        timeout=1.0,
                    )
                except Exception:
                    pass

            video_ok = False
            video_msg = ""
            try:
                video_resp = _obs_ws_request(
                    ws,
                    request_type="SetVideoSettings",
                    request_id="set_video_res",
                    request_data={
                        "baseWidth": width,
                        "baseHeight": height,
                        "outputWidth": width,
                        "outputHeight": height,
                    },
                    timeout=1.5,
                )
                video_status = video_resp.get("requestStatus", {})
                if video_status.get("result"):
                    video_ok = True
                    video_msg = tr(
                        "obs_ws_video_updated",
                        width=width,
                        height=height,
                        res=norm_res,
                    )
                else:
                    video_msg = tr(
                        "obs_ws_video_rejected",
                        comment=video_status.get("comment", ""),
                    )
            except Exception as exc:
                video_msg = tr("obs_ws_video_rejected", comment=exc)

            stream_status = stream_resp.get("requestStatus", {})
            if stream_status.get("result"):
                return True, tr("obs_ws_updated"), video_ok, video_msg
            return (
                False,
                tr("obs_ws_rejected", comment=stream_status.get("comment", "")),
                video_ok,
                video_msg,
            )
    except ValueError as exc:
        msg = str(exc)
        return False, msg, False, msg
    except Exception as exc:
        msg = tr("obs_ws_offline", err=exc)
        return False, msg, False, msg


def update_obs_websocket(
    server: str,
    key: str,
    port: int = 4455,
    resolution: str = "9:16",
) -> tuple[bool, str]:
    """Kirim stream server, stream key, keyint=60, dan resolusi ke OBS yang aktif."""
    ws_ok, ws_msg, _, _ = _sync_obs_websocket(server, key, resolution=resolution, port=port)
    return ws_ok, ws_msg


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
    resolution: str = "9:16",
) -> dict[str, Any]:
    """Terapkan server, stream key, dan resolusi ke file profil serta WebSocket OBS."""
    norm_res = normalize_resolution(resolution)
    width, height, _ = get_resolution_spec(norm_res)

    if not server or not key:
        empty = tr("empty_word")
        return {
            "file_ok": False,
            "file_msg": empty,
            "ws_ok": False,
            "ws_msg": empty,
            "video_file_ok": False,
            "video_file_msg": empty,
            "video_ws_ok": False,
            "video_ws_msg": empty,
            "resolution": norm_res,
            "width": width,
            "height": height,
        }

    file_ok, file_msg = update_obs_service_files(server, key, obs_appdata=obs_appdata)
    video_file_ok, video_file_msg = update_obs_video_files(norm_res, obs_appdata=obs_appdata)
    ws_ok, ws_msg, video_ws_ok, video_ws_msg = _sync_obs_websocket(
        server,
        key,
        resolution=norm_res,
        port=port,
    )
    return {
        "file_ok": file_ok,
        "file_msg": file_msg,
        "ws_ok": ws_ok,
        "ws_msg": ws_msg,
        "video_file_ok": video_file_ok,
        "video_file_msg": video_file_msg,
        "video_ws_ok": video_ws_ok,
        "video_ws_msg": video_ws_msg,
        "resolution": norm_res,
        "width": width,
        "height": height,
    }
