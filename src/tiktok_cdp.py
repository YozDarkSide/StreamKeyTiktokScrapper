"""Headless Chrome CDP automation for TikTok Live Center."""

from __future__ import annotations

import json
import subprocess
import time
import urllib.request
from pathlib import Path
from typing import Any

from .config import (
    DEFAULT_LIVE_SETTINGS,
    PROFILE_DIR,
    find_free_port,
    get_chrome_path,
    load_live_settings,
)

try:
    from websockets.sync.client import connect as ws_connect

    HAS_WEBSOCKETS = True
except ImportError:
    ws_connect = None  # type: ignore[assignment]
    HAS_WEBSOCKETS = False

PRODUCER_URL = "https://livecenter.tiktok.com/producer"

PORTRAIT_HOOK_JS = r"""
(() => {
    if (window.__tiktok_portrait_hook_installed) return;
    window.__tiktok_portrait_hook_installed = true;

    const extractCreds = (data) => {
        try {
            const d = data && data.data;
            if (!d) return;
            const pushUrls = (d.virtual_stream_info && d.virtual_stream_info.push_urls) || [];
            const pushUrl = pushUrls[0] || (d.stream_url && d.stream_url.rtmp_push_url) || '';
            if (pushUrl) {
                const idx = pushUrl.indexOf('/stream-');
                if (idx !== -1) {
                    window.__virtual_stream_creds = {
                        server: pushUrl.slice(0, idx),
                        key: pushUrl.slice(idx + 1)
                    };
                }
            }
        } catch (e) {}
    };

    const origFetch = window.fetch;
    window.fetch = function(input, init) {
        let url = '';
        try {
            url = (typeof input === 'string') ? input : (input && input.url ? input.url : '');
        } catch (e) {}

        return origFetch.apply(this, arguments).then(res => {
            try {
                if (url && (
                    url.includes('/webcast/room/create_info') ||
                    url.includes('/webcast/room/create/') ||
                    url.includes('/webcast/room/create?') ||
                    url.includes('/webcast/room/info')
                )) {
                    res.clone().json().then(data => {
                        if (url.includes('/webcast/room/create/') || url.includes('/webcast/room/create?')) {
                            window.__room_create_res = data;
                        }
                        extractCreds(data);
                    }).catch(() => {});
                }
            } catch (e) {}
            return res;
        });
    };
})();
"""

_POLL_CREDENTIALS_JS = r"""
(() => {
    if (window.__virtual_stream_creds && window.__virtual_stream_creds.server && window.__virtual_stream_creds.key) {
        return {
            ok: true,
            server: window.__virtual_stream_creds.server,
            key: window.__virtual_stream_creds.key,
            mode: 'v4'
        };
    }

    const inputs = Array.from(document.querySelectorAll('input.tt-live-input')).map(i => i.value);
    if (inputs.length >= 2 && inputs[0] && inputs[1]) {
        return { ok: true, server: inputs[0].trim(), key: inputs[1].trim(), mode: 'legacy' };
    }

    const hasProducerUi = Boolean(
        document.querySelector('.goLiveButton-DXnv7G, .endLiveButton-s7x2IB, .credentialsButton-bHaDsd')
    );
    if (!hasProducerUi) {
        const href = (window.location.href || '').toLowerCase();
        const title = (document.title || '').toLowerCase();
        const loginNode = document.querySelector(
            '[data-e2e="top-login-button"], #header-login-button, a[href*="/login"], [data-e2e="login-modal"]'
        );
        if (
            href.includes('/login') ||
            title.includes('log in') ||
            title === 'login' ||
            title.includes('masuk') ||
            title.includes('sign in') ||
            loginNode
        ) {
            return { loggedOut: true };
        }
    }

    return { waiting: true };
})()
"""

_CHECK_PRODUCER_READY_JS = r"""
(() => {
    const href = (window.location.href || '').toLowerCase();
    if (!href.includes('livecenter.tiktok.com') || href.includes('/login')) {
        return false;
    }
    if (window.__virtual_stream_creds && window.__virtual_stream_creds.server && window.__virtual_stream_creds.key) {
        return true;
    }
    const inputs = Array.from(document.querySelectorAll('input.tt-live-input')).map(i => i.value);
    if (inputs.length >= 2 && inputs[0] && inputs[1]) {
        return true;
    }
    return Boolean(
        document.querySelector('.goLiveButton-DXnv7G, .endLiveButton-s7x2IB, .credentialsButton-bHaDsd')
    );
})()
"""

_ENABLE_AUTO_END_SWITCH_JS = r"""
(() => {
    const divs = Array.from(document.querySelectorAll('div, label, span'));
    for (const d of divs) {
        if (d.innerText && d.innerText.includes('End LIVE video if stream stops')) {
            const sw = d.querySelector('.tux-switch-CROO4u, [role="switch"]')
                || (d.parentElement && d.parentElement.querySelector('.tux-switch-CROO4u, [role="switch"]'))
                || d.querySelector('input[type="checkbox"]');
            if (sw) {
                const isChecked = sw.classList.contains('tux-switch--checked-DNZDje')
                    || sw.getAttribute('aria-checked') === 'true'
                    || (sw.checked === true);
                if (!isChecked) {
                    sw.click();
                    return 'toggled';
                }
            }
        }
    }
    return 'ok';
})()
"""

_TRIGGER_LEGACY_CREDENTIALS_JS = r"""
(() => {
    if (window.__virtual_stream_creds && window.__virtual_stream_creds.server && window.__virtual_stream_creds.key) {
        return {
            status: 'got_credentials',
            server: window.__virtual_stream_creds.server,
            key: window.__virtual_stream_creds.key
        };
    }
    const inputs = Array.from(document.querySelectorAll('input.tt-live-input')).map(i => i.value);
    if (inputs.length >= 2 && inputs[0] && inputs[1]) {
        return { status: 'got_credentials', server: inputs[0].trim(), key: inputs[1].trim() };
    }
    const credBtn = document.querySelector('.credentialsButton-bHaDsd');
    if (credBtn) credBtn.click();
    return { status: 'waiting' };
})()
"""


class TikTokCDPEngine:
    """Thin Chrome DevTools Protocol wrapper for headless TikTok Live automation."""

    def __init__(self) -> None:
        self.chrome_path = get_chrome_path()
        self.port = find_free_port(9222)
        self.proc: subprocess.Popen[bytes] | None = None
        self.ws: Any = None
        self._next_id = 0

    def _new_req_id(self) -> int:
        self._next_id += 1
        return self._next_id

    def build_chrome_cmd(self, headless: bool = True, start_url: str = "about:blank") -> list[str]:
        """Build the Google Chrome CLI command for headless or interactive CDP launch."""
        if not self.chrome_path:
            raise RuntimeError("Google Chrome tidak ditemukan di PC.")

        cmd = [
            self.chrome_path,
            f"--remote-debugging-port={self.port}",
            f"--user-data-dir={PROFILE_DIR}",
            "--no-first-run",
            "--no-default-browser-check",
        ]
        if headless:
            cmd.extend(["--headless=new", "--disable-gpu", "--mute-audio", "--window-size=1920,1080"])
        else:
            cmd.append("--window-size=1280,860")
        cmd.append(start_url)
        return cmd

    def start_browser(self, headless: bool = True, start_url: str = "about:blank") -> None:
        """Launch Chrome with persistent profile and connect via CDP."""
        if not self.chrome_path:
            raise RuntimeError("Google Chrome tidak ditemukan di PC.")
        if not HAS_WEBSOCKETS or ws_connect is None:
            raise RuntimeError("Module websockets belum tersedia.")

        PROFILE_DIR.mkdir(parents=True, exist_ok=True)
        cmd = self.build_chrome_cmd(headless=headless, start_url=start_url)
        self.proc = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        time.sleep(2.0)

        ws_url = self._wait_for_cdp_ws_url()
        if not ws_url:
            raise RuntimeError("Gagal menghubungkan Chrome CDP.")

        self.ws = ws_connect(ws_url, open_timeout=5.0)
        self.send_cdp("Page.enable")
        self.send_cdp("Runtime.enable")
        self.send_cdp("Page.addScriptToEvaluateOnNewDocument", {"source": PORTRAIT_HOOK_JS})

    def _wait_for_cdp_ws_url(self) -> str | None:
        endpoint = f"http://127.0.0.1:{self.port}/json"
        for _ in range(15):
            try:
                with urllib.request.urlopen(endpoint, timeout=1.5) as resp:
                    pages = json.loads(resp.read().decode("utf-8"))
                if pages and "webSocketDebuggerUrl" in pages[0]:
                    return str(pages[0]["webSocketDebuggerUrl"])
            except Exception:
                time.sleep(0.4)
        return None

    def send_cdp(self, method: str, params: dict[str, Any] | None = None) -> int:
        req_id = self._new_req_id()
        msg: dict[str, Any] = {"id": req_id, "method": method}
        if params:
            msg["params"] = params
        self.ws.send(json.dumps(msg))
        return req_id

    def dispatch_mouse_hover(self, x: float, y: float) -> None:
        """Dispatch a real pointer move via CDP to open hover submenus."""
        try:
            self.send_cdp(
                "Input.dispatchMouseEvent",
                {"type": "mouseMoved", "x": float(x), "y": float(y)},
            )
        except Exception:
            pass

    def evaluate_js(self, js: str) -> Any:
        req_id = self._new_req_id()
        msg = {
            "id": req_id,
            "method": "Runtime.evaluate",
            "params": {"expression": js, "returnByValue": True, "awaitPromise": True},
        }
        self.ws.send(json.dumps(msg))

        deadline = time.time() + 8.0
        while time.time() < deadline:
            try:
                raw = self.ws.recv(timeout=1.0)
                data = json.loads(raw)
                if data.get("id") == req_id:
                    return data.get("result", {}).get("result", {}).get("value")
            except Exception:
                pass
        return None

    def navigate(self, url: str) -> None:
        self.send_cdp("Page.navigate", {"url": url})

    def close(self, graceful: bool = False) -> None:
        if graceful and self.ws is not None and self.proc is not None and self.proc.poll() is None:
            try:
                self.send_cdp("Browser.close")
                self.proc.wait(timeout=5.0)
            except Exception:
                pass

        if self.ws is not None:
            try:
                self.ws.close()
            except Exception:
                pass
            self.ws = None

        if self.proc is not None:
            if self.proc.poll() is None:
                try:
                    self.proc.terminate()
                    self.proc.wait(timeout=2.0)
                except Exception:
                    try:
                        self.proc.kill()
                    except Exception:
                        pass
            self.proc = None


def has_saved_tiktok_profile(profile_dir: Path = PROFILE_DIR) -> bool:
    """Return True when the local Chrome profile already has persisted cookies."""
    default_dir = profile_dir / "Default"
    return any(
        (
            (default_dir / "Network" / "Cookies").exists(),
            (default_dir / "Cookies").exists(),
        )
    )


def login_tiktok_interactive(
    auto_close_on_ready: bool = True,
    timeout_seconds: int = 300,
) -> bool:
    """Open a visible Chrome window bound to PROFILE_DIR so the user can log in."""
    print("\n" + "=" * 72)
    print("   🔐 LOGIN AKUN TIKTOK (.tiktok_session)")
    print("=" * 72)
    print("  1. Jendela Google Chrome akan terbuka ke TikTok Live Center.")
    print("  2. Silakan login ke akun TikTok Anda (QR, Email, atau Google).")
    if auto_close_on_ready:
        print("  3. Setelah masuk ke TikTok Live Producer, jendela akan tertutup")
        print("     otomatis dalam beberapa detik (atau tutup Chrome / tekan ENTER).")
    else:
        print("  3. Setelah selesai login atau ganti akun, tutup jendela Chrome")
        print("     (atau tekan ENTER di sini) untuk menyimpan sesi.")
    print("=" * 72)

    cdp = TikTokCDPEngine()
    try:
        cdp.start_browser(headless=False)
        cdp.navigate(PRODUCER_URL)
    except Exception as exc:
        print(f"⚠️ Gagal membuka jendela Chrome untuk login: {exc}")
        cdp.close()
        return False

    try:
        import msvcrt

        has_msvcrt = True
    except ImportError:
        has_msvcrt = False

    deadline = time.time() + timeout_seconds
    try:
        while time.time() < deadline:
            if cdp.proc is not None and cdp.proc.poll() is not None:
                time.sleep(0.5)
                print("[OK] Jendela Chrome ditutup. Sesi login tersimpan.")
                return True

            if auto_close_on_ready:
                try:
                    ready = bool(cdp.evaluate_js(_CHECK_PRODUCER_READY_JS))
                except Exception:
                    ready = False
                if ready:
                    time.sleep(2.0)
                    cdp.close(graceful=True)
                    print("[OK] Login TikTok terdeteksi! Melanjutkan proses...")
                    return True

            if has_msvcrt and msvcrt.kbhit():
                ch = msvcrt.getch()
                if ch in (b"\r", b"\n"):
                    cdp.close(graceful=True)
                    print("[OK] Sesi Chrome disimpan.")
                    return True
                if ch in (b"q", b"Q", b"\x1b"):
                    cdp.close(graceful=True)
                    print("⚠️ Login dibatalkan oleh pengguna.")
                    return False

            time.sleep(1.0)

        cdp.close(graceful=True)
        print("⚠️ Waktu tunggu login habis (5 menit).")
        return False
    finally:
        cdp.close(graceful=True)


def init_tiktok_live_session(
    settings: dict[str, str] | None = None,
    allow_interactive_login: bool = True,
) -> tuple[TikTokCDPEngine | None, str | None, str | None, str]:
    """Open TikTok Producer, extract stream server & key, and keep CDP alive."""
    active_settings = settings or load_live_settings()
    target_title = active_settings.get("title", DEFAULT_LIVE_SETTINGS["title"])
    target_game = active_settings.get("game", DEFAULT_LIVE_SETTINGS["game"])

    if allow_interactive_login and not has_saved_tiktok_profile():
        print("[INFO] Belum ada sesi login TikTok tersimpan. Membuka Chrome untuk login pertama kali...")
        if not login_tiktok_interactive(auto_close_on_ready=True):
            return None, None, None, "Login TikTok dibatalkan atau belum selesai."

    cdp = TikTokCDPEngine()
    try:
        cdp.start_browser(headless=True)
        cdp.navigate(PRODUCER_URL)

        print("[1/4] Memuat TikTok Live Center...")
        server = ""
        key = ""
        is_logged_out = False

        for _ in range(40):
            time.sleep(0.35)
            state = cdp.evaluate_js(_POLL_CREDENTIALS_JS)
            if not state:
                continue
            if state.get("loggedOut"):
                is_logged_out = True
                break
            if state.get("ok"):
                server = state.get("server", "")
                key = state.get("key", "")
                break

        if is_logged_out:
            cdp.close()
            if allow_interactive_login:
                print("[INFO] Sesi TikTok belum login atau kadaluarsa. Membuka Chrome untuk login...")
                if login_tiktok_interactive(auto_close_on_ready=True):
                    return init_tiktok_live_session(active_settings, allow_interactive_login=False)
                return None, None, None, "Login TikTok dibatalkan atau belum selesai."
            return None, None, None, "Sesi TikTok belum login atau sudah kadaluarsa."

        print("[2/4] Menyiapkan Mode Live Otomatis & Info Siaran...")
        cdp.evaluate_js(_ENABLE_AUTO_END_SWITCH_JS)

        print(f"[3/4] Mengambil Stream Key ({target_game} | {target_title})...")
        if not server or not key:
            for _ in range(25):
                time.sleep(0.5)
                action_res = cdp.evaluate_js(_TRIGGER_LEGACY_CREDENTIALS_JS)
                if action_res and action_res.get("status") == "got_credentials":
                    server = action_res.get("server", "")
                    key = action_res.get("key", "")
                    if server and key:
                        break

        if not server or not key:
            cdp.close()
            if allow_interactive_login:
                print("[INFO] Kredensial belum muncul (kemungkinan belum login). Membuka Chrome untuk login...")
                if login_tiktok_interactive(auto_close_on_ready=True):
                    return init_tiktok_live_session(active_settings, allow_interactive_login=False)
            return (
                None,
                None,
                None,
                "Gagal mendapatkan Stream Key dari TikTok. Pastikan akun sudah login & tidak terkena limit siaran.",
            )

        return cdp, server, key, "Berhasil."
    except Exception as exc:
        cdp.close()
        return None, None, None, f"Terjadi kesalahan inisialisasi: {exc}"


def _build_confirm_live_js(
    target_title: str,
    target_topic: str,
    target_game: str,
    topic_attempts: int,
) -> str:
    return f"""(() => {{
        const targetTitleRaw = {json.dumps(target_title)};
        const targetTitle = Array.from(targetTitleRaw).slice(0, 32).join('');
        const targetTopic = {json.dumps(target_topic)};
        const targetGame = {json.dumps(target_game)};

        if (document.querySelector('.endLiveButton-s7x2IB')) {{
            return {{ state: 'ONLINE' }};
        }}

        const allBtns = Array.from(document.querySelectorAll('button'));
        const nowBtn = allBtns.find(b => {{
            const t = (b.innerText || '').trim().toLowerCase();
            return t === 'go live now' || t.includes('live now');
        }});
        if (nowBtn && !nowBtn.disabled) {{
            nowBtn.click();
            return {{ state: 'CLICKED_NOW' }};
        }}

        const modal = document.querySelector('.dialog-b4mDFm, .semi-modal, .tt-live-modal, [role="dialog"]');
        if (modal) {{
            const titleEl = modal.querySelector('textarea[aria-label="LIVE title"], .titleInput-WBCrzx textarea, .titleInput-WBCrzx input, input[placeholder="Add a title"]');
            if (titleEl && targetTitle && titleEl.value !== targetTitle) {{
                const proto = titleEl.tagName === 'TEXTAREA'
                    ? window.HTMLTextAreaElement.prototype
                    : window.HTMLInputElement.prototype;
                const setter = Object.getOwnPropertyDescriptor(proto, 'value').set;
                setter.call(titleEl, targetTitle);
                titleEl.dispatchEvent(new Event('input', {{ bubbles: true }}));
                titleEl.dispatchEvent(new Event('change', {{ bubbles: true }}));
            }}

            let topicReady = true;
            const topicBtn = modal.querySelector('button[aria-label="Topic"], .topicTrigger-roVswW, .topicTriggerError-mc_hru');
            if (topicBtn) {{
                const curTopicText = (topicBtn.innerText || '').trim().toLowerCase();
                const isGaming = !targetTopic || targetTopic.toLowerCase() === 'gaming';
                const desiredLabel = (isGaming && targetGame) ? targetGame.toLowerCase() : (targetTopic || '').toLowerCase();

                const alreadySet = desiredLabel
                    ? (!curTopicText.includes('add topic') && (curTopicText === desiredLabel || curTopicText.includes(desiredLabel)))
                    : !curTopicText.includes('add topic');

                if (!alreadySet) {{
                    topicReady = false;
                    const gameMenu = document.querySelector('.gameMenu-SQQwFc');
                    const searchInput = document.querySelector('.gameSearch-HgO2Su input, input[aria-label="Search"], input[placeholder="Search"]');
                    const topicMenu = document.querySelector('.topicMenu-CL6EYb');

                    if (gameMenu && searchInput && isGaming && targetGame) {{
                        if (searchInput.value !== targetGame) {{
                            const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
                            setter.call(searchInput, targetGame);
                            searchInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
                            searchInput.dispatchEvent(new Event('change', {{ bubbles: true }}));
                            return {{ state: 'TYPED_GAME_SEARCH' }};
                        }}
                        const gameItems = Array.from(document.querySelectorAll('.gameItem-gT7qBQ, .gameItemSelected-jRdzmK'));
                        const exactGame = gameItems.find(el => (el.innerText || '').trim().toLowerCase() === targetGame.toLowerCase())
                            || gameItems.find(el => (el.innerText || '').trim().toLowerCase().includes(targetGame.toLowerCase()));
                        if (exactGame) {{
                            exactGame.click();
                            return {{ state: 'CLICKED_GAME_ITEM', game: targetGame }};
                        }}
                    }} else if (topicMenu) {{
                        const chips = Array.from(topicMenu.querySelectorAll('.historyChip-W9wt3r, .historyChipActive-nsiFLC'));
                        const matchChip = chips.find(c => {{
                            const ct = ((c.getAttribute('title') || '') + ' ' + (c.innerText || '')).toLowerCase();
                            return desiredLabel && ct.includes(desiredLabel);
                        }});
                        if (matchChip) {{
                            matchChip.click();
                            return {{ state: 'CLICKED_HISTORY_CHIP' }};
                        }}

                        const opts = Array.from(topicMenu.querySelectorAll('[class*="-option"]'));
                        const wantCat = isGaming ? 'gaming' : (targetTopic || '').toLowerCase();
                        const catEl = opts.find(el => (el.innerText || '').trim().toLowerCase() === wantCat)
                            || opts.find(el => (el.innerText || '').trim().toLowerCase().includes(wantCat));
                        if (catEl) {{
                            if (isGaming) {{
                                catEl.dispatchEvent(new MouseEvent('mouseover', {{ bubbles: true }}));
                                catEl.dispatchEvent(new MouseEvent('mouseenter', {{ bubbles: true }}));
                                const rect = catEl.getBoundingClientRect();
                                return {{ state: 'HOVER_GAMING', x: rect.left + rect.width / 2, y: rect.top + rect.height / 2 }};
                            }}
                            catEl.click();
                            return {{ state: 'CLICKED_TOPIC_OPT' }};
                        }}
                    }} else {{
                        topicBtn.click();
                        return {{ state: 'OPENED_TOPIC_MENU' }};
                    }}
                }}
            }} else {{
                const fallbackBtn = modal.querySelector('.TopicRecommendItem-jk7sax')
                    || modal.querySelector('[title=' + JSON.stringify(targetGame) + ']');
                if (fallbackBtn) fallbackBtn.click();
            }}

            if (topicReady || {topic_attempts} >= 12) {{
                const footerBtns = Array.from(modal.querySelectorAll('footer button, .footer-KXSDKg button, button'));
                const submitBtn = footerBtns.find(b => {{
                    const t = (b.innerText || '').trim().toLowerCase();
                    return t === 'go live' || (t.includes('save') && t.includes('live')) || t === 'save & go live';
                }});
                if (submitBtn && !submitBtn.disabled) {{
                    submitBtn.click();
                    return {{ state: 'CLICKED_MODAL_GOLIVE' }};
                }}
            }}
            return {{ state: 'WAITING_MODAL_READY', topicReady }};
        }}

        const goLiveBtn = document.querySelector('.goLiveButton-DXnv7G')
            || allBtns.find(b => (b.innerText || '').trim() === 'Go LIVE');
        if (goLiveBtn && !goLiveBtn.disabled) {{
            goLiveBtn.click();
            return {{ state: 'CLICKED_HEADER_GOLIVE' }};
        }}

        return {{ state: 'WAITING_STREAM_DETECT' }};
    }})()"""


def confirm_instant_live_on_tiktok(
    cdp: TikTokCDPEngine,
    settings: dict[str, str] | None = None,
    max_wait: int = 45,
) -> bool:
    """Fill LIVE metadata and press Go LIVE automatically once OBS signal arrives."""
    active_settings = settings or load_live_settings()
    target_title = active_settings.get("title", DEFAULT_LIVE_SETTINGS["title"])
    target_topic = active_settings.get("topic", DEFAULT_LIVE_SETTINGS["topic"])
    target_game = active_settings.get("game", DEFAULT_LIVE_SETTINGS["game"])

    deadline = time.time() + max_wait
    topic_attempts = 0

    while time.time() < deadline:
        state = cdp.evaluate_js(
            _build_confirm_live_js(target_title, target_topic, target_game, topic_attempts)
        )
        if state:
            state_name = state.get("state")
            if state_name in ("CLICKED_NOW", "ONLINE"):
                return True
            if state_name == "HOVER_GAMING":
                cdp.dispatch_mouse_hover(state.get("x", 0), state.get("y", 0))
                topic_attempts += 1
            elif state_name in ("OPENED_TOPIC_MENU", "TYPED_GAME_SEARCH", "WAITING_MODAL_READY"):
                topic_attempts += 1
            elif state_name == "CLICKED_MODAL_GOLIVE":
                for _ in range(25):
                    time.sleep(0.2)
                    done = cdp.evaluate_js(
                        """(() => {
                            if (document.querySelector('.endLiveButton-s7x2IB')) return 'ONLINE';
                            if (window.__room_create_res && window.__room_create_res.status_code === 0) return 'ROOM_CREATED';
                            return null;
                        })()"""
                    )
                    if done:
                        return True
        time.sleep(0.25)

    return False


def end_live_via_cdp(cdp: TikTokCDPEngine) -> None:
    """End an active TikTok LIVE session via an open CDP browser session."""
    try:
        res = cdp.evaluate_js(
            """(() => {
                const powerBtn = document.querySelector('.endLiveButton-s7x2IB')
                    || document.querySelector('button[aria-describedby="golive-button-status"]')
                    || Array.from(document.querySelectorAll('button')).find(b => (b.innerText || '').trim().toLowerCase().includes('end live'));
                if (powerBtn) {
                    powerBtn.click();
                    return 'clicked_power';
                }
                const goLiveBtn = document.querySelector('.goLiveButton-DXnv7G')
                    || Array.from(document.querySelectorAll('button')).find(b => (b.innerText || '').trim() === 'Go LIVE');
                const body = (document.body && document.body.innerText) || '';
                if (goLiveBtn || body.includes('Connect your encoder')) {
                    return 'already_ended';
                }
                return 'not_found';
            })()"""
        )

        if res == "already_ended":
            print("[OK] Siaran live TikTok sudah dalam posisi non-aktif.")
            return

        confirm_res = "confirm_not_found"
        for _ in range(15):
            time.sleep(0.3)
            confirm_res = cdp.evaluate_js(
                """(() => {
                    const endNowBtn = document.querySelector('.tt-live-modal-ok-btn')
                        || Array.from(document.querySelectorAll('button')).find(b => (b.innerText || '').trim().toLowerCase() === 'end now');
                    if (endNowBtn && !endNowBtn.disabled) {
                        endNowBtn.click();
                        return 'ended';
                    }
                    return 'confirm_not_found';
                })()"""
            )
            if confirm_res == "ended":
                break

        time.sleep(1.5)
        if confirm_res == "ended" or res == "clicked_power":
            print("[OK] Siaran live TikTok telah resmi diakhiri (End now berhasil).")
        else:
            print("[INFO] Sinyal penghentian telah dikirim ke TikTok.")
    except Exception as exc:
        print(f"[CATATAN] Penghentian live: {exc}")


def end_live_on_tiktok() -> None:
    """Fallback standalone routine to close an active TikTok LIVE stream."""
    print("\n[INFO] Menghubungi TikTok Live Center untuk mematikan siaran live...")
    cdp = TikTokCDPEngine()
    try:
        cdp.start_browser()
        cdp.navigate(PRODUCER_URL)
        time.sleep(3.5)
        end_live_via_cdp(cdp)
    finally:
        cdp.close()
