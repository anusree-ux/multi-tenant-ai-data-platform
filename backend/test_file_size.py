from app.services.file_validation import validate_file_size


tests = [
    ("valid_file", 1024, True),
    ("empty_file", 0, False),
    ("oversized_file", 51 * 1024 * 1024, False),
]

for name, size, should_pass in tests:
    try:
        validate_file_size(size)
        passed = True
    except ValueError:
        passed = False

    result = "PASSED" if passed == should_pass else "FAILED"
    print(f"{result}: {name}")