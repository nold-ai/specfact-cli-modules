FROM docker.io/library/python:3.12.13-bookworm@sha256:59a32f2866470624edbdde0e3e504bbbf46222fed2d4c2392bef3894e1b6334d

ARG DEV_REV
LABEL org.opencontainers.image.source="https://github.com/nold-ai/specfact-cli-modules" \
      org.opencontainers.image.revision="$DEV_REV"
ENV UV_PYTHON_INSTALL_DIR=/opt/review-python
WORKDIR /opt/review-build
COPY pyproject.toml native-pr-review.yml analyzer-lock.json crosshair.patch hatch-bootstrap.toml ./

RUN python -m venv /opt/customer && /opt/customer/bin/pip install --no-cache-dir packaging==26.2
RUN /opt/customer/bin/python - <<'PY'
import json
from pathlib import Path
import re
import tomllib

from packaging.requirements import Requirement

root = Path.cwd()
repo = tomllib.loads((root / "pyproject.toml").read_text())
lock = json.loads((root / "analyzer-lock.json").read_text())
env = next(item for item in lock["environments"] if item["python_abi"] == "cp312" and item["os"] == "linux")
wheelhouse = env["wheelhouse"]
direct = {
    item["normalized_name"]: item["specifier"]
    for item in wheelhouse["direct_requirements"]
}
pins = ["ruff" + direct["ruff"], "hatch==1.18.1", "typer==0.27.0", "uv==0.12.15"]
dependencies = repo["tool"]["hatch"]["envs"]["default"]["dependencies"]
pins.extend(item for item in dependencies if Requirement(item).name not in {"ruff", "semgrep"})
(root / "controller-requirements.txt").write_text("\n".join(pins) + "\n")
(root / "controller-constraints.txt").write_text("\n".join(key + value for key, value in direct.items()) + "\n")
(root / "semgrep-constraints.txt").write_text("\n".join(
    item["normalized_name"] + "==" + item["version"] for item in wheelhouse["wheels"]
) + "\n")
(root / "semgrep-requirement.txt").write_text("semgrep" + direct["semgrep"] + "\n")
fixture = tomllib.loads((root / "hatch-bootstrap.toml").read_text())
(root / "hatch-fixture-requirements.txt").write_text("\n".join(fixture["envs"]["review"]["dependencies"]) + "\n")
workflow = (root / "native-pr-review.yml").read_text()
sources = (
    "crosshair/core.py",
    "crosshair/dynamic_typing.py",
    "crosshair/main.py",
    "crosshair/libimpl/builtinslib.py",
)
for phase, output in (("ORIGINAL", "crosshair-before.txt"), ("PATCHED", "crosshair-after.txt")):
    blocks = re.findall(rf"<<'{phase}'\n(.*?)^[ \t]*{phase}[ \t]*$", workflow, re.M | re.S)
    if len(blocks) != 1:
        raise SystemExit(f"Protected workflow must contain one CrossHair {phase} hash block.")
    hashes = [line.strip() for line in blocks[0].splitlines()]
    if len(hashes) != len(sources) or any(
        not re.fullmatch(rf"[a-f0-9]{{64}}  {re.escape(source)}", row)
        for row, source in zip(hashes, sources, strict=True)
    ):
        raise SystemExit(f"Protected workflow must pin each of the four CrossHair files in {phase} order.")
    (root / output).write_text("\n".join(hashes) + "\n")
PY

RUN /opt/customer/bin/pip install --no-cache-dir -r controller-requirements.txt -c controller-constraints.txt && \
    python -m venv /opt/review-semgrep && \
    /opt/review-semgrep/bin/pip install --no-cache-dir -r semgrep-requirement.txt -c semgrep-constraints.txt && \
    /opt/customer/bin/uv python install 3.11.15 && \
    mkdir -p /opt/review-tools/bin && \
    ln -s /opt/review-semgrep/bin/semgrep /opt/review-tools/bin/semgrep && \
    ln -s /opt/review-semgrep/bin/pysemgrep /opt/review-tools/bin/pysemgrep

RUN /opt/customer/bin/uv venv --seed --python 3.11.15 /tmp/review-wheel-builder && \
    /tmp/review-wheel-builder/bin/python -m pip download --only-binary=:all: \
      --dest /opt/review-wheels -r hatch-fixture-requirements.txt && \
    rm -rf /tmp/review-wheel-builder

RUN cd /opt/customer/lib/python3.12/site-packages && \
    sha256sum -c /opt/review-build/crosshair-before.txt && \
    git apply /opt/review-build/crosshair.patch && \
    sha256sum -c /opt/review-build/crosshair-after.txt
RUN mkdir -m 700 /tmp/review-install && \
    env -i HOME=/tmp/review-install PATH=/opt/customer/bin:/usr/bin:/bin \
      SPECFACT_ALLOW_UNSIGNED=0 \
      SPECFACT_REGISTRY_INDEX_URL=https://raw.githubusercontent.com/nold-ai/specfact-cli-modules/d34d407b7a42d9c8ee07ee2cdfaaf7991e6da83e/registry/index.json \
      /opt/customer/bin/python -I -m specfact_cli.cli module install \
      nold-ai/specfact-code-review --scope user --version 0.51.2 --source marketplace && \
    mv /tmp/review-install/.specfact/modules /opt/review-modules && \
    rm -rf /tmp/review-install
