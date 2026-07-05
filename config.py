import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    # ── Core ─────────────────────────────────────────────────
    SECRET_KEY   = os.environ.get("SECRET_KEY", "videodrop_dev_secret_2024")
    DEBUG        = os.environ.get("DEBUG", "true").lower() == "true"
    HOST         = os.environ.get("HOST", "0.0.0.0")
    PORT         = int(os.environ.get("PORT", 5000))

    # ── Downloads ────────────────────────────────────────────
    DOWNLOAD_DIR   = Path(os.environ.get("DOWNLOAD_DIR", str(BASE_DIR / "downloads")))
    MAX_HISTORY    = int(os.environ.get("MAX_HISTORY", 50))

    # ── SQLite Database ───────────────────────────────────────
    DATABASE_PATH = BASE_DIR / "videodrop.db"
    SQLALCHEMY_DATABASE_URI     = f"sqlite:///{DATABASE_PATH}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── yt-dlp options ────────────────────────────────────────
    YT_DLP_FORMAT        = os.environ.get("YT_DLP_FORMAT", "bestvideo+bestaudio/best")
    YT_DLP_AUDIO_FORMAT  = os.environ.get("YT_DLP_AUDIO_FORMAT", "bestaudio/best")
    YT_DLP_COOKIEFILE    = os.environ.get("YT_DLP_COOKIEFILE", "")   # optional
    REQUEST_TIMEOUT      = int(os.environ.get("REQUEST_TIMEOUT", 30))

    def __init__(self):
        self.DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
