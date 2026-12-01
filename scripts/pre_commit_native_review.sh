#!/usr/bin/env bash
# Run the pinned independent reviewer in a local Linux image during pre-commit.
set -euo pipefail

requested_image=${1:-${SPECFACT_CODE_REVIEW_NATIVE_IMAGE:-}}
image=$(git config --local --get specfact.nativeReviewImage || true)
if [[ ! "$image" =~ ^sha256:[0-9a-f]{64}$ ]]; then
  echo "Native pre-commit review requires a provisioned local image ID (sha256:...); register the review image in local Git configuration." >&2
  exit 1
fi
if [[ -n "$requested_image" && "$requested_image" != "$image" ]]; then
  echo "Native pre-commit image override differs from local Git registration." >&2
  exit 1
fi

repo=$(git rev-parse --show-toplevel)
parent=$(git rev-parse HEAD)
base=$(git merge-base "$parent" refs/remotes/origin/dev)
staged_tree=$(git write-tree)
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT

scratch_git() (
  unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_COMMON_DIR GIT_DIR GIT_INDEX_FILE GIT_OBJECT_DIRECTORY GIT_PREFIX GIT_WORK_TREE
  unset GIT_CONFIG_COUNT GIT_CONFIG_PARAMETERS
  export GIT_CONFIG_GLOBAL=/dev/null
  git "$@"
)

# Keep the review controller outside the candidate and transport only the review history.
git show "$base:scripts/native_pr_review.py" > "$scratch/native_pr_review.py"
scratch_git clone --quiet --shared --no-checkout "$repo" "$scratch/seed"
scratch_git -C "$scratch/seed" checkout --quiet --detach "$parent"
git diff --cached --binary "$parent" | scratch_git -C "$scratch/seed" apply --index
test "$(scratch_git -C "$scratch/seed" write-tree)" = "$staged_tree"
snapshot=$(printf '%s\n' 'Temporary staged review subject' |
  scratch_git -C "$scratch/seed" -c user.name='SpecFact Review' -c user.email='review@example.invalid' \
    -c commit.gpgsign=false commit-tree "$staged_tree" -p "$parent")
scratch_git -C "$scratch/seed" branch review "$snapshot"
scratch_git clone --quiet --single-branch --no-tags --no-local --no-checkout --branch review "$scratch/seed" "$scratch/subject"
scratch_git -C "$scratch/subject" checkout --quiet --detach "$snapshot"
scratch_git -C "$scratch/subject" reset --soft "$base"
rm -rf -- "$scratch/seed"
mkdir "$scratch/output"

# The runner gets this disposable directory only. Host HOME, agent sockets, and
# the source worktree are outside the container.
result=0
docker run --rm --pull never --platform linux/amd64 --read-only --cap-drop ALL --network none \
  --security-opt no-new-privileges --tmpfs /tmp:rw,exec,nosuid,nodev \
  --env HTTP_PROXY= --env http_proxy= --env HTTPS_PROXY= --env https_proxy= \
  --env FTP_PROXY= --env ftp_proxy= --env ALL_PROXY= --env all_proxy= --env NO_PROXY= --env no_proxy= \
  --user "$(id -u):$(id -g)" \
  --mount "type=bind,source=$scratch/subject,target=/review/subject" \
  --mount "type=bind,source=$scratch/output,target=/review/output" \
  --mount "type=bind,source=$scratch/native_pr_review.py,target=/review/native_pr_review.py,readonly" \
  --workdir /tmp --entrypoint /bin/bash "$image" --noprofile --norc -c '
    set -euo pipefail
    unset HTTP_PROXY http_proxy HTTPS_PROXY https_proxy FTP_PROXY ftp_proxy ALL_PROXY all_proxy NO_PROXY no_proxy
    export HOME=/tmp/review-home USER=review PYTHONDONTWRITEBYTECODE=1
    export PIP_NO_INDEX=1 PIP_FIND_LINKS=/opt/review-wheels PIP_DISABLE_PIP_VERSION_CHECK=1
    export SEMGREP_SEND_METRICS=off SEMGREP_ENABLE_VERSION_CHECK=0
    export SPECFACT_ALLOW_UNSIGNED=0 SPECFACT_MODULES_BRANCH=main
    export NATIVE_REVIEW_HEAD=$1 NATIVE_REVIEW_BASE=$2
    export SPECFACT_HATCH_PROJECT_PYTHON=/opt/review-python/cpython-3.11.15-linux-x86_64-gnu/bin/python3.11
    export PATH="/opt/review-tools/bin:/opt/customer/bin:${SPECFACT_HATCH_PROJECT_PYTHON%/*}:/usr/local/bin:/usr/bin:/bin"
    export SPECFACT_HATCH_EXECUTABLE=/opt/customer/bin/hatch
    export SPECFACT_HATCH_PROOF_WORKSPACE=/tmp/hatch-proof
    mkdir -p "$HOME/.specfact"
    ln -s /opt/review-modules "$HOME/.specfact/modules"
    /opt/customer/bin/python -I -B - <<'"'"'PY'"'"'
from pathlib import Path
import yaml
from specfact_cli.models.module_package import ModulePackageMetadata
from specfact_cli.registry.module_installer import verify_module_artifact

root = Path.home() / ".specfact/modules/specfact-code-review"
meta = ModulePackageMetadata.model_validate(yaml.safe_load((root / "module-package.yaml").read_bytes()))
if meta.name != "nold-ai/specfact-code-review" or meta.version != "0.51.2":
    raise SystemExit("The image must provide the official reviewer at version 0.51.2.")
if not verify_module_artifact(root, meta, require_integrity=True, require_signature=True):
    raise SystemExit("Independent reviewer signature verification failed.")
PY
    ln -s /opt/customer /review/subject/.venv
    paths=$(find /review/subject/packages -mindepth 2 -maxdepth 2 -type d -name src -print | sort | paste -sd : -)
    export PYTHONPATH="/review/subject/src:$paths:/review/subject"
    /opt/customer/bin/python -I -B /review/native_pr_review.py --subject /review/subject \
      --project-python /opt/customer/bin/python --output /review/output
  ' review "$snapshot" "$base" || result=$?

test "$(git write-tree)" = "$staged_tree"
python3 -I scripts/pre_commit_native_receipt.py "$scratch/output" "$snapshot" "$base" "$result"
