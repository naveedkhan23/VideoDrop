"""
api.py — JSON API endpoints:
  POST /api/download   → download video or audio
  GET  /api/info       → fetch metadata without downloading
  GET  /api/history    → list past downloads
  GET  /api/health     → server health check
"""

import logging
from flask import Blueprint, request, jsonify, current_app, send_from_directory
from app import db
from app.models import Download
from app.services.downloader import (
    validate_url, download_media, get_info,
    detect_platform, human_filesize, seconds_to_mmss
)

api_bp = Blueprint("api", __name__)
log    = logging.getLogger(__name__)


# ── Health ────────────────────────────────────────────────────
@api_bp.route("/health")
def health():
    return jsonify(status="ok", app="VideoDrop"), 200


# ── Info (metadata preview) ───────────────────────────────────
@api_bp.route("/info", methods=["POST"])
def info():
    data = request.get_json(silent=True) or {}
    url  = (data.get("url") or "").strip()

    ok, err = validate_url(url)
    if not ok:
        return jsonify(error=err), 400

    try:
        meta = get_info(url)
        return jsonify(
            title     = meta.get("title", "Untitled"),
            thumbnail = meta.get("thumbnail", ""),
            duration  = seconds_to_mmss(meta.get("duration")),
            platform  = detect_platform(url),
            uploader  = meta.get("uploader", ""),
            has_audio = bool(meta.get("acodec") and meta.get("acodec") != "none"),
        ), 200
    except Exception as exc:
        log.warning("Info fetch failed: %s", exc)
        return jsonify(error=str(exc)[:200]), 422


# ── Download ──────────────────────────────────────────────────
@api_bp.route("/download", methods=["POST"])
def download():
    data       = request.get_json(silent=True) or {}
    url        = (data.get("url") or "").strip()
    audio_only = data.get("audio_only", False)

    # Validate
    ok, err = validate_url(url)
    if not ok:
        return jsonify(error=err), 400

    download_dir = current_app.config["DOWNLOAD_DIR"]
    cookiefile   = current_app.config.get("YT_DLP_COOKIEFILE", "")

    try:
        meta = download_media(
            url, download_dir,
            audio_only=audio_only,
            cookiefile=cookiefile,
        )
    except ValueError as exc:   # user-facing error
        return jsonify(error=str(exc)), 422
    except RuntimeError as exc: # internal error
        return jsonify(error=str(exc)), 500

    # Save to history
    try:
        record = Download(
            url        = url,
            platform   = meta["platform"],
            title      = meta["title"],
            thumbnail  = meta["thumbnail"],
            duration   = meta["duration"],
            filesize   = meta["filesize"],
            media_type = meta["media_type"],
        )
        db.session.add(record)

        # Trim history to MAX_HISTORY entries
        max_h = current_app.config.get("MAX_HISTORY", 50)
        count = Download.query.count()
        if count > max_h:
            oldest = Download.query.order_by(Download.created_at.asc()).limit(count - max_h).all()
            for old in oldest:
                db.session.delete(old)

        db.session.commit()
    except Exception as exc:
        log.error("DB save failed: %s", exc)
        db.session.rollback()

    return jsonify(
        success    = True,
        title      = meta["title"],
        thumbnail  = meta["thumbnail"],
        duration   = meta["duration"],
        filesize   = meta["filesize"],
        platform   = meta["platform"],
        media_type = meta["media_type"],
    ), 200


# ── History ───────────────────────────────────────────────────
@api_bp.route("/history")
def history():
    limit   = min(int(request.args.get("limit", 20)), 100)
    records = (Download.query
               .order_by(Download.created_at.desc())
               .limit(limit)
               .all())
    return jsonify(history=[r.to_dict() for r in records]), 200


# ── Clear History ─────────────────────────────────────────────
@api_bp.route("/history", methods=["DELETE"])
def clear_history():
    Download.query.delete()
    db.session.commit()
    return jsonify(success=True, message="History cleared."), 200
