"""Observe sys.modules without importing requested packages."""

import json
import os
import sys
from dataclasses import asdict, dataclass
from importlib import metadata
from pathlib import Path
from urllib.parse import unquote, urlparse


@dataclass
class OriginReport:
    status: str
    records: list[dict]
    process_id: int
    scope: str = "Current process only; snapshots at declared phases. Modules unloaded between snapshots are unobserved."

    def to_dict(self):
        return asdict(self)

    def to_json(self):
        return json.dumps(self.to_dict(), indent=2)


class OriginObserver:
    def __init__(
        self, package, *, distribution=None, expected="installed", root=None, requested=()
    ):
        if expected not in {"installed", "source", "editable"}:
            raise ValueError("expected must be installed, source or editable")
        if (
            not isinstance(package, str)
            or not package
            or any(not p.isidentifier() for p in package.split("."))
        ):
            raise ValueError("package must be an import name")
        if expected == "source" and root is None:
            raise ValueError("Source mode requires root")
        self.package, self.expected, self.root = (
            package,
            expected,
            Path(root).resolve() if root else None,
        )
        self.distribution, self.manifest, self.issue = distribution, set(), None
        self.records, self.seen = [], set()
        self.requested = set(requested) | {package}
        if any(name != package and not name.startswith(package + ".") for name in self.requested):
            raise ValueError("Requested modules must belong to the package")
        if expected != "source":
            if distribution is None:
                names = metadata.packages_distributions().get(package.split(".")[0], [])
                if len(names) != 1:
                    self.issue = "Distribution cannot be uniquely inferred; pass distribution="
                else:
                    self.distribution = names[0]
            if self.distribution:
                try:
                    dist = metadata.distribution(self.distribution)
                    if expected == "editable":
                        direct = json.loads(dist.read_text("direct_url.json") or "{}")
                        parsed = urlparse(direct.get("url", ""))
                        if (
                            direct.get("dir_info", {}).get("editable") is not True
                            or parsed.scheme != "file"
                            or parsed.netloc not in {"", "localhost"}
                        ):
                            self.issue = "No local editable direct_url metadata"
                        else:
                            editable_root = Path(unquote(parsed.path)).resolve()
                            if self.root and not self.root.is_relative_to(editable_root):
                                self.issue = "Declared root is outside editable checkout"
                            self.root = self.root or editable_root
                    else:
                        self.manifest = {
                            Path(dist.locate_file(p)).resolve() for p in dist.files or ()
                        }
                        if not self.manifest:
                            self.issue = "Distribution has no file manifest"
                except (metadata.PackageNotFoundError, ValueError, OSError):
                    self.issue = "Distribution metadata is unavailable or malformed"

    def observe(self, phase="api"):
        for name, module in list(sys.modules.items()):
            if name != self.package and not name.startswith(self.package + "."):
                continue
            filename = getattr(module, "__file__", None)
            path = (
                str(Path(filename).resolve()) if filename and not filename.startswith("<") else None
            )
            identity = (name, path)
            if identity in self.seen:
                continue
            self.seen.add(identity)
            reason = self.issue
            if path is None:
                status, reason = "UNKNOWN", "Namespace, built-in or unknown file origin"
            elif self.issue:
                status = "UNKNOWN"
            else:
                matches = (
                    Path(path) in self.manifest
                    if self.expected == "installed"
                    else Path(path).is_relative_to(self.root)
                )
                status = "PASS" if matches else "MISMATCH"
            self.records.append(
                {
                    "module": name,
                    "expected": self.expected,
                    "distribution": self.distribution,
                    "expected_root": str(self.root) if self.root else None,
                    "actual": path,
                    "status": status,
                    "reason": reason,
                    "first_phase": str(phase),
                }
            )
        return self.report()

    def report(self):
        records = list(self.records)
        loaded = {r["module"] for r in records}
        records.extend(
            {
                "module": name,
                "expected": self.expected,
                "distribution": self.distribution,
                "expected_root": str(self.root) if self.root else None,
                "actual": None,
                "status": "UNKNOWN",
                "reason": "Not observed loaded",
                "first_phase": None,
            }
            for name in sorted(self.requested - loaded)
        )
        statuses = {r["status"] for r in records}
        status = (
            "MISMATCH" if "MISMATCH" in statuses else "UNKNOWN" if "UNKNOWN" in statuses else "PASS"
        )
        return OriginReport(status, records, os.getpid())


def verify_origin(package, *, expected="installed", distribution=None, root=None, requested=()):
    return OriginObserver(
        package, expected=expected, distribution=distribution, root=root, requested=requested
    ).observe()
