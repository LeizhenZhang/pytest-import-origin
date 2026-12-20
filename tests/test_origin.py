import json
import subprocess
import sys
import zipfile
from pathlib import Path

from pytest_import_origin import OriginObserver, verify_origin


def test_not_imported_does_not_run_side_effect(tmp_path, monkeypatch):
    (tmp_path / "neverload.py").write_text('raise RuntimeError("must not import")')
    monkeypatch.syspath_prepend(str(tmp_path))
    report = verify_origin("neverload", expected="source", root=tmp_path)
    assert report.records[0]["status"] == "UNKNOWN"
    assert "neverload" not in sys.modules


def test_mixed_child_and_first_observation(tmp_path, monkeypatch):
    import types

    parent = types.ModuleType("mockpkg")
    parent.__file__ = str(tmp_path / "mockpkg/__init__.py")
    child = types.ModuleType("mockpkg.child")
    child.__file__ = "/elsewhere/child.py"
    monkeypatch.setitem(sys.modules, "mockpkg", parent)
    observer = OriginObserver("mockpkg", expected="source", root=tmp_path)
    observer.observe("collection")
    monkeypatch.setitem(sys.modules, "mockpkg.child", child)
    observer.observe("call")
    del sys.modules["mockpkg.child"]
    observer.observe("teardown")
    report = observer.report()
    assert report.status == "MISMATCH"
    bad = report.records[1]
    assert bad["module"] == "mockpkg.child" and bad["first_phase"] == "call"
    assert bad["actual"] == "/elsewhere/child.py"


def test_namespace_unknown(tmp_path, monkeypatch):
    import types

    module = types.ModuleType("ns_demo")
    module.__path__ = [str(tmp_path), "/other"]
    monkeypatch.setitem(sys.modules, "ns_demo", module)
    assert verify_origin("ns_demo", expected="source", root=tmp_path).status == "UNKNOWN"


def test_wheel_installed_against_same_version_source(tmp_path):
    # A real installable pure-Python wheel, including a child module and metadata.
    wheel = tmp_path / "origin_fixture-1.0-py3-none-any.whl"
    files = {
        "origin_fixture/__init__.py": '__version__ = "1.0"\n',
        "origin_fixture/child.py": "VALUE = 1\n",
        "origin_fixture-1.0.dist-info/METADATA": "Metadata-Version: 2.1\nName: origin-fixture\nVersion: 1.0\n",
        "origin_fixture-1.0.dist-info/WHEEL": "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
    }
    files["origin_fixture-1.0.dist-info/RECORD"] = "\n".join(
        f"{p},," for p in [*files, "origin_fixture-1.0.dist-info/RECORD"]
    )
    with zipfile.ZipFile(wheel, "w") as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    envdir = tmp_path / "env"
    subprocess.run([sys.executable, "-m", "venv", str(envdir)], check=True)
    subprocess.run(
        [
            str(envdir / "bin/python"),
            "-m",
            "pip",
            "--isolated",
            "install",
            "--no-index",
            str(wheel),
        ],
        check=True,
    )
    source = tmp_path / "source"
    (source / "origin_fixture").mkdir(parents=True)
    (source / "origin_fixture/__init__.py").write_text('__version__ = "1.0"\n')
    lib = Path(__file__).resolve().parents[1] / "src"
    script = f"""
import sys,json
sys.path.insert(0,{str(lib)!r})
from pytest_import_origin import verify_origin
if len(sys.argv)>1: sys.path.insert(0,sys.argv[1])
import origin_fixture
r=verify_origin('origin_fixture', distribution='origin-fixture')
print(json.dumps({{'version':origin_fixture.__version__,'report':r.to_dict()}}))
"""
    for extra, expected in [([], "PASS"), ([str(source)], "MISMATCH")]:
        result = subprocess.check_output(
            [str(envdir / "bin/python"), "-I", "-c", script, *extra], text=True, cwd=tmp_path
        )
        data = json.loads(result)
        assert data["version"] == "1.0"
        assert data["report"]["status"] == expected
        assert data["report"]["records"][0]["actual"]


def test_editable_requires_explicit_matching_metadata(tmp_path, monkeypatch):
    import types

    dist = tmp_path / "edit_demo-1.0.dist-info"
    dist.mkdir()
    (dist / "METADATA").write_text("Metadata-Version: 2.1\nName: edit-demo\nVersion: 1.0\n")
    (dist / "direct_url.json").write_text(
        json.dumps({"url": tmp_path.as_uri(), "dir_info": {"editable": True}})
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    module = types.ModuleType("edit_demo")
    module.__file__ = str(tmp_path / "src/edit_demo.py")
    monkeypatch.setitem(sys.modules, "edit_demo", module)
    assert (
        verify_origin("edit_demo", distribution="edit-demo", expected="editable").status == "PASS"
    )
    assert (
        verify_origin("edit_demo", distribution="edit-demo", expected="installed").status
        == "UNKNOWN"
    )


def test_pytest_plugin_records_phases_and_mismatch(pytester):
    pytester.makeini("[pytest]")
    pytester.makepyfile(
        origin_demo="VALUE = 1",
        test_demo="import origin_demo\ndef test_it(): assert origin_demo.VALUE == 1",
    )
    report = pytester.path / "origin.json"
    passed = pytester.runpytest_subprocess(
        "--expect-source", f"origin_demo={pytester.path}", "--origin-json", str(report)
    )
    passed.assert_outcomes(passed=1)
    data = json.loads(report.read_text())[0]
    assert data["status"] == "PASS"
    assert data["records"][0]["first_phase"] == "collection"
    mismatch = pytester.runpytest_subprocess(
        "--expect-source", f"origin_demo={pytester.path / 'elsewhere'}"
    )
    assert mismatch.ret == 1
    mismatch.stdout.fnmatch_lines(["*MISMATCH origin_demo*"])
