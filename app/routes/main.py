"""
routes/main.py — Dashboard and profile pages.
"""
from flask import Blueprint, render_template, redirect, url_for, current_app
from flask_login import login_required, current_user
from app.models import FileRecord

main_bp = Blueprint("main", __name__)


def build_stats(files):
    total_quota = current_app.config["TOTAL_STORAGE_PER_USER"]
    used_bytes = current_user.storage_used
    free_bytes = max(0, total_quota - used_bytes)
    used_pct = min(100, round(used_bytes / total_quota * 100, 1)) if total_quota else 0

    def _fmt(b):
        for u in ("B", "KB", "MB", "GB", "TB"):
            if b < 1024:
                return f"{b:.1f} {u}"
            b /= 1024
        return f"{b:.1f} TB"

    return {
        "total_files": len(files),
        "used_display": _fmt(used_bytes),
        "free_display": _fmt(free_bytes),
        "quota_display": _fmt(total_quota),
        "used_pct": used_pct,
    }


@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("auth.login"))


@main_bp.route("/dashboard")
@login_required
def dashboard():
    files = (
        FileRecord.query
        .filter_by(user_id=current_user.id)
        .order_by(FileRecord.uploaded_at.desc())
        .all()
    )
    stats = build_stats(files)
    return render_template("main/dashboard.html", files=files, stats=stats)


@main_bp.route("/my-files")
@login_required
def my_files():
    files = (
        FileRecord.query
        .filter_by(user_id=current_user.id)
        .order_by(FileRecord.uploaded_at.desc())
        .all()
    )
    stats = build_stats(files)
    return render_template("main/my_files.html", files=files, stats=stats)


@main_bp.route("/shared")
@login_required
def shared():
    files = []
    stats = build_stats([])
    return render_template("main/shared.html", stats=stats)


@main_bp.route("/starred")
@login_required
def starred():
    files = []
    stats = build_stats([])
    return render_template("main/starred.html", stats=stats)


@main_bp.route("/trash")
@login_required
def trash():
    files = []
    stats = build_stats([])
    return render_template("main/trash.html", stats=stats)


@main_bp.route("/profile")
@login_required
def profile():
    files = (
        FileRecord.query
        .filter_by(user_id=current_user.id)
        .order_by(FileRecord.uploaded_at.desc())
        .all()
    )
    stats = build_stats(files)
    return render_template("main/profile.html", stats=stats)
