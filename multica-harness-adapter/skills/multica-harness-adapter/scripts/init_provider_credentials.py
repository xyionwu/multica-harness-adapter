"""Install the runtime helper and reserve a private dotenv file."""

import argparse
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile


def check_private(path, expected_type):
    info = path.lstat()
    if (
        stat.S_IFMT(info.st_mode) != expected_type
        or info.st_uid != os.geteuid()
        or info.st_mode & 0o077
    ):
        raise ValueError(f"Expected a private, user-owned path: {path}")


def install(root, filename):
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    check_private(root, stat.S_IFDIR)
    for directory in (root / "bin", root / "credentials"):
        directory.mkdir(mode=0o700, exist_ok=True)
        check_private(directory, stat.S_IFDIR)

    credential_file = root / "credentials" / filename
    try:
        fd = os.open(credential_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        check_private(credential_file, stat.S_IFREG)
    else:
        os.close(fd)

    source = Path(__file__).resolve().with_name("read_env_secret.py")
    helper = root / "bin" / "read-env-secret.py"
    with tempfile.NamedTemporaryFile(dir=helper.parent, delete=False) as copy:
        temporary = Path(copy.name)
        try:
            with source.open("rb") as bundled:
                shutil.copyfileobj(bundled, copy)
            copy.close()
            temporary.replace(helper)
        finally:
            temporary.unlink(missing_ok=True)
    return helper, credential_file


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("filename", help="credential filename, e.g. zenmux.env")
    parser.add_argument("--root", type=Path, default=Path.home() / ".config/multica-harness-adapter")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.env", args.filename):
        parser.error("expected a filename such as zenmux.env")
    try:
        helper, credential_file = install(args.root.absolute(), args.filename)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(helper)
    print(credential_file)


if __name__ == "__main__":
    main()
