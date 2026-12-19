
import csv
import io
import tempfile
from io import BytesIO

from sqlalchemy.orm import Session

from app.db.models import UploadChunk
from app.services.storage import (
    upload_file,
    download_file,
    delete_file,
)


CHUNK_SIZE = 10_000


def split_csv_into_chunks(file_object):
    file_object.seek(0)

    text_file = io.TextIOWrapper(
        file_object,
        encoding="utf-8-sig",
        newline="",
    )

    try:
        csv_reader = csv.reader(text_file, strict=True)

        headers = next(csv_reader, None)

        if not headers or not any(header.strip() for header in headers):
            raise ValueError("CSV file must contain headers.")

        chunk_index = 0
        start_row = 1
        rows_in_chunk = 0

        chunk_buffer = io.StringIO()
        csv_writer = csv.writer(chunk_buffer)

        csv_writer.writerow(headers)

        for row in csv_reader:
            if len(row) != len(headers):
                raise ValueError(
                    "CSV contains inconsistent column counts."
                )

            csv_writer.writerow(row)
            rows_in_chunk += 1

            if rows_in_chunk == CHUNK_SIZE:
                yield (
                    chunk_index,
                    start_row,
                    start_row + rows_in_chunk - 1,
                    chunk_buffer.getvalue(),
                )

                chunk_index += 1
                start_row += rows_in_chunk
                rows_in_chunk = 0

                chunk_buffer = io.StringIO()
                csv_writer = csv.writer(chunk_buffer)
                csv_writer.writerow(headers)

        if rows_in_chunk > 0:
            yield (
                chunk_index,
                start_row,
                start_row + rows_in_chunk - 1,
                chunk_buffer.getvalue(),
            )

    finally:
        try:
            text_file.detach()
        finally:
            file_object.seek(0)


def store_chunk(
    chunk_content: str,
    tenant_id: int,
    upload_id: int,
    chunk_index: int,
):
    object_key = (
        f"tenants/{tenant_id}/uploads/{upload_id}/"
        f"chunks/chunk_{chunk_index}.csv"
    )

    chunk_file = BytesIO(chunk_content.encode("utf-8"))

    upload_file(
        file_object=chunk_file,
        object_key=object_key,
        content_type="text/csv",
    )

    return object_key


def create_chunks_for_upload(
    db: Session,
    upload_id: int,
    tenant_id: int,
    original_object_key: str,
):
    uploaded_keys = []

    try:
        # Prevent accidental duplicate chunk registration.
        existing_chunk = db.query(UploadChunk.id).filter(
            UploadChunk.upload_id == upload_id
        ).first()

        if existing_chunk:
            raise ValueError(
                "Chunks have already been registered for this upload."
            )

        # 1. Download original CSV from Silo.
        response = download_file(original_object_key)
        body = response["Body"]

        try:
            with tempfile.TemporaryFile(mode="w+b") as original_file:

                # Download in 1 MB pieces.
                while True:
                    data = body.read(1024 * 1024)

                    if not data:
                        break

                    original_file.write(data)

                original_file.seek(0)

                print("Original CSV downloaded successfully.")

                # 2. Generate and store individual chunks.
                for (
                    chunk_index,
                    start_row,
                    end_row,
                    chunk_content,
                ) in split_csv_into_chunks(original_file):

                    object_key = store_chunk(
                        chunk_content=chunk_content,
                        tenant_id=tenant_id,
                        upload_id=upload_id,
                        chunk_index=chunk_index,
                    )

                    uploaded_keys.append(object_key)

                    # 3. Register chunk metadata in PostgreSQL.
                    chunk_record = UploadChunk(
                        upload_id=upload_id,
                        tenant_id=tenant_id,
                        chunk_index=chunk_index,
                        start_row=start_row,
                        end_row=end_row,
                        object_key=object_key,
                        status="pending",
                        retry_count=0,
                    )

                    db.add(chunk_record)

                    print(
                        f"Stored chunk {chunk_index}: "
                        f"rows {start_row}-{end_row}"
                    )

                # 4. Save all chunk records together.
                db.commit()

                print(
                    "All chunks registered successfully "
                    "in PostgreSQL."
                )

        finally:
            body.close()

    except Exception:
        # Roll back database changes.
        db.rollback()

        # Attempt to remove uploaded chunk files.
        for object_key in uploaded_keys:
            try:
                delete_file(object_key)
            except Exception as cleanup_error:
                print(
                    f"Chunk cleanup failed: {cleanup_error}"
                )

        raise
