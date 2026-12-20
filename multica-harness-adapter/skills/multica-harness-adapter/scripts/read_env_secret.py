"""Read one literal dotenv value for the calling runtime."""

import argparse
import os
from pathlib import Path
import re
import stat
import sys


def read_secret(path, key):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    value = ""
    with os.fdopen(fd, encoding="utf-8") as source:
        info = os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
            raise ValueError("Credential file must be a private regular file owned by the running user")
        for line in source:
            entry = line.strip()
            if entry.startswith("export "):
                entry = entry[7:].lstrip()
            name, equals, raw_value = entry.partition("=")
            if not equals or name.strip() != key:
                continue
            value = raw_value.strip()
            if value.startswith(("'", '"')):
                if len(value) < 2 or value[-1] != value[0]:
                    raise ValueError("Credential has an unmatched quote")
                value = value[1:-1]
    if not value.strip() or "\x00" in value:
        raise ValueError("Credential is missing, empty or invalid")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("key")
    args = parser.parse_args()
    if not args.file.is_absolute() or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", args.key):
        parser.error("expected an absolute file path and an environment variable name")
    try:
        value = read_secret(args.file, args.key)
    except OSError:
        parser.exit(1, "Unable to open or read the credential file\n")
    except UnicodeError:
        parser.exit(1, "Credential file must be UTF-8\n")
    except ValueError as error:
        parser.exit(1, f"{error}\n")
    sys.stdout.write(value)


if __name__ == "__main__":
    main()
