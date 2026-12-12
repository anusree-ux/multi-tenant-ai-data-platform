from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.db.models import User, Upload
from app.services.upload_service import process_upload
from app.services.storage import download_file
from fastapi.responses import StreamingResponse
from io import BytesIO


router = APIRouter(
    prefix="/uploads",
    tags=["Uploads"],
)

@router.post("/", status_code=status.HTTP_201_CREATED)
def upload_csv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        upload = process_upload(
            db=db,
            file_object=file.file,
            filename=file.filename or "",
            tenant_id=current_user.tenant_id,
            content_type=file.content_type or "text/csv",
        )

        return {
            "message": "File uploaded successfully",
            "upload_id": upload.id,
            "tenant_id": upload.tenant_id,
            "filename": upload.filename,
            "file_size": upload.file_size,
            "checksum": upload.checksum,
            "status": upload.status,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    finally:
        file.file.close()

@router.get("/")
def list_uploads(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uploads = db.query(Upload).filter(
        Upload.tenant_id == current_user.tenant_id
    ).order_by(Upload.id.desc()).all()

    return [
        {
            "upload_id": upload.id,
            "filename": upload.filename,
            "file_size": upload.file_size,
            "checksum": upload.checksum,
            "status": upload.status,
            "created_at": upload.created_at,
        }
        for upload in uploads
    ]

@router.get("/{upload_id}")
def get_upload(
    upload_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    upload = db.query(Upload).filter(
        Upload.id == upload_id,
        Upload.tenant_id == current_user.tenant_id,
    ).first()

    if upload is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Upload not found",
        )

    return {
        "upload_id": upload.id,
        "filename": upload.filename,
        "file_size": upload.file_size,
        "row_count": upload.row_count,
        "checksum": upload.checksum,
        "status": upload.status,
        "created_at": upload.created_at,
    }

@router.get("/{upload_id}/download")
def download_upload(
    upload_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    upload = db.query(Upload).filter(
        Upload.id == upload_id,
        Upload.tenant_id == current_user.tenant_id,
    ).first()

    if upload is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Upload not found",
        )

    try:
        response = download_file(upload.object_key)

        return StreamingResponse(
            BytesIO(response["Body"].read()),
            media_type="text/csv",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="{upload.filename}"'
                )
            },
        )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found in storage",
        )