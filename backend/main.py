"""FastAPI backend for the Cloud File Manager."""
import logging
import os
import re

from botocore.exceptions import BotoCoreError, ClientError
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

import config
import s3_service

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Cloud File Manager")

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


def clean_filename(name: str) -> str:
    """Strip any path and unsafe characters from an uploaded filename."""
    name = os.path.basename(name)
    name = re.sub(r"[^A-Za-z0-9._ -]", "_", name).strip()
    return name or "file"


@app.get("/")
def health_check():
    return {"status": "ok", "bucket_configured": bool(config.S3_BUCKET_NAME)}


@app.get("/files")
def list_files():
    try:
        return {"files": s3_service.list_files()}
    except (ClientError, BotoCoreError):
        logger.exception("Failed to list files")
        raise HTTPException(status_code=500, detail="Could not list files")


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    filename = clean_filename(file.filename or "")
    ext = os.path.splitext(filename)[1].lower()

    if ext not in config.ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"File type '{ext}' is not allowed")

    # Measure size without loading the whole file into memory
    file.file.seek(0, os.SEEK_END)
    size = file.file.tell()
    file.file.seek(0)
    if size == 0:
        raise HTTPException(status_code=400, detail="File is empty")
    if size > config.MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds {config.MAX_FILE_SIZE_MB} MB limit",
        )

    try:
        s3_service.upload_file(file.file, filename, file.content_type)
    except (ClientError, BotoCoreError):
        logger.exception("Upload failed for %s", filename)
        raise HTTPException(status_code=500, detail="Upload failed")

    return {"message": "Upload successful", "name": filename, "size": size}


@app.get("/download/{filename:path}")
def download(filename: str):
    try:
        if not s3_service.file_exists(filename):
            raise HTTPException(status_code=404, detail="File not found")
        return {"url": s3_service.generate_download_url(filename)}
    except (ClientError, BotoCoreError):
        logger.exception("Download link failed for %s", filename)
        raise HTTPException(status_code=500, detail="Could not create download link")


@app.delete("/files/{filename:path}")
def delete(filename: str):
    try:
        if not s3_service.file_exists(filename):
            raise HTTPException(status_code=404, detail="File not found")
        s3_service.delete_file(filename)
    except (ClientError, BotoCoreError):
        logger.exception("Delete failed for %s", filename)
        raise HTTPException(status_code=500, detail="Delete failed")
    return {"message": "Deleted", "name": filename}