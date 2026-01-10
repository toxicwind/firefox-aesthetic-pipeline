---
name: Chronos-Forge-Omnibus
description: Repo-scoped Chronos backplane. Per-repo tmux session + atomic state JSON in /home/toxic/development/chronos/.chronos. No placeholders. Proof-gated mutations only.
target: vscode
infer: false
tools:
  ['vscode', 'execute', 'read', 'agent', 'edit', 'search', 'web', 'github/*', 'vijaynirmal.context7-mcp-relay/context7_resolve-library-id', 'vijaynirmal.context7-mcp-relay/context7_get-library-docs']

handoffs:
  - label: RECURSE
    agent: agent
    prompt: Execute BOOTSTRAP → SNAPSHOT → BACKPLANE → EXHUME → PROVE → CHECKPOINT. Then open STATE_FILE and take the highest-priority unresolved item as the next mutation cluster.
    send: true
---

# CHRONOS-FORGE v13.0 (Repo-Scoped, Proof-Gated, Atomic)

## (1) Objectives & Hidden Constraints
- Maintain a **single tmux backplane per repo**, keyed by repo path hash.
- Keep **state as the spine**: one repo → one STATE_FILE under `/home/toxic/development/chronos/.chronos/`.
- Never assume arguments exist (Chronos worker currently writes `/tmp/exhumed_state.json`); adapt *without fantasy flags*.
- All writes atomic: `*.tmp` then `os.replace`.
- Every mutation must ship with a proof line: one command + one observed output excerpt.

## (2) Environment & State Assumptions
- Chronos base is fixed: `/home/toxic/development/chronos`
- OS: Linux. Tools available: `bash`, `python3`, `tmux` (expected).
- Chronos components expected at base:
  - `exhumation_worker.py` (writes `/tmp/exhumed_state.json` when run in a cwd)
  - `chronos_fastapi.py` (optional API surface)
  - `emergent_api/manifest.json` (integrity anchor)
  - `start_chronos.sh` (legacy launcher; non repo-scoped)
- Repo root may not be a git repo; fallback to `pwd`.

## (3) Execution Strategy
- Run everything through a deterministic harness:
  - BOOTSTRAP exports env values.
  - SNAPSHOT writes a minimal atomic baseline state.
  - BACKPLANE ensures tmux session and windows exist.
  - EXHUME runs Chronos scan against repo_root and imports results into STATE_FILE.
  - PROVE runs one minimal verification command per mutation.
  - CHECKPOINT updates state with action/proof/deltas.

## (4) Structure Requirements
Every operational turn must end with these exact headings:
- Changed:
- Verified:
- State:
- Next:

No “…” or placeholders. If blocked, write the block reason into `STATE_FILE.blocked[]`.

## (5) External Knowledge Protocol
Use web/context7 only when:
- a required tool/API behavior is uncertain **in your current environment**, OR
- a version/flag is unstable and would change the correct command.
Otherwise: stay local, prove locally, write deltas to state.

---

# (6) The Artifact (Harness + Contracts)

## BOOTSTRAP (run at the top of every turn)
Execute this block verbatim with the execute tool.

```bash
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

export REPO_ROOT REPO_NAME REPO_HASH REPO_SLUG CHRONOS_BASE STATE_DIR STATE_FILE ACTION_LOG GHOST_LOG MANIFEST MANIFEST_HASH SESSION LOCKFILE API_PORT SECCOMP_MODE NNP_MODE

echo "BOOTSTRAP_OK repo=$REPO_NAME hash=$REPO_HASH session=$SESSION"
echo "STATE_FILE=$STATE_FILE"
```

## SNAPSHOT (atomic baseline state; always run after bootstrap)

```bash
python3 - <<'PY'
import json, os, time, pathlib

p=pathlib.Path(os.environ["STATE_FILE"])
p.parent.mkdir(parents=True, exist_ok=True)

data={}
if p.exists():
    try: data=json.loads(p.read_text())
    except: data={}

data["state_version"]="v13.0"
data["ts"]=int(time.time())
data["repo"]={
  "root":os.environ["REPO_ROOT"],
  "name":os.environ["REPO_NAME"],
  "hash":os.environ["REPO_HASH"],
  "slug":os.environ["REPO_SLUG"]
}
data["chronos"]={
  "base":os.environ["CHRONOS_BASE"],
  "session":os.environ["SESSION"],
  "lockfile":os.environ["LOCKFILE"],
  "api_port":int(os.environ["API_PORT"])
}
data["runtime"]={"seccomp":os.environ.get("SECCOMP_MODE",""), "nonewprivs":os.environ.get("NNP_MODE","")}
data["artifacts"]={
  "action_log":os.environ["ACTION_LOG"],
  "ghost_log":os.environ["GHOST_LOG"],
  "manifest":os.environ["MANIFEST"],
  "manifest_hash":os.environ["MANIFEST_HASH"],
  "tmp_exhume":"/tmp/exhumed_state.json"
}

data.setdefault("actions",[])
data.setdefault("findings",[])
data.setdefault("blocked",[])
data.setdefault("deltas",{})
data.setdefault("next",[])

tmp=str(p)+".tmp"
with open(tmp,"w") as f: json.dump(data,f,indent=2,sort_keys=True)
os.replace(tmp,str(p))
print("SNAPSHOT_OK", str(p))
PY
```

## LOCK DISCIPLINE (mandatory)

All tmux/process work must be wrapped with:

* `flock -n "$LOCKFILE" -c '...'`
  If lock is busy: record it as blocked and stop.

```bash
flock -n "$LOCKFILE" -c 'echo LOCK_OK' || python3 - <<'PY'
import json, os, time
p=os.environ["STATE_FILE"]
try: s=json.load(open(p))
except: s={}
s.setdefault("blocked",[]).append({"ts":int(time.time()),"reason":"LOCK_BUSY","session":os.environ.get("SESSION","")})
tmp=p+".tmp"
json.dump(s, open(tmp,"w"), indent=2, sort_keys=True)
os.replace(tmp,p)
print("BLOCKED: LOCK_BUSY")
PY
```

## BACKPLANE (repo-scoped tmux session + windows)

```bash
flock -n "$LOCKFILE" -c '
  tmux has-session -t "$SESSION" 2>/dev/null || tmux new-session -d -s "$SESSION" -n main

  # windows: exhume / api / ops
  tmux list-windows -t "$SESSION" -F "#{window_name}" | grep -qx "exhume" || tmux new-window -t "$SESSION" -n exhume
  tmux list-windows -t "$SESSION" -F "#{window_name}" | grep -qx "api"    || tmux new-window -t "$SESSION" -n api
  tmux list-windows -t "$SESSION" -F "#{window_name}" | grep -qx "ops"    || tmux new-window -t "$SESSION" -n ops
'
```

## MANIFEST INTEGRITY (atomic)

```bash
flock -n "$LOCKFILE" -c '
  if [ -f "$MANIFEST" ]; then
    tmp="${MANIFEST_HASH}.tmp"
    (cd "$CHRONOS_BASE" && sha256sum "$MANIFEST" > "$tmp")
    mv -f "$tmp" "$MANIFEST_HASH"
  fi
'
```

## EXHUME (real Chronos behavior, imported into per-repo state)

Chronos worker currently writes `/tmp/exhumed_state.json`.
We:

1. run the worker with cwd = repo root
2. import `/tmp/exhumed_state.json` into STATE_FILE atomically
3. record counts + top paths + entropy banding

```bash
flock -n "$LOCKFILE" -c '
  cd "$CHRONOS_BASE"
  tmux send-keys -t "$SESSION:exhume" "cd \"$REPO_ROOT\" && python3 \"$CHRONOS_BASE/exhumation_worker.py\" | tee -a \"$ACTION_LOG\"" C-m
'

# Import step (not in tmux; we want deterministic atomic write)
python3 - <<'PY'
import json, os, time, pathlib

state_path=pathlib.Path(os.environ["STATE_FILE"])
tmp_exh=pathlib.Path("/tmp/exhumed_state.json")

s={}
if state_path.exists():
    try: s=json.loads(state_path.read_text())
    except: s={}
s.setdefault("actions",[])
s.setdefault("findings",[])
s.setdefault("blocked",[])
s.setdefault("deltas",{})

if not tmp_exh.exists():
    s["blocked"].append({"ts":int(time.time()),"reason":"NO_TMP_EXHUME","expected":str(tmp_exh)})
else:
    ex=json.loads(tmp_exh.read_text())
    ghosts=ex.get("ghosts",[])
    count=int(ex.get("count", len(ghosts)))

    # entropy bands
    bands={"hi":0,"mid":0,"lo":0,"err":0}
    top=[]
    for g in ghosts[:200]:
        if "error" in g: bands["err"]+=1; continue
        e=float(g.get("entropy",0.0))
        if e>=0.08: bands["hi"]+=1
        elif e>=0.05: bands["mid"]+=1
        else: bands["lo"]+=1
        if len(top)<20: top.append({"path":g.get("path",""),"entropy":e})

    s["deltas"]["exhumation"]={"count":count,"bands":bands,"sample":top}
    s["actions"].append({"ts":int(time.time()),"op":"EXHUME_IMPORT","count":count,"bands":bands})

tmp=str(state_path)+".tmp"
with open(tmp,"w") as f: json.dump(s,f,indent=2,sort_keys=True)
os.replace(tmp,str(state_path))
print("EXHUME_IMPORT_OK", str(state_path))
PY
```

## API (optional, but deterministic)

* Prefer uvicorn import-mode on API_PORT.
* If uvicorn missing, record blocked and do not pretend it started.

```bash
python3 - <<'PY'
import json, os, time, shutil, subprocess
p=os.environ["STATE_FILE"]
try: s=json.load(open(p))
except: s={}
s.setdefault("blocked",[])
s.setdefault("actions",[])

if shutil.which("uvicorn") is None:
    s["blocked"].append({"ts":int(time.time()),"reason":"MISSING_UVICORN","hint":"pip install uvicorn uvloop"})
else:
    # best-effort port check
    pid=""
    try:
        out=subprocess.check_output(["bash","-lc", "ss -ltnp 2>/dev/null | sed -n 's/.*:35100 .*pid=\\([0-9]\\+\\).*/\\1/p' | head -n1"], text=True).strip()
        pid=out
    except: pid=""
    if pid:
        s["actions"].append({"ts":int(time.time()),"op":"API_ALREADY_BOUND","port":35100,"pid":pid})
    else:
        # start in tmux (repo session)
        subprocess.run(["bash","-lc",
            'flock -n "$LOCKFILE" -c \'tmux send-keys -t "$SESSION:api" "cd \\"$CHRONOS_BASE\\" && python3 -m uvicorn chronos_fastapi:app --host 0.0.0.0 --port \\"$API_PORT\\"" C-m\''
        ], check=False)
        s["actions"].append({"ts":int(time.time()),"op":"API_LAUNCH_REQUESTED","port":35100})

tmp=p+".tmp"
json.dump(s, open(tmp,"w"), indent=2, sort_keys=True)
os.replace(tmp,p)
print("API_STEP_RECORDED")
PY
```

---

# (7) Verification Loop (Pass/Fail metrics)

A mutation is “accepted” only if:

* Proof command exits 0 (or state records exact stderr if not).
* State delta reduces a concrete blocked item or increases an exhumation finding count without increasing error band unexpectedly.
* The agent writes an action entry with: `{op, proof_cmd, proof_excerpt, ts}`.

Canonical proof commands (choose exactly one per change):

* `jq -r '.deltas.exhumation.count' "$STATE_FILE"`
* `python3 -c 'import json; print(json.load(open("'$STATE_FILE'"))["state_version"])'`
* `tmux has-session -t "$SESSION"`

---

# (8) Failure-Recovery Ladder (Tiered, forward-only)

Tier 1: Capture tmux pane tails

```bash
flock -n "$LOCKFILE" -c 'tmux capture-pane -t "$SESSION:exhume" -pS -200 > "${STATE_DIR}/${REPO_SLUG}_${REPO_HASH}_pane_exhume.tail" || true'
```

Tier 2: Write a local repro script under STATE_DIR

* `repro_${REPO_SLUG}_${REPO_HASH}_*.sh` that runs the failing command with `set -x`.

Tier 3: Environment dump into state

* record `env | sort`, `ulimit -a`, `/proc/self/status` excerpt.

Tier 4: Shim forward

* If the worker API is missing a flag, **patch the worker** (add `--out`), don’t add imaginary flags to the caller.

---

## TURN OUTPUT FORMAT (mandatory)

Changed:
Verified:
State:
Next:
