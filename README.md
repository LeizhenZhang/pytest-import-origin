# pytest-import-origin

Observe which files pytest actually loads, and compare them with the installed distribution's file manifest. A matching version number alone does not establish origin.

```sh
pytest --expect-dist mypackage=my-distribution --origin-json origins.json
pytest --expect-source mypackage=/absolute/path/to/src
pytest --expect-editable mypackage=my-distribution
```

```python
from pytest_import_origin import verify_origin
report = verify_origin("mypackage", expected="installed", distribution="my-distribution")
print(report.to_json())
```

Installed mode compares resolved module files against `importlib.metadata`'s distribution file list. Source mode requires an explicit root. Editable mode requires local editable `direct_url.json` metadata; an optional API root can narrow that checkout. Import and distribution names may differ. If the API cannot uniquely infer the distribution, it returns UNKNOWN and requests an explicit name. Modules without files, including namespace parents, remain UNKNOWN rather than falsely failing a valid multi-directory package.

Each report lists module, actual path, expectation, distribution/root, status and first observed phase. Child modules are checked individually, including mixed-origin children. Observed records persist after a module is removed. The API's `requested=["mypackage.core"]` can explicitly list unobserved targets; the checker never imports them. MISMATCH makes the pytest session fail. UNKNOWN is visible and does not change pytest's exit code; automation needing proof should inspect the JSON status.

The plugin observes collection, setup, call, teardown and session end **in the current process only**. It does not claim subprocess coverage, continuous tracing, execution coverage or content-integrity verification. A module imported and removed entirely between snapshots can be missed. Symlinks resolve to their destination. The installed manifest establishes file membership, not file hashes. There are no checks when no expectation is configured.

Tests really install a synthetic wheel and retain same-version source, exercise both path orders, verify mixed children, non-import side effects, editable metadata, namespace uncertainty, and real pytest subprocess reporting. `examples/observe.py` is intended for a wheel installation; editable development correctly requires editable mode instead.

Local development release. Licensed under the MIT License. See [LICENSE](LICENSE).

Source: https://github.com/LeizhenZhang/pytest-import-origin
