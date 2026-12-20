import pytest_import_origin
from pytest_import_origin import verify_origin

report = verify_origin("pytest_import_origin", distribution="pytest-import-origin")
assert report.status == "PASS"
assert any(
    r["module"] == "pytest_import_origin" and r["actual"] == pytest_import_origin.__file__
    for r in report.records
)
print(report.to_json())
