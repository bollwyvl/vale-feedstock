import os
import platform
import shutil
import sys
from pathlib import Path
from subprocess import CompletedProcess, run
from typing import Any

import pytest

IS_WIN = platform.system() == "Windows"
PREFIX = Path(sys.prefix)
PKG_VERSION = os.environ["PKG_VERSION"]
VALE = Path(shutil.which("vale.exe" if IS_WIN else "vale") or "vale-not-found")

GOOD_PY = "good.py"
BAD_PY = "bad.py"
VALE_INI = ".vale.ini"
FILES = {
    VALE_INI: """
Grammars = ALL

[*]
BaseOnStyles = Vale
""",
    BAD_PY: """
def typosss():
    # this docstring has typosss, but the function name does not
    pass
""",
    GOOD_PY: """
def typosss():
    # this docstring has not typos, but the function name does not
    pass
""",
}


def vale(args: list[Any], cwd: Path | None = None) -> CompletedProcess[str]:
    str_args = list(map(str, [VALE, args]))
    print(f"[cwd: {cwd}]", ">>>", *str_args, flush=True)
    res = run(
        str_args,
        shell=False,
        capture_output=True,
        encoding="utf-8",
        check=False,
        cwd=cwd or None,
    )
    print("STDOUT", f"\n{res.stdout}\n")
    print("STDERR", f"\n{res.stderr}\n")
    print("RC", res.returncode, flush=True)
    return res


def test_help() -> None:
    assert vale(["--help"]).returncode == 0


def test_version() -> None:
    res = vale(["--version"])
    assert res.returncode == 0
    assert PKG_VERSION in res.stdout


def test_ls_dirs() -> None:
    res = vale(["ls-dirs"])
    assert res.returncode == 0
    assert f"""{Path(sys.prefix, "share")}""" in res.stdout


@pytest.fixture
def a_vale_project(tmp_path: Path) -> Path:
    for fn, text in FILES.items():
        (tmp_path / fn).write_text(text, encoding="utf-8")
    return tmp_path


def test_check(a_vale_project: Path) -> None:
    res = vale([BAD_PY], cwd=a_vale_project)
    assert res.returncode != 0
    res = vale([GOOD_PY], cwd=a_vale_project)
    assert res.returncode == 0


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-svv"]))
