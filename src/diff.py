#!/usr/bin/env python3
"""
Visual Diff Engine using imagehash for perceptual comparison
"""
from PIL import Image
import imagehash
from pathlib import Path
import json

class VisualDiff:
    def __init__(self, baseline_dir: Path, threshold: float = 5.0):
        self.baseline_dir = baseline_dir
        self.threshold = threshold  # Hash distance threshold
        
    def save_baseline(self, name: str, screenshot_path: str):
        """Save screenshot as baseline"""
        baseline_path = self.baseline_dir / f"{name}.png"
        Path(screenshot_path).replace(baseline_path)
        
        # Save hash for fast comparison
        img = Image.open(baseline_path)
        img_hash = imagehash.phash(img)
        
        hash_path = self.baseline_dir / f"{name}.hash"
        hash_path.write_text(str(img_hash))
        
        return baseline_path
        
    def compare(self, name: str, screenshot_path: str) -> dict:
        """Compare screenshot to baseline, return diff metrics"""
        baseline_path = self.baseline_dir / f"{name}.png"
        
        if not baseline_path.exists():
            return {"error": "No baseline found", "similarity": 0}
        
        # Load images
        baseline = Image.open(baseline_path)
        current = Image.open(screenshot_path)
        
        # Perceptual hash comparison
        baseline_hash = imagehash.phash(baseline)
        current_hash = imagehash.phash(current)
        
        # Distance (0 = identical, higher = more different)
        distance = baseline_hash - current_hash
        
        # Calculate similarity percentage
        max_distance = 64  # For phash
        similarity = max(0, 100 - (distance / max_distance * 100))
        
        passed = distance <= self.threshold
        
        return {
            "distance": distance,
            "similarity": similarity,
            "threshold": self.threshold,
            "passed": passed,
            "baseline": str(baseline_path),
            "current": screenshot_path
        }

if __name__ == "__main__":
    # Test
    diff = VisualDiff(Path("/tmp/baselines"))
    diff.baseline_dir.mkdir(exist_ok=True)
    
    # Save baseline
    diff.save_baseline("test", "/tmp/test_screenshot.png")
    
    # Compare (should be identical)
    result = diff.compare("test", "/tmp/test_screenshot.png")
    print(f"Similarity: {result['similarity']:.2f}% (distance: {result['distance']})")
