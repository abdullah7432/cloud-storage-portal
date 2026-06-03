"""
config.py — Application configuration loaded from environment variables.
All secrets come from .env (never hardcoded).
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Flask
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-change-in-production")
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_UPLOAD_SIZE", 100 * 1024 * 1024))  # 100 MB

    # AWS S3
    AWS_ACCESS_KEY_ID     = os.environ.get("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY")
    AWS_REGION            = os.environ.get("AWS_REGION", "us-east-2")
    S3_BUCKET_NAME        = os.environ.get("S3_BUCKET_NAME", "multi-tenant-cloud-storage-bucket")

    # MySQL / RDS
    DB_HOST     = os.environ.get("DB_HOST")
    DB_USER     = os.environ.get("DB_USER", "admin")
    DB_PASSWORD = os.environ.get("DB_PASSWORD")
    DB_NAME     = os.environ.get("DB_NAME", "cloud_storage")
    DB_PORT     = int(os.environ.get("DB_PORT", 3306))

    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Per-user storage quota (bytes)
    TOTAL_STORAGE_PER_USER = int(os.environ.get("TOTAL_STORAGE_PER_USER", 10 * 1024 ** 3))  # 10 GB
    PRESIGNED_URL_EXPIRY   = 3600  # seconds


class DevelopmentConfig(Config):
    FLASK_DEBUG = True
    FLASK_ENV   = "development"


class ProductionConfig(Config):
    FLASK_DEBUG = False
    FLASK_ENV   = "production"


config_map = {
    "development": DevelopmentConfig,
    "production":  ProductionConfig,
}

active_config = config_map.get(os.environ.get("FLASK_ENV", "production"), ProductionConfig)
