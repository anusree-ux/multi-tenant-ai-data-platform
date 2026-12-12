from io import BytesIO

from app.services.file_validation import validate_csv


tests = [
    (BytesIO(b"a,b\n1,2\n"), "data.txt"),
    (BytesIO(b""), "empty.csv"),
    (BytesIO(b"\xff\xfe"), "invalid.csv"),
    (BytesIO(b"\n"), "no_headers.csv"),
]

for file_object, filename in tests:
    try:
        validate_csv(file_object, filename)
        print(f"FAILED: {filename} was accepted")
    except ValueError as error:
        print(f"PASSED: {filename} rejected - {error}")