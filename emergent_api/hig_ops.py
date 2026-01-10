"""Helpers to fetch and summarize Human Interface Guidelines resources.

These helpers are lightweight fetchers that prefer stdlib to avoid new deps.
"""
from __future__ import annotations

from typing import Optional

import urllib.request
import urllib.error


def fetch_apple_hig(url: str = "https://developer.apple.com/design/human-interface-guidelines/") -> Optional[str]:
    """Fetch a short snippet (first 32KB) of Apple HIG HTML for local inspection.

    Returns None on failure.
    """
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            data = r.read(32 * 1024)
            # return decoded text if possible
            return data.decode(errors="replace")
    except (urllib.error.URLError, ValueError):
        return None


def generate_hig_css_snippet(accent: str = "#007aff") -> str:
    """Generate a small CSS snippet aligned to Apple HIG aesthetics.

    This function synthesizes a compact, safe patch that reduces blur,
    flattens shadows, sets a subtle white background and an Apple-like
    accent color, and applies modest corner radii consistent with HIG.
    """
    css = f"""
/* Apple HIG derived patch */
:root {{
  --hig-accent: {accent};
}}
#navigator-toolbox, #titlebar {{
  backdrop-filter: none !important;
  background-color: rgba(255,255,255,0.98) !important;
  border-bottom: 1px solid rgba(0,0,0,0.06) !important;
}}
.tab-background, .tab-background[selected] {{
  border-radius: 6px !important;
  box-shadow: none !important;
  background-clip: padding-box !important;
}}
.toolbarbutton-1:hover {{
  background-color: rgba(0,122,255,0.04) !important;
  border-radius: 8px !important;
}}
.tabbrowser-tab {{
  padding: 4px 10px !important;
  height: 36px !important;
}}
"""
    return css


def generate_hig_css_snippet(accent: str = "#007aff") -> str:
    """Generate a small CSS snippet aligned to Apple HIG aesthetics.

    This function synthesizes a compact, safe patch that reduces blur,
    flattens shadows, sets a subtle white background and an Apple-like
    accent color, and applies modest corner radii consistent with HIG.
    """
    css = f"""
/* Apple HIG derived patch */
:root {{
  --hig-accent: {accent};
}}
#navigator-toolbox, #titlebar {{
  backdrop-filter: none !important;
  background-color: rgba(255,255,255,0.98) !important;
  border-bottom: 1px solid rgba(0,0,0,0.06) !important;
}}
.tab-background, .tab-background[selected] {{
  border-radius: 6px !important;
  box-shadow: none !important;
  background-clip: padding-box !important;
}}
.toolbarbutton-1:hover {{
  background-color: rgba(0,122,255,0.04) !important;
  border-radius: 8px !important;
}}
.tabbrowser-tab {{
  padding: 4px 10px !important;
  height: 36px !important;
}}
"""
    return css
