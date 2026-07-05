"""
downloader.py — wraps yt-dlp for info extraction and actual downloading.
All heavy logic lives here so routes stay thin.
"""

import logging
import re
import math
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp

log = logging.getLogger(__name__)


# ── Platform detection ────────────────────────────────────────
PLATFORM_MAP = {
    "youtube.com": "YouTube", "youtu.be": "YouTube",
    "instagram.com": "Instagram",
    "twitter.com": "Twitter", "x.com": "Twitter",
    "facebook.com": "Facebook", "fb.com": "Facebook",
    "tiktok.com": "TikTok",
    "vimeo.com": "Vimeo",
    "dailymotion.com": "Dailymotion",
    "reddit.com": "Reddit",
    "twitch.tv": "Twitch",
    "soundcloud.com": "SoundCloud",
}

def detect_platform(url: str) -> str:
    try:
        host = urlparse(url).netloc.lower().lstrip("www.")
        for domain, name in PLATFORM_MAP.items():
            if domain in host:
                return name
        return "Other"
    except Exception:
        return "Unknown"


def human_filesize(nbytes) -> str:
    """Convert bytes to human-readable string."""
    if not nbytes:
        return "Unknown"
    nbytes = int(nbytes)
    for unit in ("B", "KB", "MB", "GB"):
        if nbytes < 1024:
            return f"{nbytes:.1f} {unit}"
        nbytes /= 1024
    return f"{nbytes:.1f} TB"


def seconds_to_mmss(secs) -> str:
    if not secs:
        return ""
    secs = int(secs)
    m, s = divmod(secs, 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def validate_url(url: str):
    """Basic URL validation. Returns (ok, error_msg)."""
    url = url.strip()
    if not url:
        return False, "Please paste a video URL."
    if not re.match(r"^https?://", url, re.I):
        return False, "URL must start with http:// or https://"
    return True, None


def get_info(url: str) -> dict:
    """
    Extract metadata without downloading.
    Returns a dict with title, thumbnail, duration, platform, etc.
    """
    opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "noplaylist": True,
        "socket_timeout": 15,
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
    return info


def download_media(url: str, download_dir: Path,
                   audio_only: bool = False,
                   cookiefile: str = "") -> dict:
    """
    Download video or audio. Returns metadata dict on success.
    Raises ValueError for user-facing errors, RuntimeError for internals.
    """
    download_dir = Path(download_dir)
    download_dir.mkdir(parents=True, exist_ok=True)

    # Unique output template to avoid collisions
    outtmpl = str(download_dir / "%(id)s.%(ext)s")

    # Format selection
    if audio_only:
        fmt = "bestaudio/best"
        postproc = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}]
    else:
        fmt = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best[ext=mp4]/best"
        postproc = [{"key": "FFmpegVideoConvertor", "preferedformat": "mp4"}]

    opts = {
        "format": fmt,
        "outtmpl": outtmpl,
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "socket_timeout": 30,
        "postprocessors": postproc,
        "merge_output_format": "mp4",
    }
    if cookiefile:
        opts["cookiefile"] = cookiefile

    log.info("Starting download: url=%s audio_only=%s", url, audio_only)

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
    except yt_dlp.utils.DownloadError as exc:
        msg = str(exc)
        log.warning("yt-dlp DownloadError: %s", msg)
        if "Unsupported URL" in msg:
            raise ValueError("This URL is not supported. Try YouTube, Vimeo, TikTok, or Instagram.")
        if "private" in msg.lower() or "login" in msg.lower():
            raise ValueError("This video is private or requires login.")
        if "not available" in msg.lower():
            raise ValueError("This video is not available in your region or has been removed.")
        raise ValueError(f"Download failed: {msg[:200]}")
    except Exception as exc:
        log.error("Unexpected download error: %s", exc, exc_info=True)
        raise RuntimeError("An unexpected error occurred. Please try again.")

    # Build result dict
    filesize_bytes = info.get("filesize") or info.get("filesize_approx")
    return {
        "title":     info.get("title", "Untitled"),
        "thumbnail": info.get("thumbnail", ""),
        "duration":  seconds_to_mmss(info.get("duration")),
        "filesize":  human_filesize(filesize_bytes),
        "platform":  detect_platform(url),
        "uploader":  info.get("uploader", ""),
        "media_type": "audio" if audio_only else "video",
        "webpage_url": info.get("webpage_url", url),
    }
