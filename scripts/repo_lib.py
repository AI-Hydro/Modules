"""Small helpers shared by the repository scripts (API build, docs generation, validation)."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = "https://raw.githubusercontent.com/AI-Hydro/Modules/main"
TREE = "https://github.com/AI-Hydro/Modules/tree/main"


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def manifests() -> dict[str, dict]:
    """moduleId -> manifest.json content, sorted by module directory name."""
    out = {}
    for p in sorted((ROOT / "modules").glob("*/manifest.json")):
        m = read_json(p)
        out[m.get("moduleId") or p.parent.name] = m
    return out


def courses() -> list[tuple[Path, dict]]:
    return [(p, read_json(p)) for p in sorted((ROOT / "courses").glob("*/course.json"))]


def git_date(path: str, first: bool = False) -> str | None:
    """Author date (YYYY-MM-DD) of the last (or first) commit touching `path`; None without history."""
    cmd = ["git", "-C", str(ROOT), "log", "--format=%as"]
    cmd += ["--diff-filter=A"] if first else ["-1"]
    cmd += ["--", path]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    lines = [ln for ln in r.stdout.split() if ln]
    if not lines:
        return None
    return lines[-1] if first else lines[0]


def sha256_file(path: Path) -> str:
    """sha256 (hex) of the file's exact bytes, which are what raw.githubusercontent.com serves."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hashed_files(rels: list[str]) -> dict:
    """The trust-anchor block of an API entry for the repo-relative `rels` (posix paths).

    {"files": [{"path", "sha256"}, ...] sorted by path, "content_sha256": ...} where content_sha256 is the
    sha256 of the text "<sha256>  <path>\\n" for each file in that order (`sha256sum` format, so it can be
    reproduced with `sha256sum <files> | sha256sum` run from the repo root).
    """
    files = [{"path": r, "sha256": sha256_file(ROOT / r)} for r in sorted(set(rels))]
    listing = "".join(f"{f['sha256']}  {f['path']}\n" for f in files)
    return {"files": files, "content_sha256": hashlib.sha256(listing.encode("utf-8")).hexdigest()}


def raw_path(url: str) -> str:
    """Repo-relative path of a raw.githubusercontent.com URL under RAW; ValueError for anything else."""
    prefix = RAW + "/"
    if not url.startswith(prefix) or len(url) == len(prefix):
        raise ValueError(f"not a {prefix} URL: {url}")
    return url[len(prefix):]
