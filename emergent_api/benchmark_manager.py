from __future__ import annotations
import time
import subprocess
from typing import Dict, Any
from .telemetry_manager import TelemetryManager
from .crash_manager import CrashManager

class BenchmarkManager:
    """Benchmark Firefox performance from cold start"""

    @staticmethod
    def run_benchmark(headless: bool = True, duration: int = 5) -> Dict[str, Any]:
        """Run a cold-start benchmark and return results"""
        # 1. Clean up
        CrashManager.kill_all()
        
        start_time = time.time()
        
        # 2. Launch
        CrashManager.launch_firefox(headless=headless)
        
        # 3. Wait for process to appear
        latencies = []
        pids = []
        for _ in range(40): # 4 seconds max
            pids = TelemetryManager.get_firefox_pids()
            if pids:
                break
            time.sleep(0.1)
        
        startup_time = time.time() - start_time
        
        if not pids:
            return {"error": "Firefox failed to start"}
            
        # 4. Sample usage
        peak_cpu = 0.0
        peak_mem = 0.0
        
        end_sampling = time.time() + duration
        while time.time() < end_sampling:
            stats = TelemetryManager.get_process_stats()
            if stats["cpu"] > peak_cpu: peak_cpu = stats["cpu"]
            if stats["mem_mb"] > peak_mem: peak_mem = stats["mem_mb"]
            time.sleep(0.5)
            
        # 5. Cleanup
        CrashManager.kill_all()
        
        return {
            "startup_latency_s": round(startup_time, 3),
            "peak_cpu_pct": round(peak_cpu, 1),
            "peak_mem_mb": round(peak_mem, 1)
        }
