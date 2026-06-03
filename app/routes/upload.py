"""
routes/upload.py — File upload, download (pre-signed URL), delete.
"""
import mimetypes
from flask import Blueprint, request, jsonify, redirect, url_for, flash, current_app, Response, stream_with_context
from flask_login import login_required, current_user
from app import db
from app.models import FileRecord
from app.services.s3_service import upload_file, get_file_stream, delete_file

upload_bp = Blueprint("upload", __name__)


@upload_bp.route("/upload", methods=["POST"])
@login_required
def upload():
    files = request.files.getlist("files")
    if not files or all(f.filename == "" for f in files):
        flash("No files selected.", "error")
        return redirect(url_for("main.dashboard"))

    uploaded = 0
    errors   = []

    for file in files:
        if not file or file.filename == "":
            continue

        # Detect MIME type
        mime_type = file.content_type or mimetypes.guess_type(file.filename)[0] or "application/octet-stream"

        # Read size (seek to end)
        file.seek(0, 2)
        file_size = file.tell()
        file.seek(0)

        # Quota check
        quota = current_app.config["TOTAL_STORAGE_PER_USER"]
        if current_user.storage_used + file_size > quota:
            errors.append(f"{file.filename}: exceeds your storage quota.")
            continue

        try:
            s3_key = upload_file(file, current_user.id, file.filename, mime_type)

            record = FileRecord(
                user_id   = current_user.id,
                filename  = file.filename,
                s3_key    = s3_key,
                file_size = file_size,
                mime_type = mime_type,
            )
            db.session.add(record)
            current_user.storage_used += file_size
            db.session.commit()
            uploaded += 1
        except Exception as e:
            errors.append(f"{file.filename}: {str(e)}")

    if uploaded:
        flash(f"{uploaded} file(s) uploaded successfully.", "success")
    for err in errors:
        flash(err, "error")

    return redirect(url_for("main.dashboard"))


@upload_bp.route("/download/<int:file_id>")
@login_required
def download(file_id: int):
    record = FileRecord.query.filter_by(id=file_id, user_id=current_user.id).first_or_404()
    try:
        body, content_type, content_length = get_file_stream(record.s3_key)
    except Exception as e:
        flash(f"Download failed: {e}", "error")
        return redirect(url_for("main.dashboard"))

    headers = {
        "Content-Disposition": f'attachment; filename="{record.filename}"',
    }
    if content_length is not None:
        headers["Content-Length"] = str(content_length)

    return Response(
        stream_with_context(body.iter_chunks()),
        mimetype=content_type,
        headers=headers,
    )


@upload_bp.route("/delete/<int:file_id>", methods=["POST"])
@login_required
def delete(file_id: int):
    record = FileRecord.query.filter_by(id=file_id, user_id=current_user.id).first_or_404()
    try:
        delete_file(record.s3_key)
        current_user.storage_used = max(0, current_user.storage_used - record.file_size)
        db.session.delete(record)
        db.session.commit()
        flash(f'"{record.filename}" deleted.', "success")
    except Exception as e:
        flash(f"Delete failed: {e}", "error")

    return redirect(url_for("main.dashboard"))


@upload_bp.route("/api/files")
@login_required
def api_files():
    """JSON endpoint — returns file list for the current user."""
    files = FileRecord.query.filter_by(user_id=current_user.id).order_by(FileRecord.uploaded_at.desc()).all()
    return jsonify([{
        "id":          f.id,
        "filename":    f.filename,
        "size":        f.size_display,
        "mime_type":   f.mime_type,
        "icon":        f.icon_class,
        "uploaded_at": f.uploaded_at.strftime("%b %d, %Y"),
    } for f in files])
