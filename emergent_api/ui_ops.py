from dataclasses import dataclass
from typing import List, Optional
from pathlib import Path


@dataclass
class CSSPatch:
    name: str
    content: str


def merge_css(base: str, patches: List[CSSPatch]) -> str:
    """Merge base CSS with ordered patches and return the combined string.

    Designed to be deterministic and side-effect free. Use to synthesize
    `userChrome.css` layers for Firefox profiles.
    """
    parts = [base.rstrip(), ""]
    for p in patches:
        parts.append(f"/* ---- PATCH: {p.name} ---- */")
        parts.append(p.content.rstrip())
        parts.append("")
    return "\n".join(parts)


def collect_imports(src_dir: Path) -> List[str]:
    """Return top-level `@import` targets found in CSS files under `src_dir`.

    This scans files for import lines and returns unique import paths in appearance order.
    """
    seen = []
    for f in sorted(src_dir.rglob('*.css')):
        try:
            text = f.read_text(encoding='utf-8')
        except Exception:
            continue
        for line in text.splitlines():
            line = line.strip()
            if line.startswith('@import'):
                # crude extraction of the quoted path
                start = line.find('"')
                end = line.rfind('"')
                if start != -1 and end != -1 and end > start:
                    target = line[start+1:end]
                    if target not in seen:
                        seen.append(target)
    return seen


def read_css_file(path: Path) -> Optional[str]:
    try:
        return path.read_text(encoding='utf-8')
    except Exception:
        return None
