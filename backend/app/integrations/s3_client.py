"""AWS S3 client for content storage, presigned URLs, and uploads."""

from __future__ import annotations

import logging
import uuid
from typing import Any

import boto3
from botocore.exceptions import ClientError

from app.core.config import get_settings

logger = logging.getLogger(__name__)

_s3_client = None


def get_s3_client():
    """Return the boto3 S3 client."""
    global _s3_client
    if _s3_client is None:
        settings = get_settings()
        _s3_client = boto3.client(
            "s3",
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        )
    return _s3_client


async def init_s3() -> None:
    """Initialize S3 client at startup."""
    get_s3_client()
    logger.info("S3 client initialized")


async def check_s3_health() -> dict[str, Any]:
    """Check S3 connectivity."""
    try:
        client = get_s3_client()
        settings = get_settings()
        client.head_bucket(Bucket=settings.AWS_S3_CONTENT_BUCKET)
        return {"status": "healthy"}
    except ClientError as exc:
        logger.error("S3 health check failed: %s", exc)
        return {"status": "unhealthy", "error": str(exc)}
    except Exception as exc:
        return {"status": "unhealthy", "error": str(exc)}


async def generate_presigned_upload_url(
    filename: str,
    content_type: str,
    bucket: str | None = None,
    prefix: str = "uploads",
    expires_in: int = 3600,
) -> dict[str, str]:
    """Generate a presigned URL for direct upload to S3."""
    settings = get_settings()
    client = get_s3_client()
    bucket = bucket or settings.AWS_S3_UPLOAD_BUCKET

    ext = filename.rsplit(".", 1)[-1] if "." in filename else ""
    key = f"{prefix}/{uuid.uuid4()}.{ext}" if ext else f"{prefix}/{uuid.uuid4()}"

    url = client.generate_presigned_url(
        "put_object",
        Params={
            "Bucket": bucket,
            "Key": key,
            "ContentType": content_type,
        },
        ExpiresIn=expires_in,
    )

    return {
        "upload_url": url,
        "key": key,
        "bucket": bucket,
    }


async def generate_presigned_download_url(
    key: str,
    bucket: str | None = None,
    expires_in: int = 3600,
) -> str:
    """Generate a presigned URL for downloading from S3."""
    settings = get_settings()
    client = get_s3_client()
    bucket = bucket or settings.AWS_S3_CONTENT_BUCKET

    return client.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": key},
        ExpiresIn=expires_in,
    )


async def copy_to_content_bucket(source_key: str, dest_key: str) -> str:
    """Copy a file from uploads to the content bucket."""
    settings = get_settings()
    client = get_s3_client()

    client.copy_object(
        Bucket=settings.AWS_S3_CONTENT_BUCKET,
        CopySource={"Bucket": settings.AWS_S3_UPLOAD_BUCKET, "Key": source_key},
        Key=dest_key,
    )

    return f"s3://{settings.AWS_S3_CONTENT_BUCKET}/{dest_key}"


async def delete_object(key: str, bucket: str | None = None) -> None:
    """Delete an object from S3."""
    settings = get_settings()
    client = get_s3_client()
    bucket = bucket or settings.AWS_S3_CONTENT_BUCKET
    client.delete_object(Bucket=bucket, Key=key)


def get_cloudfront_url(key: str) -> str:
    """Build a CloudFront URL for a given S3 key."""
    settings = get_settings()
    if settings.CLOUDFRONT_DOMAIN:
        return f"https://{settings.CLOUDFRONT_DOMAIN}/{key}"
    return f"https://{settings.AWS_S3_CONTENT_BUCKET}.s3.amazonaws.com/{key}"
