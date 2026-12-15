import os
import uuid
from pathlib import Path

import boto3
from django.conf import settings
from django.core.exceptions import ValidationError

MAX_UPLOAD_BYTES = 25 * 1024 * 1024  # 25 MB
ALLOWED_EXTENSIONS = {
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".csv",
    ".txt",
    ".zip",
}


class StorageBackend:
    """Provider-independent storage abstraction (S3/SeaweedFS in Docker/Prod, local in unit tests)."""

    @staticmethod
    def _use_s3() -> bool:
        return os.environ.get("USE_S3_STORAGE", "false").lower() == "true"

    @staticmethod
    def _s3_client():
        return boto3.client(
            "s3",
            endpoint_url=os.environ.get("AWS_S3_ENDPOINT_URL", "http://seaweedfs:8333"),
            aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID", "any"),
            aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY", "any"),
        )

    @staticmethod
    def _bucket() -> str:
        return os.environ.get("AWS_STORAGE_BUCKET_NAME", "growwera-files")

    @staticmethod
    def validate_upload(uploaded_file) -> str:
        if uploaded_file.size > MAX_UPLOAD_BYTES:
            raise ValidationError("File size exceeds 25 MB limit.")
        ext = Path(uploaded_file.name).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise ValidationError(f"File extension '{ext}' is not permitted.")
        return ext

    @staticmethod
    def save_file(uploaded_file) -> str:
        ext = StorageBackend.validate_upload(uploaded_file)
        storage_key = f"uploads/{uuid.uuid4().hex}{ext}"
        content = uploaded_file.read()

        if StorageBackend._use_s3():
            client = StorageBackend._s3_client()
            bucket = StorageBackend._bucket()
            try:
                client.head_bucket(Bucket=bucket)
            except Exception:
                client.create_bucket(Bucket=bucket)
            client.put_object(
                Bucket=bucket,
                Key=storage_key,
                Body=content,
                ContentType=uploaded_file.content_type or "application/octet-stream",
            )
        else:
            root = Path(getattr(settings, "LOCAL_FILE_STORAGE_ROOT", settings.BASE_DIR / "var_storage"))
            target = (root / storage_key).resolve()
            if not str(target).startswith(str(root.resolve())):
                raise ValidationError("Invalid storage path.")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)

        return storage_key

    @staticmethod
    def read_file(storage_key: str) -> bytes:
        if StorageBackend._use_s3():
            client = StorageBackend._s3_client()
            obj = client.get_object(Bucket=StorageBackend._bucket(), Key=storage_key)
            return obj["Body"].read()

        root = Path(getattr(settings, "LOCAL_FILE_STORAGE_ROOT", settings.BASE_DIR / "var_storage"))
        target = (root / storage_key).resolve()
        if not str(target).startswith(str(root.resolve())) or not target.exists():
            raise FileNotFoundError("Document file not found.")
        return target.read_bytes()
