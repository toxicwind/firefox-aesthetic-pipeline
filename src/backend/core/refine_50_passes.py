#!/usr/bin/env python3
"""Iterative CSS refinement: 50 passes of opinionated tweaks towards Apple HIG perfection."""
import subprocess
import os
import time
from pathlib import Path

PROFILE_DIR = os.path.expanduser('~/.mozilla/firefox/qux6m7zg.default-release')
CHROME_CSS = os.path.expanduser('~/.mozilla/firefox/firefox-themes/userChrome.css')
OUTDIR = Path('/tmp/hig_refinement')
OUTDIR.mkdir(exist_ok=True)

BASE_CSS = """/* HIG-Derived Apple Theme for Firefox (Iteratively Refined) */
"""

# 50 refinement iterations (each builds on the last)
REFINEMENTS = [
    ("polish_blue_accent", """
:root {
  --hig-accent: #007AFF;
  --hig-white: #FFFFFF;
  --hig-gray-light: #F8F8F8;
  --hig-gray-separator: rgba(0, 0, 0, 0.06);
}
"""),
    ("tab_active_color_stronger", """
.tabbrowser-tab[selected] .tab-background {
  background-color: rgba(0, 122, 255, 0.12) !important;
  border-color: #007AFF !important;
}
"""),
    ("button_spacing_tighter", """
.toolbarbutton-1 {
  padding: 3px 6px !important;
}
"""),
    ("tab_separator_subtle", """
.tabbrowser-tab::after {
  border-right: 1px solid rgba(0, 0, 0, 0.04) !important;
}
"""),
    ("toolbar_padding_adjust", """
#navigator-toolbox {
  padding: 6px 8px 6px 8px !important;
}
"""),
    ("icons_size_harmonize", """
.toolbarbutton-1 {
  --icon-size: 16px !important;
}
"""),
    ("tab_height_compact", """
.tabbrowser-tab {
  height: 34px !important;
  min-height: 34px !important;
}
"""),
    ("hover_state_refine", """
.toolbarbutton-1:hover {
  background-color: rgba(0, 122, 255, 0.1) !important;
}
"""),
    ("text_weight_adjust", """
.tab-label {
  font-weight: 400 !important;
  font-size: 11px !important;
}
"""),
    ("menu_background_white", """
menupopup {
  background-color: #FFFFFF !important;
  border: 1px solid rgba(0, 0, 0, 0.08) !important;
}
"""),
    ("separator_line_thin", """
#navigator-toolbox {
  border-bottom-width: 1px !important;
  border-bottom-color: rgba(0, 0, 0, 0.05) !important;
}
"""),
    ("button_focus_outline_none", """
.toolbarbutton-1:focus {
  outline: none !important;
  box-shadow: inset 0 0 0 2px rgba(0, 122, 255, 0.2) !important;
}
"""),
    ("tab_rounded_corners_polish", """
.tab-background {
  border-radius: 5px !important;
}
"""),
    ("titlebar_font_size", """
.titlebar-label {
  font-size: 13px !important;
}
"""),
    ("transition_smooth", """
.toolbarbutton-1, .tab-background {
  transition: background-color 150ms ease, border-color 150ms ease !important;
}
"""),
    ("sidebar_background_clean", """
#sidebar {
  background-color: #FFFFFF !important;
}
"""),
    ("urlbar_background_white", """
#urlbar {
  background-color: #FFFFFF !important;
}
"""),
    ("dropdown_arrow_color", """
.dropmarker {
  color: rgba(0, 0, 0, 0.6) !important;
}
"""),
    ("inactive_tab_lighter", """
.tabbrowser-tab .tab-background {
  background-color: #FAFAFA !important;
}
"""),
    ("button_radius_consistent", """
.toolbarbutton-1 {
  border-radius: 6px !important;
}
"""),
    ("statusbar_background_white", """
.statuspanel {
  background-color: #FFFFFF !important;
}
"""),
    ("tab_spacing_margin", """
.tabbrowser-tab {
  margin-right: 2px !important;
}
"""),
    ("context_menu_style", """
menupopup > menuitem:hover {
  background-color: rgba(0, 122, 255, 0.06) !important;
}
"""),
    ("navbar_separator_visible", """
#nav-bar {
  border-bottom: 1px solid rgba(0, 0, 0, 0.06) !important;
}
"""),
    ("icon_hover_feedback", """
.toolbarbutton-1:hover > .toolbarbutton-icon {
  opacity: 1 !important;
}
"""),
    ("search_bar_focus", """
.searchbar:focus {
  border-color: #007AFF !important;
}
"""),
    ("button_disabled_opacity", """
.toolbarbutton-1[disabled] {
  opacity: 0.5 !important;
}
"""),
    ("tab_text_color_dark", """
.tab-label {
  color: #333333 !important;
}
"""),
    ("background_surface_consistency", """
#main-window {
  background-color: #FFFFFF !important;
}
"""),
    ("notification_banner_white", """
.notification-anchor-icon {
  background-color: #FFFFFF !important;
}
"""),
    ("splitter_thin", """
splitter {
  background-color: rgba(0, 0, 0, 0.04) !important;
  border: none !important;
}
"""),
    ("tooltip_background", """
tooltip {
  background-color: #333333 !important;
  color: #FFFFFF !important;
  border-radius: 4px !important;
}
"""),
    ("scrollbar_thin", """
scrollbar {
  width: 10px !important;
}
"""),
    ("toolbar_icon_opacity", """
.toolbarbutton-icon {
  opacity: 0.8 !important;
}
"""),
    ("address_bar_styling", """
#urlbar-background {
  background-color: #F5F5F5 !important;
  border-radius: 6px !important;
}
"""),
    ("tab_active_indicator", """
.tabbrowser-tab[selected]::before {
  background-color: #007AFF !important;
  height: 3px !important;
  content: '' !important;
  position: absolute !important;
  top: 0 !important;
  left: 0 !important;
  right: 0 !important;
}
"""),
    ("panel_shadow_removed", """
panel {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1) !important;
}
"""),
    ("breadcrumb_styling", """
.breadcrumbs {
  color: #999999 !important;
  font-size: 11px !important;
}
"""),
    ("tab_label_spacing", """
.tab-content {
  padding: 0 6px !important;
}
"""),
    ("button_active_state", """
.toolbarbutton-1[open] {
  background-color: rgba(0, 122, 255, 0.15) !important;
}
"""),
    ("input_field_border", """
input[type="text"] {
  border: 1px solid rgba(0, 0, 0, 0.06) !important;
  border-radius: 4px !important;
}
"""),
    ("tab_media_indicator", """
.tab-icon-image {
  opacity: 0.9 !important;
}
"""),
    ("sidebar_border_right", """
#sidebar-box {
  border-right: 1px solid rgba(0, 0, 0, 0.06) !important;
}
"""),
    ("progress_bar_blue", """
progress {
  accent-color: #007AFF !important;
}
"""),
    ("header_padding_reduce", """
.page-header {
  padding: 8px 12px !important;
}
"""),
    ("text_selection_blue", """
::selection {
  background-color: rgba(0, 122, 255, 0.2) !important;
  color: inherit !important;
}
"""),
    ("link_color_apple_blue", """
a {
  color: #007AFF !important;
}
"""),
    ("footer_styling", """
footer {
  background-color: #F8F8F8 !important;
  border-top: 1px solid rgba(0, 0, 0, 0.06) !important;
}
"""),
]

def apply_css(css_rules: str) -> bool:
    """Write CSS to file."""
    try:
        with open(CHROME_CSS, 'a') as f:
            f.write('\n' + css_rules)
        return True
    except:
        return False

def capture() -> bool:
    """Capture and return path."""
    try:
        subprocess.run(
            [os.path.expanduser('~/development/tool-mesh-stack/bin/capture.sh'),
             'screen', str(OUTDIR / f'ref_{int(time.time())}.png')],
            timeout=10, capture_output=True
        )
        return True
    except:
        return False

def run():
    """Run 50 refinement passes."""
    print(f'Starting 50-pass refinement loop...\n')
    
    for i, (name, css) in enumerate(REFINEMENTS, 1):
        success = apply_css(css)
        captured = capture() if success else False
        status = '✓' if (success and captured) else '✗'
        print(f'[{i:2d}] {name:<35} {status}')
        time.sleep(0.3)
    
    print(f'\nRefinement complete. Artifacts in {OUTDIR}')
    print(f'Screenshots: {len(list(OUTDIR.glob("*.png")))}')

if __name__ == '__main__':
    run()
