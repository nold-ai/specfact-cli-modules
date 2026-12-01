#!/usr/bin/env python3
# ruff: noqa: N999
"""Verify bundled module checksums/signatures against full module payload."""

from __future__ import annotations

import argparse
import base64
import hashlib
import importlib.util
import json
import os
import py_compile
import stat
import struct
import subprocess
import sys
import tempfile
from collections.abc import Callable
from functools import wraps
from pathlib import Path
from typing import TYPE_CHECKING, Any, BinaryIO, TypeVar, cast

import yaml


_FuncT = TypeVar("_FuncT", bound=Callable[..., Any])

if TYPE_CHECKING:
    from beartype import beartype
    from icontract import ensure, require
else:
    try:
        from beartype import beartype
    except ImportError:

        def beartype(func: _FuncT) -> _FuncT:
            return func

    try:
        from icontract import ensure, require
    except ImportError:

        def require(
            _condition: Callable[..., bool],
            _description: str | None = None,
        ) -> Callable[[_FuncT], _FuncT]:
            def decorator(func: _FuncT) -> _FuncT:
                @wraps(func)
                def wrapper(*args: Any, **kwargs: Any) -> Any:
                    return func(*args, **kwargs)

                return cast(_FuncT, wrapper)

            return decorator

        def ensure(
            _condition: Callable[..., bool],
            _description: str | None = None,
        ) -> Callable[[_FuncT], _FuncT]:
            return require(_condition, _description)


try:
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ed25519, padding, rsa
except ImportError:
    InvalidSignature = None
    hashes = None
    serialization = None
    ed25519 = None
    padding = None
    rsa = None


_IGNORED_MODULE_DIR_NAMES = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "logs"}
_PAYLOAD_FROM_FS_IGNORED_DIRS = _IGNORED_MODULE_DIR_NAMES | {".git", "tests"}
_IGNORED_MODULE_FILE_SUFFIXES = {".pyc", ".pyo"}
_MANIFEST_NAMES = {"module-package.yaml", "metadata.yaml"}
_REPLACEMENT_PUBLIC_KEY = Path(__file__).resolve().parents[1] / "ci" / "module-signing-public-next.pem"
_REPLACEMENT_PUBLIC_KEY_SHA256 = "68ebe68cd4394c5319b85fe5b021460f3bae411dbfad795782657d0fe005d053"


def _emit_line(message: str, *, error: bool = False) -> None:
    stream = sys.stderr if error else sys.stdout
    stream.write(f"{message}\n")


def _canonical_manifest_payload(manifest_data: dict[str, Any]) -> bytes:
    payload = dict(manifest_data)
    payload.pop("integrity", None)
    return yaml.safe_dump(payload, sort_keys=True, allow_unicode=False).encode("utf-8")


def _ignored_dirs(*, payload_from_filesystem: bool) -> set[str]:
    return _PAYLOAD_FROM_FS_IGNORED_DIRS if payload_from_filesystem else _IGNORED_MODULE_DIR_NAMES


def _is_hashable(path: Path, *, module_dir_resolved: Path, ignored_dirs: set[str]) -> bool:
    rel = path.resolve().relative_to(module_dir_resolved)
    if any(part in ignored_dirs for part in rel.parts):
        return False
    return path.suffix.lower() not in _IGNORED_MODULE_FILE_SUFFIXES


def _filesystem_files(module_dir: Path, *, module_dir_resolved: Path, ignored_dirs: set[str]) -> list[Path]:
    return sorted(
        (
            p
            for p in module_dir.rglob("*")
            if p.is_file() and _is_hashable(p, module_dir_resolved=module_dir_resolved, ignored_dirs=ignored_dirs)
        ),
        key=lambda p: p.resolve().relative_to(module_dir_resolved).as_posix(),
    )


def _git_tracked_files(module_dir: Path, *, module_dir_resolved: Path, ignored_dirs: set[str]) -> list[Path]:
    listed = subprocess.run(
        ["git", "ls-files", module_dir.as_posix()],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.splitlines()
    git_files = [(Path.cwd() / line.strip()) for line in listed if line.strip()]
    return sorted(
        (
            path
            for path in git_files
            if path.is_file() and _is_hashable(path, module_dir_resolved=module_dir_resolved, ignored_dirs=ignored_dirs)
        ),
        key=lambda p: p.resolve().relative_to(module_dir_resolved).as_posix(),
    )


def _module_files(module_dir: Path, *, payload_from_filesystem: bool) -> list[Path]:
    module_dir_resolved = module_dir.resolve()
    ignored_dirs = _ignored_dirs(payload_from_filesystem=payload_from_filesystem)
    if payload_from_filesystem:
        return _filesystem_files(module_dir, module_dir_resolved=module_dir_resolved, ignored_dirs=ignored_dirs)
    try:
        return _git_tracked_files(module_dir, module_dir_resolved=module_dir_resolved, ignored_dirs=ignored_dirs)
    except (subprocess.CalledProcessError, OSError, ValueError):
        return _filesystem_files(module_dir, module_dir_resolved=module_dir_resolved, ignored_dirs=ignored_dirs)


def _payload_entry(path: Path, *, module_dir_resolved: Path) -> str:
    rel = path.resolve().relative_to(module_dir_resolved).as_posix()
    if rel in _MANIFEST_NAMES:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError(f"Invalid manifest YAML: {path}")
        data = _canonical_manifest_payload(raw)
    else:
        data = path.read_bytes()
    return f"{rel}:{hashlib.sha256(data).hexdigest()}"


def _module_payload(module_dir: Path, *, payload_from_filesystem: bool = False) -> bytes:
    module_dir_resolved = module_dir.resolve()
    entries = [
        _payload_entry(path, module_dir_resolved=module_dir_resolved)
        for path in _module_files(module_dir, payload_from_filesystem=payload_from_filesystem)
    ]
    return "\n".join(entries).encode("utf-8")


def _parse_checksum(checksum: str) -> tuple[str, str]:
    if ":" not in checksum:
        raise ValueError("Checksum must be in algo:hex format")
    algo, digest = checksum.split(":", 1)
    algo = algo.strip().lower()
    digest = digest.strip().lower()
    if algo not in {"sha256", "sha384", "sha512"}:
        raise ValueError(f"Unsupported checksum algorithm: {algo}")
    if not digest:
        raise ValueError("Checksum digest is empty")
    return algo, digest


def _checksum_matches(module_dir: Path, *, algo: str, digest: str, payload_from_filesystem: bool) -> bool:
    payload = _module_payload(module_dir, payload_from_filesystem=payload_from_filesystem)
    actual = hashlib.new(algo, payload).hexdigest().lower()
    return actual == digest


def _verify_present_signature(
    payload: bytes,
    signature: str,
    *,
    require_signature: bool,
    public_key_pem: str,
    allow_missing_public_key: bool,
) -> None:
    if not signature:
        if require_signature:
            raise ValueError("missing integrity.signature")
        return
    if not public_key_pem:
        if require_signature or not allow_missing_public_key:
            raise ValueError("public key required to verify signature")
        return
    _verify_signature(payload, signature, public_key_pem)


def _cryptography_backend_available() -> bool:
    return all(
        dependency is not None for dependency in (InvalidSignature, hashes, serialization, ed25519, padding, rsa)
    )


def _cryptography_backend() -> tuple[Any, Any, Any, Any, Any, Any]:
    if not _cryptography_backend_available():
        raise ValueError("cryptography backend missing; install with `python3 -m pip install cryptography cffi`")
    return (
        cast(Any, InvalidSignature),
        cast(Any, hashes),
        cast(Any, serialization),
        cast(Any, ed25519),
        cast(Any, padding),
        cast(Any, rsa),
    )


def _verify_signature(payload: bytes, signature_b64: str, public_key_pem: str) -> None:
    invalid_signature, crypto_hashes, crypto_serialization, crypto_ed25519, crypto_padding, crypto_rsa = (
        _cryptography_backend()
    )

    public_key = crypto_serialization.load_pem_public_key(public_key_pem.encode("utf-8"))
    public_der = public_key.public_bytes(
        crypto_serialization.Encoding.DER, crypto_serialization.PublicFormat.SubjectPublicKeyInfo
    )
    if hashlib.sha256(public_der).hexdigest() == "98295305a48a4ab7801d537f1caa65ce8014ef75fab67d7473a59e5f2964d35a":
        raise ValueError("The previous SpecFact module signing key is revoked")
    signature = base64.b64decode(signature_b64, validate=True)

    try:
        if isinstance(public_key, crypto_rsa.RSAPublicKey):
            public_key.verify(signature, payload, crypto_padding.PKCS1v15(), crypto_hashes.SHA256())
            return
        if isinstance(public_key, crypto_ed25519.Ed25519PublicKey):
            public_key.verify(signature, payload)
            return
    except invalid_signature as exc:
        raise ValueError("Signature validation failed") from exc
    raise ValueError("Unsupported public key type (RSA or Ed25519 required)")


def _resolve_public_key(args: argparse.Namespace) -> str:
    if args.public_key_file:
        return Path(args.public_key_file).read_text(encoding="utf-8").strip()
    if _REPLACEMENT_PUBLIC_KEY.is_file() and not args.public_key_pem:
        return _REPLACEMENT_PUBLIC_KEY.read_text(encoding="utf-8").strip()
    env_key_file = os.environ.get("SPECFACT_MODULE_PUBLIC_SIGN_KEY_FILE", "").strip()
    if not env_key_file:
        env_key_file = os.environ.get("SPECFACT_MODULE_SIGNING_PUBLIC_KEY_FILE", "").strip()
    if env_key_file:
        return Path(env_key_file).read_text(encoding="utf-8").strip()
    env_key_inline = os.environ.get("SPECFACT_MODULE_PUBLIC_SIGN_KEY", "").strip()
    if not env_key_inline:
        env_key_inline = os.environ.get("SPECFACT_MODULE_SIGNING_PUBLIC_KEY_PEM", "").strip()
    if env_key_inline:
        return env_key_inline
    env_key = (args.public_key_pem or "").strip()
    if env_key:
        return env_key
    default_paths = [
        Path("resources/keys/module-signing-public.pem"),
        Path("src/specfact_cli/resources/keys/module-signing-public.pem"),
        Path.home() / ".specfact" / "sign-keys" / "module-signing-public.pem",
    ]
    for default_path in default_paths:
        if default_path.exists():
            return default_path.read_text(encoding="utf-8").strip()
    return ""


def _iter_manifests() -> list[Path]:
    roots = [Path("packages")]
    manifests: list[Path] = []
    for root in roots:
        if not root.exists():
            continue
        manifests.extend(sorted(root.rglob("module-package.yaml")))
    return manifests


def _read_manifest_version(path: Path) -> str | None:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        return None
    value = raw.get("version")
    if value is None:
        return None
    version = str(value).strip()
    return version or None


def _read_manifest_version_from_git(ref: str, manifest_path: Path) -> str | None:
    try:
        output = subprocess.run(
            ["git", "show", f"{ref}:{manifest_path.as_posix()}"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (subprocess.CalledProcessError, OSError):
        return None
    try:
        raw = yaml.safe_load(output.stdout)
    except yaml.YAMLError:
        return None
    if not isinstance(raw, dict):
        return None
    value = raw.get("version")
    if value is None:
        return None
    version = str(value).strip()
    return version or None


def _resolve_version_check_base(explicit_base: str | None) -> str:
    if explicit_base and explicit_base.strip():
        return explicit_base.strip()

    env_base_ref = (os.environ.get("GITHUB_BASE_REF", "") or "").strip()
    if env_base_ref:
        return f"origin/{env_base_ref}"
    return "HEAD~1"


def _changed_manifests_from_git(base_ref: str) -> list[Path]:
    try:
        output = subprocess.run(
            [
                "git",
                "diff",
                "--name-only",
                f"{base_ref}...HEAD",
                "--",
                "packages",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
    except (subprocess.CalledProcessError, OSError) as exc:
        raise ValueError(f"Unable to diff manifests against base ref '{base_ref}': {exc}") from exc

    manifests: list[Path] = []
    seen: set[Path] = set()
    for line in output.stdout.splitlines():
        changed_path = Path(line.strip())
        if not changed_path:
            continue
        parts = changed_path.parts
        manifest: Path | None = None
        if len(parts) >= 2 and parts[0] == "packages":
            manifest = Path(*parts[:2]) / "module-package.yaml"
        if manifest and manifest.exists() and manifest not in seen:
            manifests.append(manifest)
            seen.add(manifest)
    return manifests


def _signature_only_blobs(manifest: Path, base_ref: str) -> tuple[bytes, bytes]:
    """Read the exact before and after blobs for one regular manifest change."""
    change = subprocess.check_output(
        [
            "git",
            "diff",
            "--raw",
            "--no-renames",
            "--no-abbrev",
            "-z",
            f"{base_ref}...HEAD",
            "--",
            manifest.parent.as_posix(),
        ]
    )
    row, path, end = change.split(b"\0")
    before_mode, after_mode, before_blob, after_blob, status = row.removeprefix(b":").split()
    if (
        path != os.fsencode(manifest.as_posix())
        or end
        or status != b"M"
        or before_mode != after_mode
        or before_mode not in (b"100644", b"100755")
    ):
        raise ValueError("Bundle diff is not a regular manifest-only change")
    before = subprocess.check_output(["git", "cat-file", "blob", before_blob.decode("ascii")])
    after = subprocess.check_output(["git", "cat-file", "blob", after_blob.decode("ascii")])
    return before, after


def _replacement_signature_data(before: bytes, after: bytes) -> dict[str, Any] | None:
    old_data, new_data = yaml.safe_load(before), yaml.safe_load(after)
    old_signature = old_data["integrity"]["signature"]
    new_signature = new_data["integrity"]["signature"]
    if not isinstance(old_signature, str) or not isinstance(new_signature, str):
        return None
    old_bytes, new_bytes = old_signature.encode("ascii"), new_signature.encode("ascii")
    if not old_bytes or not new_bytes or old_bytes == new_bytes or before.count(old_bytes) != 1:
        return None
    old_data["integrity"]["signature"] = new_signature
    if before.replace(old_bytes, new_bytes, 1) != after or old_data != new_data:
        return None
    return cast(dict[str, Any], new_data)


def _is_authenticated_signature_rotation(manifest: Path, base_ref: str) -> bool:
    """Verify a replacement signature over a byte-identical source package."""
    try:
        before, after = _signature_only_blobs(manifest, base_ref)
        if manifest.is_symlink() or manifest.read_bytes() != after:
            return False
        new_data = _replacement_signature_data(before, after)
        if new_data is None:
            return False
        if _matches_published_cutoff(manifest, new_data):
            return False

        pem = _REPLACEMENT_PUBLIC_KEY.read_text(encoding="utf-8")
        _, _, crypto_serialization, _, _, _ = _cryptography_backend()
        key = crypto_serialization.load_pem_public_key(pem.encode("utf-8"))
        key_der = key.public_bytes(
            crypto_serialization.Encoding.DER, crypto_serialization.PublicFormat.SubjectPublicKeyInfo
        )
        if hashlib.sha256(key_der).hexdigest() != _REPLACEMENT_PUBLIC_KEY_SHA256:
            return False
        verify_manifest(manifest, require_signature=True, public_key_pem=pem, payload_from_filesystem=True)
    except (OSError, ValueError, TypeError, KeyError, yaml.YAMLError, subprocess.CalledProcessError):
        return False
    return True


def _verify_version_bumps(base_ref: str, *, allow_signature_rotation: bool = True) -> list[str]:
    failures: list[str] = []
    for manifest in _changed_manifests_from_git(base_ref):
        current_version = _read_manifest_version(manifest)
        previous_version = _read_manifest_version_from_git(base_ref, manifest)
        if not current_version or not previous_version:
            continue
        if current_version == previous_version:
            if allow_signature_rotation and _is_authenticated_signature_rotation(manifest, base_ref):
                continue
            failures.append(
                f"FAIL {manifest}: module version was not incremented (still {current_version}) compared to {base_ref}"
            )
    return failures


_RELEASE_CACHE_IMPORT_REFERENCE = """
from importlib.machinery import SourceFileLoader
from importlib.util import cache_from_source
from pathlib import Path
import sys

temporary_source, canonical_filename = sys.argv[1:]


class ReferenceLoader(SourceFileLoader):
    def source_to_code(self, data, path, *args, **kwargs):
        return super().source_to_code(data, canonical_filename, *args, **kwargs)


loader = ReferenceLoader("_specfact_cutoff_reference", temporary_source)
loader.get_code(loader.name)
sys.stdout.buffer.write(Path(cache_from_source(temporary_source)).read_bytes()[16:])
"""


def _release_cache_source(cache: Path) -> tuple[Path, int] | None:
    try:
        source = Path(importlib.util.source_from_cache(str(cache)))
    except ValueError:
        return None
    for optimization in (0, 1, 2):
        expected = importlib.util.cache_from_source(str(source), optimization=str(optimization) if optimization else "")
        if cache == Path(expected):
            return source, optimization
    return None


def _release_cache_header_matches(header: bytes, source: Path, payload: bytes) -> bool:
    if len(header) != 16 or header[:4] != importlib.util.MAGIC_NUMBER:
        return False
    flags = int.from_bytes(header[4:8], "little")
    if flags in (1, 3):
        return header[8:] == importlib.util.source_hash(payload)
    stamp = struct.pack("<II", int(source.stat().st_mtime) & 0xFFFFFFFF, len(payload) & 0xFFFFFFFF)
    return flags == 0 and header[8:] == stamp


def _release_cache_body_matches(stream: BinaryIO, source: Path, payload: bytes, optimization: int) -> bool:
    """Compare compiler output without reading candidate code in either compiler."""
    with tempfile.TemporaryDirectory(prefix="specfact-release-cache-") as directory:
        temporary = Path(directory)
        reference_source = temporary / "source.py"
        reference_cache = temporary / "compiled.pyc"
        reference_source.write_bytes(payload)
        py_compile.compile(
            str(reference_source), cfile=str(reference_cache), dfile=str(source), doraise=True, optimize=optimization
        )
        expected = reference_cache.read_bytes()[16:]
        if stream.read(len(expected) + 1) == expected:
            return True

        # The standard loader can serialize code differently from py_compile.
        # It sees only the private source copy. The real path labels the code object.
        flags = ["-" + "O" * optimization] if optimization else []
        imported = subprocess.run(
            [
                sys.executable,
                "-I",
                "-S",
                *flags,
                "-c",
                _RELEASE_CACHE_IMPORT_REFERENCE,
                str(reference_source),
                str(source),
            ],
            cwd=temporary,
            env={},
            capture_output=True,
            check=True,
            timeout=10,
        ).stdout
        stream.seek(16)
        return bool(imported) and stream.read(len(imported) + 1) == imported


def _release_cache_compiler_filenames(source: Path, caller_source: Path) -> list[Path]:
    """Accept known compiler labels only when they identify the authenticated file."""
    candidates = [caller_source]
    if sys.platform == "darwin" and source.parts[:3] in {("/", "private", "tmp"), ("/", "private", "var")}:
        candidates.append(Path("/").joinpath(*source.parts[2:]))
    filenames = [source]
    for candidate in dict.fromkeys(candidates):
        if candidate == source:
            continue
        try:
            if candidate.samefile(source):
                filenames.append(candidate)
        except OSError:
            continue
    return filenames


def _release_cache_matches(
    cache: Path, root: Path, caller_root: Path, entries: dict[str, str], tracked: set[str]
) -> bool:
    binding = _release_cache_source(cache)
    if binding is None or cache.relative_to(root).as_posix() in tracked:
        return False
    source, optimization = binding
    relative_source = source.relative_to(root)
    expected = entries.get(relative_source.as_posix())
    if expected is None:
        return False
    try:
        payload = source.read_bytes()
        if hashlib.sha256(payload).hexdigest() != expected:
            return False
        with cache.open("rb") as stream:
            if not _release_cache_header_matches(stream.read(16), source, payload):
                return False
            for filename in _release_cache_compiler_filenames(source, caller_root / relative_source):
                stream.seek(16)
                if _release_cache_body_matches(stream, filename, payload, optimization):
                    return True
    except (OSError, py_compile.PyCompileError, subprocess.SubprocessError):
        return False
    return False


def _verify_release_caches(caches: list[Path], root: Path, caller_root: Path, entries: dict[str, str]) -> None:
    if not caches:
        return
    try:
        listing = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", "ls-files", "-z", "--"],
            cwd=root,
            env={"PATH": os.defpath},
            capture_output=True,
            check=True,
            timeout=10,
        ).stdout
    except (OSError, subprocess.SubprocessError) as err:
        raise ValueError("Cannot verify release bytecode cache tracking") from err
    tracked = {os.fsdecode(name) for name in listing.split(b"\0")}
    for cache in caches:
        if not _release_cache_matches(cache, root, caller_root, entries, tracked):
            raise ValueError(f"Untrusted release bytecode cache: {cache.relative_to(root).as_posix()}")


def _matches_published_cutoff(manifest_path: Path, raw: dict[str, Any]) -> bool:
    inventory_path = Path(__file__).resolve().parents[1] / "ci" / "official-module-release-cutoff.json"
    if not inventory_path.is_file():
        return False
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    versions = inventory["archives"].get(str(raw.get("name")), {})
    expected = versions.get(str(raw.get("version")))
    if expected is None:
        return False
    caller_root = manifest_path.parent
    if caller_root.is_symlink():
        raise ValueError("Release module root must not be a symlink")
    root = caller_root.resolve()
    entries: dict[str, str] = {}
    caches: list[Path] = []
    for path in root.rglob("*"):
        mode = path.lstat().st_mode
        if stat.S_ISLNK(mode):
            raise ValueError("Release module tree must not contain symlinks")
        if stat.S_ISDIR(mode):
            continue
        if not stat.S_ISREG(mode):
            raise ValueError("Release module tree must contain only regular files")
        if path.parent.name == "__pycache__" and path.suffix == ".pyc":
            caches.append(path)
            continue
        entries[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    digest = hashlib.sha256("\n".join(f"{name}:{entries[name]}" for name in sorted(entries)).encode()).hexdigest()
    if digest != expected["tree"]:
        raise ValueError("Published module files do not match the approved release cutoff")
    _verify_release_caches(caches, root, caller_root, entries)
    return True


@beartype
@require(lambda manifest_path: manifest_path.exists(), "manifest_path must exist")
@ensure(lambda result: result in {"git", "filesystem"}, "verification mode must be explicit")
def verify_manifest(
    manifest_path: Path,
    *,
    require_signature: bool,
    public_key_pem: str,
    payload_from_filesystem: bool = False,
    allow_missing_public_key: bool = False,
) -> str:
    raw = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("manifest YAML must be object")
    if _matches_published_cutoff(manifest_path, raw):
        return "filesystem"
    integrity = raw.get("integrity")
    if not isinstance(integrity, dict):
        raise ValueError("missing integrity metadata")

    checksum = str(integrity.get("checksum", "")).strip()
    if not checksum:
        raise ValueError("missing integrity.checksum")
    algo, digest = _parse_checksum(checksum)
    verification_mode = "filesystem" if payload_from_filesystem else "git"
    payload = _module_payload(manifest_path.parent, payload_from_filesystem=payload_from_filesystem)
    actual = hashlib.new(algo, payload).hexdigest().lower()
    if actual != digest:
        if not payload_from_filesystem and _checksum_matches(
            manifest_path.parent,
            algo=algo,
            digest=digest,
            payload_from_filesystem=True,
        ):
            verification_mode = "filesystem"
            payload = _module_payload(manifest_path.parent, payload_from_filesystem=True)
        else:
            raise ValueError("checksum mismatch")

    _verify_present_signature(
        payload,
        str(integrity.get("signature", "")).strip(),
        require_signature=require_signature,
        public_key_pem=public_key_pem,
        allow_missing_public_key=allow_missing_public_key,
    )
    return verification_mode


@beartype
@require(lambda manifest_path: manifest_path.exists(), "manifest_path must exist")
@ensure(lambda result: result is None, "integrity-shape-only verification raises or returns None")
def verify_manifest_integrity_shape_only(
    manifest_path: Path,
    *,
    require_signature: bool,
) -> None:
    raw = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("manifest YAML must be object")
    integrity = raw.get("integrity")
    if not isinstance(integrity, dict):
        raise ValueError("missing integrity metadata")

    checksum = str(integrity.get("checksum", "")).strip()
    if not checksum:
        raise ValueError("missing integrity.checksum")
    _parse_checksum(checksum)
    signature = str(integrity.get("signature", "")).strip()
    if require_signature and not signature:
        raise ValueError("missing integrity.signature")
    if signature and len(signature) < 32:
        raise ValueError("integrity.signature is present but implausibly short")


def _parse_verify_cli_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--require-signature", action="store_true", help="Require integrity.signature for every manifest"
    )
    parser.add_argument("--public-key-file", default="", help="Path to PEM public key")
    parser.add_argument(
        "--public-key-pem",
        default="",
        help="Inline PEM public key content (optional; fallback after --public-key-file)",
    )
    parser.add_argument(
        "--enforce-version-bump",
        action="store_true",
        help="Fail when changed module manifests keep the same version as base ref",
    )
    parser.add_argument(
        "--version-check-base",
        default="",
        help="Git base ref for version-bump checks (default: origin/$GITHUB_BASE_REF or HEAD~1)",
    )
    parser.add_argument(
        "--payload-from-filesystem",
        action="store_true",
        help=(
            "Build payload from filesystem (rglob) with the same excludes as "
            "sign-modules, so verification matches manifests signed with "
            "--payload-from-filesystem."
        ),
    )
    parser.add_argument(
        "--allow-missing-public-key",
        action="store_true",
        help=(
            "Permit checksum verification when an optional existing signature "
            "cannot be verified because no local public key is available."
        ),
    )
    parser.add_argument(
        "--metadata-only",
        action="store_true",
        help=(
            "Only validate module-package.yaml structure (integrity.checksum format; "
            "integrity.signature required when --require-signature). Skips payload digest and "
            "cryptographic checks so PRs to dev can pass before approval-time signing updates "
            "manifests; push to main and fork PRs to main still use the full verifier in CI."
        ),
    )
    return parser.parse_args()


def _verify_manifests_for_cli(args: argparse.Namespace, public_key_pem: str, manifests: list[Path]) -> list[str]:
    failures: list[str] = []
    for manifest in manifests:
        try:
            if args.metadata_only:
                verify_manifest_integrity_shape_only(
                    manifest,
                    require_signature=args.require_signature,
                )
                _emit_line(f"OK  {manifest} (metadata-only)")
            else:
                verification_mode = verify_manifest(
                    manifest,
                    require_signature=args.require_signature,
                    public_key_pem=public_key_pem,
                    payload_from_filesystem=args.payload_from_filesystem,
                    allow_missing_public_key=args.allow_missing_public_key,
                )
                suffix = (
                    " (filesystem payload)"
                    if verification_mode == "filesystem" and not args.payload_from_filesystem
                    else ""
                )
                _emit_line(f"OK  {manifest}{suffix}")
        except ValueError as exc:
            failures.append(f"FAIL {manifest}: {exc}")
    return failures


def _version_bump_failures_for_cli(args: argparse.Namespace) -> list[str]:
    if not args.enforce_version_bump:
        return []
    base_ref = _resolve_version_check_base(args.version_check_base)
    try:
        return _verify_version_bumps(base_ref, allow_signature_rotation=not args.metadata_only)
    except ValueError as exc:
        return [f"FAIL version-check: {exc}"]


@beartype
@ensure(lambda result: result in {0, 1}, "main must return a CLI exit code")
def main() -> int:
    args = _parse_verify_cli_args()
    public_key_pem = "" if args.metadata_only else _resolve_public_key(args)
    manifests = _iter_manifests()
    if not manifests:
        _emit_line("No module-package.yaml manifests found.")
        return 0

    failures = _verify_manifests_for_cli(args, public_key_pem, manifests)
    version_failures = _version_bump_failures_for_cli(args)

    if failures or version_failures:
        if failures:
            _emit_line("\n".join(failures), error=True)
        if version_failures:
            _emit_line("\n".join(version_failures), error=True)
        return 1

    _emit_line(f"Verified {len(manifests)} module manifest(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
