import hashlib
import csv

MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB

def validate_file_size(file_size: int):
    if file_size <= 0:
        raise ValueError("File cannot be empty.")

    if file_size > MAX_FILE_SIZE:
        raise ValueError("File exceeds the 50 MB size limit.")
    
def validate_csv(file_object, filename: str):
    if not filename.lower().endswith(".csv"):
        raise ValueError("Only CSV files are allowed.")

    file_object.seek(0)

    row_count = 0

    try:
        text_file = (
            line.decode("utf-8-sig")
            for line in file_object
        )

        csv_reader = csv.reader(text_file, strict=True)

        headers = next(csv_reader, None)

        if not headers or not any(header.strip() for header in headers):
            raise ValueError("CSV file must contain headers.")

        for row in csv_reader:
            if len(row) != len(headers):
                raise ValueError("CSV contains inconsistent column counts.")

            row_count += 1

        return row_count

    except UnicodeDecodeError:
        raise ValueError("CSV must use UTF-8 encoding.")

    except csv.Error:
        raise ValueError("CSV contains invalid formatting.")

    finally:
        file_object.seek(0) 
        
def calculate_checksum(file_object):
    sha256 = hashlib.sha256()

    for chunk in iter(lambda: file_object.read(1024 * 1024), b""):
        sha256.update(chunk)

    file_object.seek(0)

    return sha256.hexdigest()