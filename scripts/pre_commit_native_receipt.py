"""Validate container outputs and retain local native review evidence."""

from __future__ import annotations

import json
import os
import stat
import sys
import uuid
from contextlib import contextmanager, suppress
from pathlib import Path


_MAX_OUTPUT_BYTES = 2 * 1024 * 1024


@contextmanager
def _directory(path: Path | str, *, parent: int | None = None):
    descriptor = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        yield descriptor
    finally:
        os.close(descriptor)


def _read_output(directory: int, name: str) -> bytes:
    try:
        expected = os.stat(name, dir_fd=directory, follow_symlinks=False)
        if not stat.S_ISREG(expected.st_mode) or expected.st_size > _MAX_OUTPUT_BYTES:
            raise ValueError(f"Invalid review output: {name}")
        descriptor = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        with os.fdopen(descriptor, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or not os.path.samestat(info, expected):
                raise ValueError(f"Invalid review output: {name}")
            data = stream.read(_MAX_OUTPUT_BYTES + 1)
    except OSError as error:
        raise ValueError(f"Invalid review output: {name}") from error
    if len(data) > _MAX_OUTPUT_BYTES:
        raise ValueError(f"Invalid review output: {name}")
    return data


def _retain(directory: int, name: str, data: bytes) -> None:
    with suppress(FileNotFoundError):
        info = os.stat(name, dir_fd=directory, follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError(f"Invalid retained review destination: {name}")
    temporary = f".native-review-{uuid.uuid4().hex}"
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=directory)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
        os.replace(temporary, name, src_dir_fd=directory, dst_dir_fd=directory)
    finally:
        with suppress(FileNotFoundError):
            os.unlink(temporary, dir_fd=directory)


def _retain_results(receipt_data: bytes, report: object) -> None:
    with suppress(FileExistsError):
        os.mkdir(".specfact")
    with _directory(".specfact") as root:
        with suppress(FileExistsError):
            os.mkdir("reports", dir_fd=root)
        with _directory("reports", parent=root) as reports:
            _retain(reports, "native-pre-commit-review.json", receipt_data)
        if isinstance(report, dict):
            _retain(root, "code-review.json", (json.dumps(report, indent=2) + "\n").encode())


def _main() -> int:
    output, snapshot, base, status = sys.argv[1:]
    result = int(status)
    with _directory(Path(output)) as directory:
        receipt_data = _read_output(directory, "receipt.json")
        if result:
            with suppress(FileNotFoundError):
                os.stat("pytest.log", dir_fd=directory, follow_symlinks=False)
                log = _read_output(directory, "pytest.log").decode(errors="replace")
                sys.stderr.write("\n".join(log.splitlines()[-80:]) + "\n")
    receipt = json.loads(receipt_data)
    if not isinstance(receipt, dict) or receipt.get("head") != snapshot or receipt.get("merge_base") != base:
        raise ValueError("Independent native review receipt does not match the reviewed staged subject.")
    report = receipt.get("policy_report")
    if result == 0 and (receipt.get("status") != "PASS" or not isinstance(report, dict)):
        raise ValueError("Independent native review did not retain a passing policy report.")
    _retain_results(receipt_data, None if result else report)
    return result


if __name__ == "__main__":
    try:
        raise SystemExit(_main())
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
