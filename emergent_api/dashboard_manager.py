from __future__ import annotations
import json
from pathlib import Path
from .telemetry_manager import TelemetryManager

class DashboardManager:
    """Generate a premium aesthetic dashboard for the pipeline"""

    TEMPLATE: Final[str] = """
<!DOCTYPE html>
<html>
<head>
    <title>Firefox Aesthetic Pipeline Dashboard</title>
    <style>
        body {{
            background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
            color: white;
            font-family: 'Inter', sans-serif;
            margin: 0;
            padding: 40px;
            display: flex;
            flex-direction: column;
            align-items: center;
        }}
        .glass {{
            background: rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 20px;
            padding: 30px;
            margin: 20px;
            width: 800px;
        }}
        h1 {{ margin-top: 0; font-weight: 200; letter-spacing: 2px; }}
        .metric {{ display: flex; justify-content: space-between; margin: 10px 0; }}
        .cycle {{ padding: 10px; border-bottom: 1px solid rgba(255, 255, 255, 0.1); }}
        .cycle:last-child {{ border: none; }}
        .tag {{ background: rgba(0, 255, 255, 0.2); padding: 2px 8px; border-radius: 5px; font-size: 0.8em; }}
    </style>
</head>
<body>
    <div class="glass">
        <h1>PIPELINE STATUS</h1>
        <div class="metric"><span>Active Cycle:</span> <span>{cycle}</span></div>
        <div class="metric"><span>CPU Usage:</span> <span>{cpu}%</span></div>
        <div class="metric"><span>Memory Usage:</span> <span>{mem} MB</span></div>
        <div class="metric"><span>GPU:</span> <span>{gpu}</span></div>
    </div>

    <div class="glass">
        <h1>CHRONOS HISTORY</h1>
        {history}
    </div>
</body>
</html>
"""

    @staticmethod
    def generate_dashboard(state_path: Path, output_path: Path) -> str:
        """Generate the HTML dashboard"""
        try:
            with open(state_path, "r") as f:
                state = json.load(f)
            
            stats = TelemetryManager.report()
            history_html = ""
            for action in reversed(state.get("actions", [])[-5:]):
                history_html += f'<div class="cycle"><b>{action["cluster_id"]}</b> <span class="tag">{action["timestamp"][:10]}</span><br/>{action["verified"]["excerpt"][:50]}...</div>'
            
            html = DashboardManager.TEMPLATE.format(
                cycle=state.get("cycle", "Unknown"),
                cpu=stats["proc"]["cpu"],
                mem=stats["proc"]["mem_mb"],
                gpu=stats["gpu"].get("gpu_util", "N/A"),
                history=history_html
            )
            
            output_path.write_text(html)
            return f"✓ Dashboard generated at {output_path}"
        except Exception as e:
            return f"ERROR: Dashboard generation failed: {str(e)}"
