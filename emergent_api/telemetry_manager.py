from __future__ import annotations
import subprocess
import os
from typing import Dict, Any, List

class TelemetryManager:
    """Monitor Firefox process and hardware utilization"""

    @staticmethod
    def get_firefox_pids() -> List[int]:
        """Get list of active firefox pids"""
        try:
            output = subprocess.check_output(["pgrep", "-x", "firefox"]).decode().split()
            return [int(p) for p in output]
        except Exception:
            return []

    @staticmethod
    def get_process_stats() -> Dict[str, float]:
        """Get aggregate CPU and Memory for all firefox processes"""
        pids = TelemetryManager.get_firefox_pids()
        if not pids:
            return {"cpu": 0.0, "mem_mb": 0.0, "count": 0}
            
        try:
            # %cpu, rss (in KB)
            cmd = ["ps", "-p", ",".join(map(str, pids)), "-o", "%cpu,rss", "--no-headers"]
            output = subprocess.check_output(cmd).decode().splitlines()
            
            total_cpu = 0.0
            total_rss_kb = 0
            for line in output:
                cpu, rss = line.strip().split()
                total_cpu += float(cpu)
                total_rss_kb += int(rss)
                
            return {
                "cpu": round(total_cpu, 1),
                "mem_mb": round(total_rss_kb / 1024, 1),
                "count": len(pids)
            }
        except Exception:
            return {"cpu": -1, "mem_mb": -1, "count": len(pids)}

    @staticmethod
    def get_gpu_stats() -> Dict[str, Any]:
        """Get GPU usage if nvidia-smi is available"""
        try:
            # Query utilization.gpu, utilization.memory, memory.used
            cmd = ["nvidia-smi", "--query-gpu=utilization.gpu,utilization.memory,memory.used", "--format=csv,noheader,nounits"]
            output = subprocess.check_output(cmd).decode().strip().split(",")
            return {
                "vendor": "NVIDIA",
                "gpu_util": f"{output[0].strip()}%",
                "mem_util": f"{output[1].strip()}%",
                "mem_used": f"{output[2].strip()} MiB"
            }
        except Exception:
            return {"vendor": "Unknown/Integrated", "gpu_util": "N/A"}

    @staticmethod
    def report() -> Dict[str, Any]:
        """Generate full telemetry report"""
        return {
            "proc": TelemetryManager.get_process_stats(),
            "gpu": TelemetryManager.get_gpu_stats()
        }
