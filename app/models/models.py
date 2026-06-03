"""
models/models.py — SQLAlchemy ORM models for users and file metadata.
"""
from datetime import datetime
from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80),  unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    storage_used  = db.Column(db.BigInteger, default=0)   # bytes

    files = db.relationship("FileRecord", backref="owner", lazy="dynamic",
                            cascade="all, delete-orphan")

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def storage_used_mb(self) -> float:
        return round(self.storage_used / (1024 ** 2), 2)

    def storage_used_gb(self) -> float:
        return round(self.storage_used / (1024 ** 3), 4)

    def __repr__(self):
        return f"<User {self.username}>"


class FileRecord(db.Model):
    __tablename__ = "files"

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    filename    = db.Column(db.String(255), nullable=False)
    s3_key      = db.Column(db.String(512), nullable=False, unique=True)
    file_size   = db.Column(db.BigInteger, nullable=False)   # bytes
    mime_type   = db.Column(db.String(120), nullable=True)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    folder      = db.Column(db.String(255), default="/")

    @property
    def size_display(self) -> str:
        """Human-readable file size."""
        size = self.file_size
        for unit in ("B", "KB", "MB", "GB"):
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"

    @property
    def icon_class(self) -> str:
        """Return a Lucide-compatible icon name based on MIME type."""
        mt = (self.mime_type or "").lower()
        if mt.startswith("image/"):          return "image"
        if mt.startswith("video/"):          return "video"
        if mt.startswith("audio/"):          return "music"
        if "pdf" in mt:                      return "file-text"
        if "zip" in mt or "tar" in mt:       return "archive"
        if "word" in mt or "document" in mt: return "file-text"
        if "sheet" in mt or "excel" in mt:   return "table"
        if "presentation" in mt:             return "presentation"
        if "text/" in mt:                    return "file-code"
        return "file"

    def __repr__(self):
        return f"<FileRecord {self.filename} owner={self.user_id}>"
