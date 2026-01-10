#!/usr/bin/env python3
"""Geometry verification and assertions."""
from window_manager import Window
from monitors import Monitor
from typing import Tuple

class VerificationError(Exception):
    pass

def verify_window_in_bounds(window: Window, expected_bounds: Tuple[int, int, int, int], tolerance: int = 100) -> bool:
    """Verify window is within expected bounds."""
    min_x, min_y, max_x, max_y = expected_bounds
    
    # Check if window center is within bounds
    center_x = window.x + window.w // 2
    center_y = window.y + window.h // 2
    
    in_bounds = (min_x - tolerance <= center_x <= max_x + tolerance and
                 min_y - tolerance <= center_y <= max_y + tolerance)
    
    return in_bounds

def verify_window_position(window: Window, expected_x: int, expected_y: int, tolerance: int = 100) -> bool:
    """Verify window is at expected position."""
    return (abs(window.x - expected_x) <= tolerance and
            abs(window.y - expected_y) <= tolerance)

def assert_geometry(window: Window, expected_x: int, expected_y: int, 
                   expected_w: int = None, expected_h: int = None,
                   tolerance: int = 100, name: str = "Window"):
    """Assert window geometry matches expectations."""
    if not verify_window_position(window, expected_x, expected_y, tolerance):
        raise VerificationError(
            f"{name} position mismatch!\n"
            f"  Expected: ({expected_x}, {expected_y})\n"
            f"  Actual: ({window.x}, {window.y})\n"
            f"  Delta: ({window.x - expected_x}, {window.y - expected_y})"
        )
    
    if expected_w is not None and abs(window.w - expected_w) > tolerance:
        raise VerificationError(
            f"{name} width mismatch! Expected ~{expected_w}, got {window.w}"
        )
    
    if expected_h is not None and abs(window.h - expected_h) > tolerance:
        raise VerificationError(
            f"{name} height mismatch! Expected ~{expected_h}, got {window.h}"
        )

def assert_on_monitor(window: Window, monitor: Monitor, tolerance: int = 100, name: str = "Window"):
    """Assert window is positioned on the specified monitor."""
    if not verify_window_in_bounds(window, monitor.bounds, tolerance):
        raise VerificationError(
            f"{name} not on monitor {monitor.name}!\n"
            f"  Monitor bounds: {monitor.bounds}\n"
            f"  Window position: ({window.x}, {window.y})"
        )

if __name__ == "__main__":
    print("Verifier module ready. Use from main orchestrator.")
