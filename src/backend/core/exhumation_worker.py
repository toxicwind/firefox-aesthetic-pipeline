#!/usr/bin/env python3
"""A safe, workspace-limited exhumation worker.
Writes /tmp/exhumed_state.json with a short list of high-entropy files found under the working dir.
"""
import json
import os
import sys
from pathlib import Path

def scan(root: Path, max_depth: int = 5, patterns=('.py', '.js', '.sh', '.md', '.c', '.h')):
    found = []
    root = root.resolve()
    for dirpath, dirs, files in os.walk(root):
        if Path(dirpath).resolve().relative_to(root).parts and len(Path(dirpath).resolve().relative_to(root).parts) > max_depth:
            dirs[:] = []
            continue
        for f in files:
            if f.endswith(patterns) or 'emergent_api' in f or 'whitesur' in f:
                p = Path(dirpath) / f
                try:
                    with open(p, 'r', errors='ignore') as fh:
                        h = fh.read(1024)
                    score = len(set(h)) / (len(h) + 1)
                    if score > 0.03:
                        found.append({'path': str(p), 'entropy': round(score, 4), 'head': h[:200]})
                except Exception as e:
                    found.append({'path': str(p), 'error': str(e)})
    return found

if __name__ == '__main__':
    cwd = Path(os.getcwd())
    exhumed = scan(cwd, max_depth=6)
    out = {'status': 'ACTIVE', 'count': len(exhumed), 'ghosts': exhumed[:200]}
    with open('/tmp/exhumed_state.json', 'w') as f:
        json.dump(out, f)
    print(f'EXHUMATION_COMPLETE: {len(exhumed)} clusters found.')
    sys.exit(0)
