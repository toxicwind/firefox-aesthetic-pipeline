from __future__ import annotations
import subprocess
import json
from pathlib import Path
from typing import Optional

class GitManager:
    """Automate git commits for Chronos cycles"""

    @staticmethod
    def commit_cycle(state_path: Path) -> Optional[str]:
        """Commit all changes with a message derived from state.json"""
        if not state_path.exists():
            return "ERROR: state.json missing"
            
        try:
            with open(state_path, "r") as f:
                state = json.load(f)
            
            cycle = state.get("cycle", 0) - 1
            last_action = state.get("actions", [])[-1]
            cluster_id = last_action.get("cluster_id", "unknown")
            
            msg = f"chronos cycle {cycle}: {cluster_id}"
            
            # 1. Find repo root
            try:
                repo_root = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], cwd=state_path.parent).decode().strip()
            except Exception:
                repo_root = str(Path(__file__).parent.parent)

            # 2. Add all
            subprocess.check_call(["git", "add", "."], cwd=repo_root)
            
            # 3. Commit
            subprocess.check_call(["git", "commit", "-m", msg], cwd=repo_root)
            
            # 3. Tag (optional, catch error if exists)
            try:
                subprocess.run(["git", "tag", f"cycle_{cycle}"], cwd=str(repo_root), capture_output=True)
            except Exception:
                pass
                
            return f"✓ Committed cycle {cycle}: {msg}"
        except subprocess.CalledProcessError as e:
            return f"ERROR: Git command failed: {e.output if hasattr(e, 'output') else str(e)}"
        except Exception as e:
            return f"ERROR: {str(e)}"
