# pytest-import-origin

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/LeizhenZhang/pytest-import-origin/main/docs/assets/banner-mobile.svg">
  <img src="https://raw.githubusercontent.com/LeizhenZhang/pytest-import-origin/main/docs/assets/banner.svg" alt="pytest-import-origin: Know which code your tests actually loaded.">
</picture>

[![Documentation Status](https://github.com/LeizhenZhang/pytest-import-origin/actions/workflows/docs.yml/badge.svg)](https://leizhenzhang.github.io/pytest-import-origin/) [![Tests](https://github.com/LeizhenZhang/pytest-import-origin/actions/workflows/test.yml/badge.svg)](https://github.com/LeizhenZhang/pytest-import-origin/actions/workflows/test.yml) [![PyPI version](https://img.shields.io/pypi/v/pytest-import-origin?color=0f766e)](https://pypi.org/project/pytest-import-origin/) [![Python requirement](https://img.shields.io/badge/Python-%3E%3D3.10-3776AB?logo=python&logoColor=white)](https://github.com/LeizhenZhang/pytest-import-origin/blob/main/pyproject.toml) [![License](https://img.shields.io/github/license/LeizhenZhang/pytest-import-origin)](https://github.com/LeizhenZhang/pytest-import-origin/blob/main/LICENSE)

[![Release History](https://img.shields.io/badge/%E2%9C%8D%EF%B8%8F_Release_History%21--None.svg?style=social&logo=github)](https://github.com/LeizhenZhang/pytest-import-origin/releases) [![GitHub stars](https://img.shields.io/github/stars/LeizhenZhang/pytest-import-origin?style=social)](https://github.com/LeizhenZhang/pytest-import-origin/stargazers)

[Documentation](https://leizhenzhang.github.io/pytest-import-origin/) · [Quick start](#quick-start) · [User guide](https://leizhenzhang.github.io/pytest-import-origin/guide/) · [API reference](https://leizhenzhang.github.io/pytest-import-origin/reference/) · [Examples](https://leizhenzhang.github.io/pytest-import-origin/examples/) · [Release history](https://github.com/LeizhenZhang/pytest-import-origin/releases)

Observe actual loaded module origins against distribution manifests.

## What it does

- Observe loaded modules without importing targets.
- Compare files with the installed distribution manifest.
- Explain mixed sources and unknown origins.

## Install

```sh
python -m pip install pytest-import-origin==0.1.0
```

Python >=3.10 is declared by the package metadata. See [validation](https://leizhenzhang.github.io/pytest-import-origin/validation/) for the interpreters and integrations actually tested.

## Quick start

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

## How it works

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/LeizhenZhang/pytest-import-origin/main/docs/assets/workflow-mobile.svg">
  <img src="https://raw.githubusercontent.com/LeizhenZhang/pytest-import-origin/main/docs/assets/workflow.svg" alt="pytest-import-origin workflow">
</picture>

## Documentation

| Start here | What you will find |
|---|---|
| [Getting started](https://leizhenzhang.github.io/pytest-import-origin/getting-started/) | Installation, first run and environment requirements |
| [User guide](https://leizhenzhang.github.io/pytest-import-origin/guide/) | Project-specific behavior, options and supported inputs |
| [API and CLI reference](https://leizhenzhang.github.io/pytest-import-origin/reference/) | Source-derived interfaces and command entry points |
| [Examples](https://leizhenzhang.github.io/pytest-import-origin/examples/) | Runnable examples and configuration recipes |
| [Validation and limits](https://leizhenzhang.github.io/pytest-import-origin/validation/) | Actual checks and compatibility boundaries |
| [Troubleshooting](https://leizhenzhang.github.io/pytest-import-origin/troubleshooting/) | Common failure states and what to inspect |
| [Release history](https://github.com/LeizhenZhang/pytest-import-origin/blob/main/CHANGELOG.md) | Published version history and unreleased changes |

## Release status

Current PyPI release: **0.1.0**. Install from PyPI with the command above.

Documentation follows the current `main` branch. Version-tagged source is available from [GitHub Releases](https://github.com/LeizhenZhang/pytest-import-origin/releases).

## Contributing

See [CONTRIBUTING.md](https://github.com/LeizhenZhang/pytest-import-origin/blob/main/CONTRIBUTING.md) for local checks, documentation builds and issue guidance.

## License

[MIT License](https://github.com/LeizhenZhang/pytest-import-origin/blob/main/LICENSE). Copyright (c) 2026 Leizhen Zhang.
