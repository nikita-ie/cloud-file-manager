# Cloud File Manager

A small Google Drive-style app: upload, list, download and delete files stored in a private AWS S3 bucket.

## Stack
Python + FastAPI, Boto3, AWS S3, HTML/CSS/JavaScript

## Architecture
Browser -> FastAPI (Boto3) -> AWS S3. Downloads use short-lived pre-signed URLs, so the bucket stays private.

## Setup
1. Create a private S3 bucket and configure AWS credentials with `aws configure` (never commit keys).
2. `bash scripts/setup.sh`
3. Edit `backend/.env` and set `S3_BUCKET_NAME`.
4. Run the backend: `cd backend && source venv/bin/activate && uvicorn main:app --reload`
5. Run the frontend: `cd frontend && python3 -m http.server 5500`, then open http://localhost:5500

## API
| Method | Path | Purpose |
|--------|------|---------|
| GET | /files | List files |
| POST | /upload | Upload a file |
| GET | /download/{name} | Get a temporary download URL |
| DELETE | /files/{name} | Delete a file |

Interactive docs: http://127.0.0.1:8000/docs

## Security notes
- Bucket is private; no public access
- File type and size validated (10 MB default)
- IAM user needs only s3:PutObject, s3:GetObject, s3:DeleteObject, s3:ListBucket on this bucket