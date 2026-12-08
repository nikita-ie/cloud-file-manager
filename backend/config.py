"""Application settings, read from environment variables (or a .env file).

AWS credentials are NOT stored here. Boto3 finds them automatically
from `aws configure` (~/.aws/credentials) or environment variables.
"""
import os
from dotenv import load_dotenv

load_dotenv()

S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME", "")
AWS_REGION = os.getenv("AWS_REGION", "ap-southeast-2")

# Upload rules
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
ALLOWED_EXTENSIONS = {
    ".pdf", ".txt", ".png", ".jpg", ".jpeg", ".gif",
    ".doc", ".docx", ".xls", ".xlsx", ".csv", ".zip",
}

# Pre-signed download link lifetime (seconds)
DOWNLOAD_URL_EXPIRY = 300

# Frontend origins allowed to call the API (CORS)
CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5500,http://127.0.0.1:5500",
).split(",")
