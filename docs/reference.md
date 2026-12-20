# API and CLI reference

The import package is `pytest_import_origin`. The following interfaces are taken from the current source declarations. See the [user guide](guide.md) for input contracts, outcome semantics and operational limits.

## Package exports

```python
from pytest_import_origin import OriginObserver, OriginReport, verify_origin
```

## `OriginObserver`

Public methods and properties: `observe`, `report`.

[Implementation source](https://github.com/LeizhenZhang/pytest-import-origin/blob/main/src/pytest_import_origin/origin.py)

## `OriginReport`

| Field | Annotation |
|---|---|
| `status` | `str` |
| `records` | `list[dict]` |
| `process_id` | `int` |
| `scope` | `str` |

Public methods and properties: `to_dict`, `to_json`.

[Implementation source](https://github.com/LeizhenZhang/pytest-import-origin/blob/main/src/pytest_import_origin/origin.py)

## `verify_origin`

```python
verify_origin(package, *, expected='installed', distribution=None, root=None, requested=())
```

[Implementation source](https://github.com/LeizhenZhang/pytest-import-origin/blob/main/src/pytest_import_origin/origin.py)

## Implementation modules

- [`pytest_import_origin.__init__`](https://github.com/LeizhenZhang/pytest-import-origin/blob/main/src/pytest_import_origin/__init__.py)
- [`pytest_import_origin.origin`](https://github.com/LeizhenZhang/pytest-import-origin/blob/main/src/pytest_import_origin/origin.py)
- [`pytest_import_origin.plugin`](https://github.com/LeizhenZhang/pytest-import-origin/blob/main/src/pytest_import_origin/plugin.py)
