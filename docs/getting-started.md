# Getting started

## Install

```sh
python -m pip install pytest-import-origin==0.1.0
```

Python >=3.10 is declared by the package metadata. See [validation](validation.md) for the interpreters and integrations actually tested.

## Run the first example

```python
import pytest_import_origin
from pytest_import_origin import verify_origin

report = verify_origin("pytest_import_origin", distribution="pytest-import-origin")
assert report.status == "PASS"
assert any(
    r["module"] == "pytest_import_origin" and r["actual"] == pytest_import_origin.__file__
    for r in report.records
)
print(report.to_json())
```

An executable version is available in `examples/observe.py`.

## Continue

Read the [user guide](guide.md) for the full behavior contract and the [troubleshooting guide](troubleshooting.md) for incomplete or failed outcomes.
