from io import BytesIO

from app.services.file_validation import validate_csv


tests = [
    (b"a,b,c\n1,2,3\n", "valid.csv", True),
    (b"a,b,c\n1,2\n", "missing_column.csv", False),
    (b"a,b\n1,2,3\n", "extra_column.csv", False),
    (b"a,b\n1,2\n3,4\n", "multiple_rows.csv", True),
]

for content, filename, should_pass in tests:
    try:
        validate_csv(BytesIO(content), filename)
        passed = True
    except ValueError:
        passed = False

    result = "PASSED" if passed == should_pass else "FAILED"
    print(f"{result}: {filename}")