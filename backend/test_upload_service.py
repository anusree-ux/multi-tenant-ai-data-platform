from io import BytesIO

from app.db.session import SessionLocal
from app.services.upload_service import process_upload


db = SessionLocal()

try:
    test_file = BytesIO(
        b"customer_id,age,tenure,churn\n"
        b"101,25,12,0\n"
        b"102,34,6,1\n"
        b"103,29,24,0\n"
    )

    upload = process_upload(
        db=db,
        file_object=test_file,
        filename="test_customers.csv",
        tenant_id=1,
    )

    print("Upload successful!")
    print("Upload ID:", upload.id)
    print("Tenant ID:", upload.tenant_id)
    print("Filename:", upload.filename)
    print("File size:", upload.file_size)
    print("Checksum:", upload.checksum)
    print("Storage key:", upload.object_key)

except Exception as error:
    print("Upload failed:", error)
    raise

finally:
    db.close()