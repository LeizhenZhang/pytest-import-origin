"""Optional pytest observer; enabled only by explicit expectations."""

import json
from pathlib import Path

import pytest

from .origin import OriginObserver


def pytest_addoption(parser):
    group = parser.getgroup("import-origin")
    group.addoption("--expect-dist", action="append", default=[], metavar="IMPORT=DISTRIBUTION")
    group.addoption("--expect-source", action="append", default=[], metavar="IMPORT=ROOT")
    group.addoption("--expect-editable", action="append", default=[], metavar="IMPORT=DISTRIBUTION")
    group.addoption("--origin-json", metavar="PATH")


def pytest_configure(config):
    observers = []
    for option, mode in [
        ("expect_dist", "installed"),
        ("expect_source", "source"),
        ("expect_editable", "editable"),
    ]:
        for value in config.getoption(option):
            package, separator, expected = value.partition("=")
            if not separator or not expected:
                raise pytest.UsageError(f"{option} requires IMPORT=EXPECTED")
            kwargs = {"root": expected} if mode == "source" else {"distribution": expected}
            try:
                observers.append(OriginObserver(package, expected=mode, **kwargs))
            except ValueError as exc:
                raise pytest.UsageError(str(exc)) from None
    if observers:
        config.pluginmanager.register(Observer(config, observers), "import-origin-observer")


class Observer:
    def __init__(self, config, observers):
        self.config, self.observers = config, observers

    def snapshot(self, phase):
        for observer in self.observers:
            observer.observe(phase)

    def pytest_collection_finish(self):
        self.snapshot("collection")

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_setup(self, item):
        yield
        self.snapshot(f"setup:{item.nodeid}")

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_call(self, item):
        yield
        self.snapshot(f"call:{item.nodeid}")

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_teardown(self, item):
        yield
        self.snapshot(f"teardown:{item.nodeid}")

    def pytest_sessionfinish(self, session):
        self.snapshot("sessionfinish")
        if any(observer.report().status == "MISMATCH" for observer in self.observers):
            session.exitstatus = pytest.ExitCode.TESTS_FAILED
        destination = self.config.getoption("origin_json")
        if destination:
            Path(destination).write_text(
                json.dumps([o.report().to_dict() for o in self.observers], indent=2)
            )

    def pytest_terminal_summary(self, terminalreporter):
        terminalreporter.write_sep("=", "import origins (current process)")
        for observer in self.observers:
            for record in observer.report().records:
                terminalreporter.write_line(
                    f"{record['status']} {record['module']} {record['actual']} first={record['first_phase']}"
                )
