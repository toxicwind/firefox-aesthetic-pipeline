"""CSS utilities and synthesis."""
from typing import List, Tuple, Optional
import json
from pathlib import Path
from .paths import CSS_BUILD_DIR


class CSSPatch:
    """Represents a CSS patch with metadata."""
    def __init__(self, name: str, rules: str, confidence: float = 1.0):
        self.name = name
        self.rules = rules
        self.confidence = confidence
    
    def to_dict(self):
        return {'name': self.name, 'rules': self.rules, 'confidence': self.confidence}


class CSSBuilder:
    """Build CSS rules programmatically."""
    
    @staticmethod
    def flatten_toolbar() -> CSSPatch:
        return CSSPatch(
            'toolbar_flatten',
            """#navigator-toolbox, #titlebar {
  backdrop-filter: none !important;
  background-color: #FFFFFF !important;
  border-bottom: 1px solid rgba(0, 0, 0, 0.06) !important;
  padding: 4px 8px !important;
}""",
            0.95
        )
    
    @staticmethod
    def simplify_tabs() -> CSSPatch:
        return CSSPatch(
            'tab_simplify',
            """.tab-background, .tab-background[selected] {
  border-radius: 6px !important;
  box-shadow: none !important;
  border: 1px solid rgba(0, 0, 0, 0.06) !important;
}
.tabbrowser-tab[selected] .tab-background {
  background-color: rgba(0, 122, 255, 0.08) !important;
  border-color: #007AFF !important;
}
.tabbrowser-tab {
  padding: 4px 12px !important;
  height: 36px !important;
  min-height: 36px !important;
}""",
            0.93
        )
    
    @staticmethod
    def subtle_accent() -> CSSPatch:
        return CSSPatch(
            'accent_subtle',
            """:root {
  --hig-accent: #007AFF !important;
}
.toolbarbutton-1:hover {
  background-color: rgba(0, 122, 255, 0.08) !important;
  border-radius: 8px !important;
}""",
            0.92
        )
    
    @staticmethod
    def spacing_harmony() -> CSSPatch:
        return CSSPatch(
            'spacing_harmony',
            """#TabsToolbar, .toolbar {
  padding: 4px 8px !important;
  gap: 4px !important;
}
.toolbarbutton-1 {
  padding: 4px !important;
}""",
            0.88
        )
    
    @staticmethod
    def all_foundation_patches() -> List[CSSPatch]:
        """Return all foundation HIG patches in order."""
        return [
            CSSBuilder.flatten_toolbar(),
            CSSBuilder.simplify_tabs(),
            CSSBuilder.subtle_accent(),
            CSSBuilder.spacing_harmony(),
            CSSPatch('shadows_none', '* {\n  box-shadow: none !important;\n}', 0.90),
            CSSPatch('corners_rounded', '.tab-background {\n  border-radius: 6px !important;\n}\n.toolbarbutton-1 {\n  border-radius: 8px !important;\n}', 0.87),
        ]
    
    @staticmethod
    def compile_to_string(patches: List[CSSPatch], header: str = '/* HIG-Derived Theme */\n') -> str:
        """Compile multiple patches into a single CSS string."""
        lines = [header]
        for patch in patches:
            lines.append(f'\n/* {patch.name} ({patch.confidence}) */\n{patch.rules}')
        return '\n'.join(lines)
    
    @staticmethod
    def export_patches_json(patches: List[CSSPatch], path: Optional[Path] = None) -> Path:
        """Export patches to JSON manifest in CSS build directory."""
        if path is None:
            path = CSS_BUILD_DIR / "patches_manifest.json"
        data = [p.to_dict() for p in patches]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2))
        return path
