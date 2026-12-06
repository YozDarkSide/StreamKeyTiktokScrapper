@echo off
chcp 65001 > nul
title TikTok Live Stream Key - OBS Auto-Sync
color 0B
cd /d "%~dp0"

python -u -B tiktok_stream_key_fetcher.py %*
if errorlevel 1 (
    echo.
    echo [ERROR] Terjadi kendala saat menjalankan program.
    pause
)
