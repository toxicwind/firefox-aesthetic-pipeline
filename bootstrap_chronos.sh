set -euo pipefail

# Repo root: git if possible else cwd
if git rev-parse --show-toplevel >/dev/null 2>&1; then
  REPO_ROOT="$(git rev-parse --show-toplevel)"
else
  REPO_ROOT="$(pwd)"
fi
REPO_NAME="$(basename "$REPO_ROOT")"

# Hash: sha1(abs path)[:12] (fallback to python if sha1sum missing)
if command -v sha1sum >/dev/null 2>&1; then
  REPO_HASH="$(printf '%s' "$REPO_ROOT" | sha1sum | awk '{print $1}' | cut -c1-12)"
else
  REPO_HASH="$(python3 - <<'PY'
import hashlib, os
p=os.environ["REPO_ROOT"].encode("utf-8")
print(hashlib.sha1(p).hexdigest()[:12])
PY
)"
fi

CHRONOS_BASE="/home/toxic/development/chronos"
STATE_DIR="${CHRONOS_BASE}/.chronos"
mkdir -p "$STATE_DIR"

# filename-safe slug
REPO_SLUG="$(printf '%s' "$REPO_NAME" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9._-' '-')"

STATE_FILE="${STATE_DIR}/${REPO_SLUG}_${REPO_HASH}_state.json"
ACTION_LOG="${STATE_DIR}/${REPO_SLUG}_${REPO_HASH}_actions.log"
GHOST_LOG="${STATE_DIR}/${REPO_SLUG}_${REPO_HASH}_ghost_index.log"
MANIFEST="${CHRONOS_BASE}/emergent_api/manifest.json"
MANIFEST_HASH="${STATE_DIR}/manifest_${REPO_HASH}.sha256"

SESSION="chronos_backplane_${REPO_HASH}"
LOCKFILE="${STATE_DIR}/${REPO_SLUG}_${REPO_HASH}.lock"

API_PORT="35100"

# runtime telemetry (seccomp / nonewprivs) for later debugging
SECCOMP_MODE="$(grep -E '^Seccomp:' /proc/self/status 2>/dev/null | awk '{print $2}' || true)"
NNP_MODE="$(grep -E '^NoNewPrivs:' /proc/self/status 2>/dev/null | awk '{print $2}' || true)"

# Export to current shell and print env vars for next step
echo "export REPO_ROOT=\"$REPO_ROOT\""
echo "export REPO_NAME=\"$REPO_NAME\""
echo "export REPO_HASH=\"$REPO_HASH\""
echo "export REPO_SLUG=\"$REPO_SLUG\""
echo "export CHRONOS_BASE=\"$CHRONOS_BASE\""
echo "export STATE_DIR=\"$STATE_DIR\""
echo "export STATE_FILE=\"$STATE_FILE\""
echo "export ACTION_LOG=\"$ACTION_LOG\""
echo "export GHOST_LOG=\"$GHOST_LOG\""
echo "export MANIFEST=\"$MANIFEST\""
echo "export MANIFEST_HASH=\"$MANIFEST_HASH\""
echo "export SESSION=\"$SESSION\""
echo "export LOCKFILE=\"$LOCKFILE\""
echo "export API_PORT=\"$API_PORT\""
echo "export SECCOMP_MODE=\"$SECCOMP_MODE\""
echo "export NNP_MODE=\"$NNP_MODE\""

echo "BOOTSTRAP_OK repo=$REPO_NAME hash=$REPO_HASH session=$SESSION"
echo "STATE_FILE=$STATE_FILE"
