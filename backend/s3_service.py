"""All communication with AWS S3 lives here (Boto3)."""
import logging

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

import config

logger = logging.getLogger(__name__)

# Signature v4 + explicit region avoids pre-signed URL redirect problems
s3_client = boto3.client(
    "s3",
    region_name=config.AWS_REGION,
    config=Config(signature_version="s3v4"),
)


def upload_file(fileobj, key: str, content_type: str | None = None) -> None:
    """Upload a file-like object to S3 under the given key."""
    extra = {"ContentType": content_type} if content_type else {}
    s3_client.upload_fileobj(fileobj, config.S3_BUCKET_NAME, key, ExtraArgs=extra)
    logger.info("Uploaded %s", key)


def list_files() -> list[dict]:
    """Return name, size and upload time for every object in the bucket."""
    files = []
    paginator = s3_client.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=config.S3_BUCKET_NAME):
        for obj in page.get("Contents", []):
            files.append(
                {
                    "name": obj["Key"],
                    "size": obj["Size"],
                    "last_modified": obj["LastModified"].isoformat(),
                }
            )
    files.sort(key=lambda f: f["last_modified"], reverse=True)
    return files


def file_exists(key: str) -> bool:
    try:
        s3_client.head_object(Bucket=config.S3_BUCKET_NAME, Key=key)
        return True
    except ClientError as e:
        if e.response["Error"]["Code"] in ("404", "NoSuchKey", "NotFound"):
            return False
        raise


def generate_download_url(key: str) -> str:
    """Temporary pre-signed URL so the bucket can stay private."""
    return s3_client.generate_presigned_url(
        "get_object",
        Params={
            "Bucket": config.S3_BUCKET_NAME,
            "Key": key,
            "ResponseContentDisposition": "attachment",
        },
        ExpiresIn=config.DOWNLOAD_URL_EXPIRY,
    )


def delete_file(key: str) -> None:
    s3_client.delete_object(Bucket=config.S3_BUCKET_NAME, Key=key)
    logger.info("Deleted %s", key)
