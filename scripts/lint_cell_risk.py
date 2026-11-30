#!/usr/bin/env python3
"""Reviewer aid: list risky calls in the Python cells of modules/*/module.html.

IT IS NOT A SANDBOX AND NOT A SECURITY BOUNDARY. A cell runs with the learner's own permissions;
this script only points a human reviewer at the lines to read. It can be evaded (getattr, string
building, importlib) and it can flag harmless code. It never fails a build: findings are warnings
and the exit status is 0 unless a module cannot be read (use --strict to exit 1 on any finding).

The cell sources are the ones the learner sees at the default settings (the same text
render_static_outputs.py runs), including cells whose source a page script fills in. Each source is
parsed with `ast`; a cell that does not parse is scanned line by line instead and says so.

Flagged:
  subprocess / os.system / os.popen / os.exec* / os.spawn*      run another program
  socket / requests / urllib / http.client / httpx / aiohttp /
  ftplib / smtplib / telnetlib / websocket(s) / dataretrieval / pygeohydro / pynhd /
  py3dep / pydaymet / ee                                         network access
  shutil.rmtree / os.remove / os.unlink / os.rmdir / os.removedirs / Path.unlink / .rmdir    deletion
  eval / exec / compile / __import__ / importlib.import_module   dynamic code
  asyncio.create_subprocess_* / os.kill                          run or signal a process
  (import aliases are resolved: `import os as o; o.system(..)` is flagged)
  ctypes / pickle / marshal / webbrowser                         native code, unsafe load, opens a browser
  open(...) for writing, Path.write_text/write_bytes, savefig/to_csv/np.save...
      when the target is an absolute path, "~", "..", or a name built from os.environ / expanduser
      (a plain relative name is the working directory and is allowed)
  os.environ / os.getenv                                          reading the environment

Not covered: page JavaScript (see check_csp.py) and reads of absolute paths.

Usage:  python scripts/lint_cell_risk.py              all modules (needs node, like render_static_outputs.py)
        python scripts/lint_cell_risk.py <module-id>...
        python scripts/lint_cell_risk.py --strict     exit 1 when anything is flagged
"""
from __future__ import annotations

import argparse
import ast
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repo_lib import ROOT  # noqa: E402

# whole top-level modules that mean network access; urllib / http / xmlrpc are judged by submodule below
NETWORK = {"socket", "requests", "urllib3", "httpx", "aiohttp", "ftplib", "smtplib", "telnetlib",
           "websocket", "websockets", "dataretrieval", "pygeohydro", "pynhd", "py3dep",
           "pydaymet", "ee", "geemap"}
NETWORK_DOTTED = ("http.client", "http.server", "urllib.request", "xmlrpc.client", "xmlrpc.server")
OTHER_MODULES = {"subprocess": "subprocess", "ctypes": "native code (ctypes)", "pickle": "pickle (unsafe to load)",
                 "marshal": "marshal", "webbrowser": "opens a browser", "multiprocessing": "spawns processes",
                 "pty": "pty"}
CALLS = {
    "os.system": "runs a shell command", "os.popen": "runs a shell command",
    "shutil.rmtree": "deletes a directory tree", "os.remove": "deletes a file", "os.unlink": "deletes a file",
    "os.rmdir": "deletes a directory", "os.removedirs": "deletes directories", "shutil.move": "moves files",
    "os.rename": "renames files", "os.replace": "replaces files", "os.chmod": "changes permissions",
    "importlib.import_module": "dynamic import", "__import__": "dynamic import",
    "eval": "dynamic code (eval)", "exec": "dynamic code (exec)", "compile": "dynamic code (compile)",
    "os.getenv": "reads the environment", "os.putenv": "changes the environment",
    "os.kill": "signals a process", "os.killpg": "signals a process",
    "builtins.exec": "dynamic code (exec)", "builtins.eval": "dynamic code (eval)", "builtins.compile": "dynamic code (compile)",
}
CALL_PREFIXES = {"os.exec": "replaces the process", "os.spawn": "runs another program", "subprocess.": "runs another program",
                 "asyncio.create_subprocess_": "runs another program"}
METHODS_DELETE = {"unlink", "rmdir"}
WRITE_METHODS = {"write_text", "write_bytes"}
SAVE_FUNCS = {"savefig", "to_csv", "to_json", "to_parquet", "to_pickle", "to_excel", "save", "savez", "savez_compressed", "savetxt"}


def dotted(node: ast.AST) -> str:
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return ""


def aliases_of(tree: ast.AST) -> dict[str, str]:
    """local name -> what it stands for, from `import os as o`, `from os import system as s` and the plain forms."""
    out: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                out[a.asname or a.name.split(".")[0]] = a.name if a.asname else a.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            for a in node.names:
                out[a.asname or a.name] = f"{node.module}.{a.name}"
    return out


def resolve(name: str, aliases: dict[str, str]) -> str:
    head, _, rest = name.partition(".")
    full = aliases.get(head)
    if full is None:
        return name
    return f"{full}.{rest}" if rest else full


def is_network(n: str) -> bool:
    return n.split(".")[0] in NETWORK or any(n == d or n.startswith(d + ".") for d in NETWORK_DOTTED)


def outside_cwd(node: ast.AST) -> str | None:
    """Why this path expression is not plainly inside the working directory, or None."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        v = node.value
        if v.startswith(("/", "~", "\\")) or re.match(r"^[A-Za-z]:[\\/]", v):
            return f"absolute or home path {v!r}"
        if ".." in re.split(r"[\\/]", v):
            return f"path with '..' {v!r}"
        return None
    for sub in ast.walk(node):
        if isinstance(sub, ast.Call) and dotted(sub.func).endswith(("expanduser", "gettempdir", "home", "getcwd")):
            return "path built from " + dotted(sub.func)
        if isinstance(sub, ast.Attribute) and dotted(sub) in ("os.environ", "sys.argv"):
            return "path built from " + dotted(sub)
        if isinstance(sub, ast.Constant) and isinstance(sub.value, str) and sub.value.startswith(("/", "~")):
            return f"absolute or home path {sub.value!r}"
    return None  # a variable: not detectable here


def write_mode(call: ast.Call) -> bool:
    mode = None
    if len(call.args) > 1:
        mode = call.args[1]
    for kw in call.keywords:
        if kw.arg == "mode":
            mode = kw.value
    return isinstance(mode, ast.Constant) and isinstance(mode.value, str) and any(c in mode.value for c in "wax+")


def lint_ast(tree: ast.AST) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    aliases = aliases_of(tree)

    def add(node: ast.AST, msg: str) -> None:
        out.append((getattr(node, "lineno", 0), msg))

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            else:   # `from urllib import request` is urllib.request; `from urllib import parse` is not network
                names = [f"{node.module}.{a.name}" for a in node.names] if node.module and not node.level else []
            for n in names:
                top = n.split(".")[0]
                if is_network(n):
                    add(node, f"imports {n}: network access")
                elif top in OTHER_MODULES:
                    add(node, f"imports {n}: {OTHER_MODULES[top]}")
            if isinstance(node, ast.ImportFrom) and (node.module or "") == "os":
                for a in node.names:
                    if a.name in ("system", "popen", "remove", "unlink", "rmdir", "environ", "getenv") or a.name.startswith(("exec", "spawn")):
                        add(node, f"imports os.{a.name}")
            if isinstance(node, ast.ImportFrom) and (node.module or "") == "shutil":
                for a in node.names:
                    if a.name in ("rmtree", "move"):
                        add(node, f"imports shutil.{a.name}")
        elif isinstance(node, ast.Call):
            name = resolve(dotted(node.func), aliases)
            if is_network(name) and name.split(".")[0] in ("urllib", "http", "xmlrpc"):
                add(node, f"{name}(): network access")
            if name in CALLS:
                add(node, f"{name}(): {CALLS[name]}")
            else:
                for pre, why in CALL_PREFIXES.items():
                    if name.startswith(pre):
                        add(node, f"{name}(): {why}")
                        break
            if name == "open" or name.endswith(".open") and name.split(".")[0] in ("io", "codecs", "gzip", "bz2", "lzma", "tarfile", "zipfile"):
                if write_mode(node) and node.args:
                    why = outside_cwd(node.args[0])
                    if why:
                        add(node, f"{name}() for writing, {why}")
            if isinstance(node.func, ast.Attribute):
                meth = node.func.attr
                if meth in METHODS_DELETE and not name.startswith(("os.",)):
                    add(node, f".{meth}(): deletes a path")
                if meth in WRITE_METHODS:
                    why = outside_cwd(node.func.value)
                    if why:
                        add(node, f".{meth}(), {why}")
                if meth in SAVE_FUNCS and node.args:
                    why = outside_cwd(node.args[0])
                    if why:
                        add(node, f".{meth}() writes, {why}")
        elif isinstance(node, ast.Attribute) and resolve(dotted(node), aliases) == "os.environ":
            add(node, "os.environ: reads the environment")
    return sorted(set(out))


LINE_RULES = [
    (re.compile(r"\b(?:import|from)\s+(?:subprocess|socket|requests|urllib|http\.client|httpx|aiohttp|ctypes|pickle|webbrowser)\b"), "risky import"),
    (re.compile(r"\bos\.(?:system|popen|remove|unlink|rmdir|environ|getenv|exec\w*|spawn\w*)\b"), "risky os call"),
    (re.compile(r"\bshutil\.rmtree\b"), "shutil.rmtree"),
    (re.compile(r"(?<![\w.])(?:eval|exec)\s*\("), "eval/exec"),
]


def lint_lines(src: str) -> list[tuple[int, str]]:
    out = []
    for i, line in enumerate(src.splitlines(), 1):
        code = line.split("#", 1)[0]
        for rx, why in LINE_RULES:
            if rx.search(code):
                out.append((i, f"{why} (line scan, cell did not parse)"))
    return out


def lint_source(src: str) -> tuple[list[tuple[int, str]], bool]:
    """(findings, parsed). Notebook magics and shell escapes are flagged and blanked before parsing."""
    out: list[tuple[int, str]] = []
    cleaned = []
    for i, line in enumerate(src.splitlines(), 1):
        s = line.lstrip()
        if s.startswith("!") or s.startswith("%"):
            out.append((i, f"notebook shell/magic line: {s[:40]!r}"))
            cleaned.append("")
        else:
            cleaned.append(line)
    try:
        tree = ast.parse("\n".join(cleaned))
    except SyntaxError:
        return sorted(set(out + lint_lines(src))), False
    return sorted(set(out + lint_ast(tree))), True


def module_ids() -> list[str]:
    return sorted(p.parent.name for p in (ROOT / "modules").glob("*/module.html"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("modules", nargs="*")
    ap.add_argument("--strict", action="store_true", help="exit 1 when anything is flagged")
    a = ap.parse_args()
    import render_static_outputs as rso  # reuses its cell-source extraction (needs node)

    ids = a.modules or module_ids()
    total = ncells = 0
    for mod in ids:
        for cell in rso.cells_of(mod):
            ncells += 1
            findings, parsed = lint_source(cell["source"])
            for line, msg in findings:
                total += 1
                print(f"WARN {mod}/{cell['id']}:{line}: {msg}")
                if os.environ.get("GITHUB_ACTIONS"):   # shows up on the PR's checks page
                    print(f"::warning title=Risky call in a lesson cell::{mod}/{cell['id']}:{line}: {msg}")
            if not parsed:
                print(f"NOTE {mod}/{cell['id']}: source did not parse as Python; scanned line by line")
    print(f"risky-call lint: {total} finding(s) in {ncells} cell(s) of {len(ids)} module(s). "
          "Warnings for human review, not a sandbox: read the cell code itself.")
    return 1 if (a.strict and total) else 0


if __name__ == "__main__":
    sys.exit(main())
