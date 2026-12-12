import boto3
from botocore.client import Config

from app.core.config import settings


s3_client = boto3.client(
    "s3",
    endpoint_url=settings.S3_ENDPOINT_URL,
    aws_access_key_id=settings.S3_ACCESS_KEY,
    aws_secret_access_key=settings.S3_SECRET_KEY,
    config=Config(
        signature_version="s3v4"
    ),
    region_name="us-east-1",
)

def test_storage_connection():
    try:
        response = s3_client.list_buckets()

        print("Storage connection successful!")
        print("Available buckets:")

        for bucket in response["Buckets"]:
            print("-", bucket["Name"])

    except Exception as error:
        print("Storage connection failed:", error)

def create_upload_bucket():
    bucket_name = settings.S3_BUCKET_NAME

    existing_buckets = s3_client.list_buckets()

    bucket_exists = any(
        bucket["Name"] == bucket_name
        for bucket in existing_buckets["Buckets"]
    )

    if bucket_exists:
        print(f"Bucket '{bucket_name}' already exists.")
        return

    s3_client.create_bucket(
        Bucket=bucket_name
    )

    print(f"Bucket '{bucket_name}' created successfully!")

def upload_file(file_object, object_key: str, content_type: str):
    s3_client.upload_fileobj(
        Fileobj=file_object,
        Bucket=settings.S3_BUCKET_NAME,
        Key=object_key,
        ExtraArgs={
            "ContentType": content_type
        }
    )


def delete_file(object_key: str):
    s3_client.delete_object(
        Bucket=settings.S3_BUCKET_NAME,
        Key=object_key
    )

def download_file(object_key: str):
    return s3_client.get_object(
        Bucket=settings.S3_BUCKET_NAME,
        Key=object_key
    )