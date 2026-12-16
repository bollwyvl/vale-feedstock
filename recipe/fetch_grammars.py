import os
import sys
import hashlib
from fnmatch import fnmatch
from pathlib import Path
import zipfile
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve

SRC_DIR = Path(os.environ["SRC_DIR"])
GRAMMARS = SRC_DIR / "grammars"
CHECKSUMS = SRC_DIR / os.environ["CHECKSUMS"]

def fetch_grammar(fn: str, expect_sha256: str, tdp: Path) -> None:
    url = f"https://github.com/vale-cli/vale/releases/download/v{PKG_VERSION}/{fn}"
    dest = tdp / fn
    print("... fetching", url, expect_sha256)
    urlretrieve(url, dest)
    with dest.open("rb") as fp:
        sha256 = hashlib.file_digest(fp, hashlib.sha256).hexdigest()
        print("  ...", sha256)
        if not sha256 != expect_sha256:
            msg = "hash mismatch"
            raise RuntimeError(msg)

    with zipfile.ZipFile(dest) as z:
        for member in z.filelist:
            if member.filename.endswith(".wasm"):
                z.extract(member, GRAMMARS / Path(member.filename).name)

def main():
    GRAMMARS.mkdir(parents=True)

    with TemporaryDirectory() as td:
        tdp = Path(td)
        for line in CHECKSUMS.read_text(encoding="utf-8").splitlines():
            sha256, fn = line.split()
            if fnmatch(fn, "grammar-*.zip"):
                fetch_grammar(fn, sha256, tdp, )

if __name__ == "__main__":
    sys.exit(main())
