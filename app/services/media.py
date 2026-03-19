"""Download media files from the WhatsApp Cloud API and store them."""

import io
import logging
from pathlib import Path

import boto3
import httpx
from botocore.config import Config as BotoConfig
from botocore.exceptions import ClientError

from app.core.config import settings

logger = logging.getLogger(__name__)

GRAPH_API = f"https://graph.facebook.com/{settings.meta_api_version}"


# ### S3 Client (lazy init) ###

_s3_client = None


def _get_s3_client():
    """Return a reusable boto3 S3 client."""
    global _s3_client
    if _s3_client is None:
        _s3_client = boto3.client(
            "s3",
            endpoint_url=settings.s3_endpoint or None,
            aws_access_key_id=settings.s3_access_key,
            aws_secret_access_key=settings.s3_secret_key,
            region_name=settings.s3_region,
            config=BotoConfig(signature_version="s3v4"),
        )
    return _s3_client


def _ensure_bucket():
    """Create the S3 bucket if it doesn't exist."""
    client = _get_s3_client()
    try:
        client.head_bucket(Bucket=settings.s3_bucket)
    except ClientError:
        client.create_bucket(Bucket=settings.s3_bucket)
        logger.info("Created S3 bucket: %s", settings.s3_bucket)


# ### Download from Meta ###


async def _download_from_meta(media_id: str) -> tuple[bytes, str]:
    """Fetch media bytes and MIME type from Meta's API."""
    headers = {"Authorization": f"Bearer {settings.whatsapp_api_token}"}

    async with httpx.AsyncClient(timeout=30.0) as client:
        meta_resp = await client.get(
            f"{GRAPH_API}/{media_id}", headers=headers
        )
        meta_data = meta_resp.json()
        download_url = meta_data["url"]
        mime_type = meta_data.get("mime_type", "application/octet-stream")

        file_resp = await client.get(download_url, headers=headers)
        file_resp.raise_for_status()

    return file_resp.content, mime_type


# ### Storage backends ###


def _save_local(content: bytes, wa_id: str, filename: str) -> str:
    """Save to local filesystem. Returns the file path."""
    save_dir = Path(settings.media_dir) / wa_id
    save_dir.mkdir(parents=True, exist_ok=True)
    save_path = save_dir / filename
    save_path.write_bytes(content)
    return str(save_path)


def _save_s3(content: bytes, wa_id: str, filename: str) -> str:
    """Upload to S3 / MinIO. Returns the S3 key."""
    _ensure_bucket()
    key = f"{wa_id}/{filename}"
    client = _get_s3_client()
    client.upload_fileobj(io.BytesIO(content), settings.s3_bucket, key)
    return f"s3://{settings.s3_bucket}/{key}"



# ### Public API ###


async def download_media(media_id: str, wa_id: str) -> tuple[str, str]:
    """Download media from Meta and store it.

    Args:
        media_id: The media ID from the webhook payload.
        wa_id:    Persistent WhatsApp User ID (used for per-user directory).

    Returns:
        A tuple of (storage path/key, mime_type).
    """
    content, mime_type = await _download_from_meta(media_id)

    ext = _mime_to_ext(mime_type)
    filename = f"{media_id}{ext}"

    if settings.storage_backend == "s3":
        path = _save_s3(content, wa_id, filename)
    else:
        path = _save_local(content, wa_id, filename)

    logger.info("Saved media %s → %s", media_id, path)
    return path, mime_type



def _mime_to_ext(mime_type: str) -> str:
    """Map common MIME types to file extensions."""
    mapping = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
        "image/gif": ".gif",
    }
    return mapping.get(mime_type, ".bin")
