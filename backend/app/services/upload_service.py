import uuid
from sqlalchemy.orm import Session

from app.db.models import Upload
from app.services.file_validation import (
    validate_csv,
    validate_file_size,
    calculate_checksum,
)
from app.services.storage import upload_file, delete_file

def sanitize_filename(filename: str) -> str:
    safe_filename = filename.replace("\\", "/").split("/")[-1]

    if not safe_filename or safe_filename in {".", ".."}:
        raise ValueError("Invalid filename.")

    if len(safe_filename) > 255:
        raise ValueError("Filename cannot exceed 255 characters.")

    return safe_filename

def process_upload(
    db: Session,
    file_object,
    filename: str,
    tenant_id: int,
    content_type: str = "text/csv",
):

    # 1. Sanitize filename
    safe_filename = sanitize_filename(filename)

    # 1. Check file size
    file_object.seek(0, 2)
    file_size = file_object.tell()
    file_object.seek(0)

    validate_file_size(file_size)

    # 2. Validate CSV structure
    row_count = validate_csv(file_object, safe_filename)

    # 3. Calculate SHA-256 checksum
    checksum = calculate_checksum(file_object)

    # 4. Generate a unique storage key
    upload_id = str(uuid.uuid4())

    object_key = (
        f"tenants/{tenant_id}/uploads/"
        f"{upload_id}/{safe_filename}"
    )

    # 5. Upload the original file to object storage
    upload_file(
        file_object,
        object_key,
        content_type,
    )

    try:
        # 6. Save upload metadata in PostgreSQL
        upload_record = Upload(
            tenant_id=tenant_id,
            filename=safe_filename,
            object_key=object_key,
            file_size=file_size,
            row_count=row_count,
            checksum=checksum,
            status="uploaded",
        )

        db.add(upload_record)
        db.commit()
        db.refresh(upload_record)

        return upload_record

    except Exception:
        db.rollback()

        try:
            delete_file(object_key)
        except Exception as cleanup_error:
            print(f"Storage cleanup failed: {cleanup_error}")

        raise