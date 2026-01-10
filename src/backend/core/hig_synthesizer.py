#!/usr/bin/env python3
"""HIG-Inspired CSS Synthesis & Mutation Engine.

High-confidence, opinionated CSS generation based on Apple HIG principles:
- Hierarchy: clear visual elevation
- Harmony: cohesive spacing & radii
- Consistency: predictable, minimal design

This module synthesizes CSS patches autonomously for Firefox WhiteSur theme.
"""
import json
from typing import List, Dict
from dataclasses import dataclass

@dataclass
class CSSPatch:
    name: str
    css: str
    confidence: float  # 0.0-1.0

class HIGSynthesizer:
    """Autonomous HIG CSS patch generator."""
    
    # Apple HIG color palette (inferred from best practices)
    COLORS = {
        'white': '#FFFFFF',
        'light_gray': '#F5F5F5',
        'medium_gray': '#E8E8E8',
        'dark_gray': '#333333',
        'accent_blue': '#007AFF',
        'accent_blue_light': 'rgba(0, 122, 255, 0.08)',
        'separator': 'rgba(0, 0, 0, 0.06)',
    }
    
    # Spacing scale (8px base)
    SPACING = {
        'xs': '4px',
        'sm': '8px',
        'md': '12px',
        'lg': '16px',
        'xl': '24px',
    }
    
    # Radii (rounded corners)
    RADIUS = {
        'sm': '4px',
        'md': '6px',
        'lg': '8px',
        'xl': '12px',
    }
    
    def __init__(self):
        self.patches: List[CSSPatch] = []
    
    def synthesize_all(self) -> List[CSSPatch]:
        """Generate a curated set of HIG-aligned patches in priority order."""
        patches = [
            self._patch_toolbar_flatten(),
            self._patch_tab_simplify(),
            self._patch_accent_subtle(),
            self._patch_spacing_harmony(),
            self._patch_shadows_none(),
            self._patch_corners_rounded(),
            self._patch_titlebar_minimal(),
            self._patch_button_hover_state(),
            self._patch_border_separators(),
        ]
        return [p for p in patches if p]
    
    def _patch_toolbar_flatten(self) -> CSSPatch:
        """Remove blur/translucency from toolbar, use clean white background."""
        css = f"""
/* 1. Flatten Toolbar (Hierarchy: elevate toolbar as primary control) */
#navigator-toolbox, #titlebar {{
  backdrop-filter: none !important;
  background-color: {self.COLORS['white']} !important;
  border-bottom: 1px solid {self.COLORS['separator']} !important;
  padding: {self.SPACING['xs']} {self.SPACING['sm']} !important;
}}
"""
        return CSSPatch('toolbar_flatten', css, 0.95)
    
    def _patch_tab_simplify(self) -> CSSPatch:
        """Simplify tab design: no shadows, minimal radius, clean separator."""
        css = f"""
/* 2. Simplify Tabs (Hierarchy: tabs as secondary controls) */
.tab-background, .tab-background[selected] {{
  border-radius: {self.RADIUS['md']} !important;
  box-shadow: none !important;
  background-clip: padding-box !important;
  border: 1px solid {self.COLORS['separator']} !important;
}}
.tabbrowser-tab[selected] .tab-background {{
  background-color: {self.COLORS['accent_blue_light']} !important;
  border-color: {self.COLORS['accent_blue']} !important;
}}
.tabbrowser-tab {{
  padding: {self.SPACING['xs']} {self.SPACING['md']} !important;
  height: 36px !important;
  min-height: 36px !important;
}}
"""
        return CSSPatch('tab_simplify', css, 0.93)
    
    def _patch_accent_subtle(self) -> CSSPatch:
        """Apply subtle accent color on hover/active states."""
        css = f"""
/* 3. Subtle Accent (Consistency: predictable Apple blue) */
:root {{
  --hig-accent: {self.COLORS['accent_blue']} !important;
}}
.toolbarbutton-1:hover {{
  background-color: {self.COLORS['accent_blue_light']} !important;
  border-radius: {self.RADIUS['lg']} !important;
}}
"""
        return CSSPatch('accent_subtle', css, 0.92)
    
    def _patch_spacing_harmony(self) -> CSSPatch:
        """Consistent spacing throughout (Harmony: predictable layout)."""
        css = f"""
/* 4. Spacing Harmony */
#TabsToolbar, .toolbar {{
  padding: {self.SPACING['xs']} {self.SPACING['sm']} !important;
  gap: {self.SPACING['xs']} !important;
}}
.toolbarbutton-1 {{
  padding: {self.SPACING['xs']} !important;
}}
"""
        return CSSPatch('spacing_harmony', css, 0.88)
    
    def _patch_shadows_none(self) -> CSSPatch:
        """Remove all shadows (flat, clean design)."""
        css = f"""
/* 5. Remove Shadows (Flat Design) */
* {{
  box-shadow: none !important;
  text-shadow: none !important;
}}
"""
        return CSSPatch('shadows_none', css, 0.90)
    
    def _patch_corners_rounded(self) -> CSSPatch:
        """Apply consistent rounded corners to interactive elements."""
        css = f"""
/* 6. Rounded Corners (Consistency) */
.tab-background {{
  border-radius: {self.RADIUS['md']} !important;
}}
.toolbarbutton-1 {{
  border-radius: {self.RADIUS['lg']} !important;
}}
"""
        return CSSPatch('corners_rounded', css, 0.87)
    
    def _patch_titlebar_minimal(self) -> CSSPatch:
        """Minimize titlebar visual weight."""
        css = f"""
/* 7. Minimal Titlebar */
#titlebar {{
  padding-top: {self.SPACING['xs']} !important;
  padding-bottom: {self.SPACING['xs']} !important;
}}
.titlebar-label {{
  font-weight: 500 !important;
  font-size: 12px !important;
  letter-spacing: 0.2px !important;
}}
"""
        return CSSPatch('titlebar_minimal', css, 0.85)
    
    def _patch_button_hover_state(self) -> CSSPatch:
        """Clear hover state feedback (Consistency)."""
        css = f"""
/* 8. Button Hover State */
.toolbarbutton-1:hover:not([disabled]) {{
  background-color: {self.COLORS['accent_blue_light']} !important;
  border-radius: {self.RADIUS['lg']} !important;
}}
"""
        return CSSPatch('button_hover', css, 0.84)
    
    def _patch_border_separators(self) -> CSSPatch:
        """Subtle borders for separation (Hierarchy)."""
        css = f"""
/* 9. Border Separators */
#navigator-toolbox {{
  border-bottom: 1px solid {self.COLORS['separator']} !important;
}}
"""
        return CSSPatch('border_separators', css, 0.82)

def export_patches_to_json(patches: List[CSSPatch], path: str) -> None:
    """Save patches to JSON manifest."""
    data = [
        {'name': p.name, 'css': p.css, 'confidence': p.confidence}
        for p in patches
    ]
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)

if __name__ == '__main__':
    syn = HIGSynthesizer()
    patches = syn.synthesize_all()
    export_patches_to_json(patches, '/tmp/hig_patches_manifest.json')
    print(f'Synthesized {len(patches)} HIG patches → /tmp/hig_patches_manifest.json')
