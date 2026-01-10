from dataclasses import dataclass
from typing import List


@dataclass
class CSSPatch:
    name: str
    content: str


def merge_css(base: str, patches: List[CSSPatch]) -> str:
    """Return a merged CSS string: base followed by patches in order.

    This is a safe, deterministic helper used to synthesize userChrome layers.
    """
    parts = [base.rstrip(), ""]
    for p in patches:
        parts.append(f"/* ---- PATCH: {p.name} ---- */")
        parts.append(p.content.rstrip())
        parts.append("")
    return "\n".join(parts)
