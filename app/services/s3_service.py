"""
services/s3_service.py — AWS S3 helper (upload, download, delete, presigned URLs).
Bucket is created automatically if it does not exist.
"""
import uuid
import boto3
from botocore.exceptions import ClientError
from flask import current_app


def _client():
    cfg = current_app.config
    return boto3.client(
        "s3",
        aws_access_key_id     = cfg["AWS_ACCESS_KEY_ID"],
        aws_secret_access_key = cfg["AWS_SECRET_ACCESS_KEY"],
        region_name           = cfg["AWS_REGION"],
    )


def ensure_bucket_exists():
    """Create the S3 bucket if it does not already exist."""
    client     = _client()
    bucket     = current_app.config["S3_BUCKET_NAME"]
    region     = current_app.config["AWS_REGION"]
    try:
        if region == "us-east-1":
            client.create_bucket(Bucket=bucket)
        else:
            client.create_bucket(
                Bucket=bucket,
                CreateBucketConfiguration={"LocationConstraint": region},
            )
    except ClientError as e:
        code = e.response["Error"]["Code"]
        if code not in ("BucketAlreadyOwnedByYou", "BucketAlreadyExists"):
            raise


def upload_file(file_obj, user_id: int, original_filename: str, mime_type: str) -> str:
    """
    Upload a file-like object to S3.
    Returns the S3 object key.
    """
    ensure_bucket_exists()
    client = _client()
    bucket = current_app.config["S3_BUCKET_NAME"]
    ext    = original_filename.rsplit(".", 1)[-1] if "." in original_filename else ""
    key    = f"users/{user_id}/{uuid.uuid4().hex}.{ext}" if ext else f"users/{user_id}/{uuid.uuid4().hex}"

    client.upload_fileobj(
        file_obj,
        bucket,
        key,
        ExtraArgs={"ContentType": mime_type or "application/octet-stream"},
    )
    return key


def generate_presigned_url(s3_key: str, expiry: int = 3600) -> str:
    """Return a pre-signed download URL valid for `expiry` seconds."""
    client = _client()
    bucket = current_app.config["S3_BUCKET_NAME"]
    return client.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": s3_key},
        ExpiresIn=expiry,
    )


def get_file_stream(s3_key: str):
    """Return a streaming object for an S3 file along with metadata."""
    client = _client()
    bucket = current_app.config["S3_BUCKET_NAME"]
    obj = client.get_object(Bucket=bucket, Key=s3_key)
    return obj["Body"], obj.get("ContentType", "application/octet-stream"), obj.get("ContentLength")


def delete_file(s3_key: str):
    """Permanently delete an object from S3."""
    client = _client()
    bucket = current_app.config["S3_BUCKET_NAME"]
    client.delete_object(Bucket=bucket, Key=s3_key)
