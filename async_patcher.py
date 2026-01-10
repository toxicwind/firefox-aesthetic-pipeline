#!/usr/bin/env python3
"""
CHRONOS-FORGE ASYNC PATCHER v13.1
==================================
Autonomous repo-wide async conversion tool.

Converts blocking operations to async/await:
- subprocess.run() → asyncio.create_subprocess_exec()
- subprocess.Popen() → asyncio.create_subprocess_exec()
- open() / read() / write() → aiofiles
- os.popen() → asyncio subprocess
- time.sleep() → asyncio.sleep()

Usage:
    python3 async_patcher.py --scan        # Dry run analysis
    python3 async_patcher.py --patch       # Apply patches
    python3 async_patcher.py --verify      # Verify patches
"""
import argparse
import ast
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Set, Dict
import subprocess
import json


@dataclass
class AsyncPatch:
    """Represents a single async conversion patch."""
    file_path: Path
    line_number: int
    old_pattern: str
    new_pattern: str
    severity: str  # 'critical', 'high', 'medium', 'low'
    category: str  # 'subprocess', 'file_io', 'sleep', 'network'


class AsyncPatcher:
    """Automated async/await conversion engine."""
    
    CRITICAL_FILES = [
        'autonomous_mutation_loop.py',
        'mutation_loop_hardened.py',
        'firefox_launcher.py',
        'capture.py',
        'driver.py',
        'window_manager.py',
    ]
    
    SUBPROCESS_PATTERNS = [
        (r'subprocess\.run\((.*?)\)', 'subprocess_run'),
        (r'subprocess\.Popen\((.*?)\)', 'subprocess_popen'),
        (r'subprocess\.call\((.*?)\)', 'subprocess_call'),
        (r'subprocess\.check_output\((.*?)\)', 'subprocess_check_output'),
        (r'os\.popen\((.*?)\)', 'os_popen'),
        (r'os\.system\((.*?)\)', 'os_system'),
    ]
    
    FILE_IO_PATTERNS = [
        (r'open\((.*?)\)', 'file_open'),
        (r'\.read\(\)', 'file_read'),
        (r'\.write\((.*?)\)', 'file_write'),
        (r'\.readlines\(\)', 'file_readlines'),
    ]
    
    SLEEP_PATTERNS = [
        (r'time\.sleep\((.*?)\)', 'time_sleep'),
    ]
    
    def __init__(self, root_dir: Path):
        self.root = root_dir
        self.patches: List[AsyncPatch] = []
        self.stats = {
            'files_scanned': 0,
            'blocking_calls': 0,
            'critical_issues': 0,
            'patches_generated': 0,
        }
    
    def scan_repository(self) -> List[AsyncPatch]:
        """Scan entire repository for blocking operations."""
        print('[CHRONOS] Initiating repository scan...')
        
        python_files = list(self.root.rglob('*.py'))
        self.stats['files_scanned'] = len(python_files)
        
        for py_file in python_files:
            if py_file.name == 'async_patcher.py':
                continue
            self._scan_file(py_file)
        
        self.stats['patches_generated'] = len(self.patches)
        return self.patches
    
    def _scan_file(self, file_path: Path):
        """Scan single file for blocking operations."""
        try:
            content = file_path.read_text()
            lines = content.split('\n')
            
            is_critical = file_path.name in self.CRITICAL_FILES
            
            for line_num, line in enumerate(lines, start=1):
                # Check subprocess patterns
                for pattern, pattern_type in self.SUBPROCESS_PATTERNS:
                    if re.search(pattern, line):
                        self._add_subprocess_patch(file_path, line_num, line, pattern_type, is_critical)
                
                # Check file I/O patterns
                for pattern, pattern_type in self.FILE_IO_PATTERNS:
                    if re.search(pattern, line) and 'with open' in line:
                        self._add_file_io_patch(file_path, line_num, line, pattern_type, is_critical)
                
                # Check sleep patterns
                for pattern, pattern_type in self.SLEEP_PATTERNS:
                    if re.search(pattern, line):
                        self._add_sleep_patch(file_path, line_num, line, is_critical)
        
        except Exception as e:
            print(f'[WARN] Could not scan {file_path}: {e}')
    
    def _add_subprocess_patch(self, file_path: Path, line_num: int, line: str, pattern_type: str, is_critical: bool):
        """Generate patch for subprocess calls."""
        severity = 'critical' if is_critical else 'high'
        
        if 'subprocess.run' in line:
            # Extract command and args
            # Convert: subprocess.run(['cmd', 'arg'], capture_output=True)
            # To: await asyncio.create_subprocess_exec('cmd', 'arg', stdout=PIPE, stderr=PIPE)
            new_pattern = self._convert_subprocess_run(line)
        elif 'subprocess.Popen' in line:
            new_pattern = self._convert_subprocess_popen(line)
        elif 'os.popen' in line:
            new_pattern = self._convert_os_popen(line)
        else:
            new_pattern = f"# TODO: Convert {line.strip()} to async"
        
        patch = AsyncPatch(
            file_path=file_path,
            line_number=line_num,
            old_pattern=line.strip(),
            new_pattern=new_pattern,
            severity=severity,
            category='subprocess'
        )
        self.patches.append(patch)
        self.stats['blocking_calls'] += 1
        if severity == 'critical':
            self.stats['critical_issues'] += 1
    
    def _convert_subprocess_run(self, line: str) -> str:
        """Convert subprocess.run to async equivalent."""
        indent = len(line) - len(line.lstrip())
        spaces = ' ' * indent
        
        # Simple heuristic conversion
        if 'capture_output=True' in line:
            return f"{spaces}proc = await asyncio.create_subprocess_exec(\n" \
                   f"{spaces}    # TODO: Extract command args from: {line.strip()}\n" \
                   f"{spaces}    stdout=asyncio.subprocess.PIPE,\n" \
                   f"{spaces}    stderr=asyncio.subprocess.PIPE\n" \
                   f"{spaces})\n" \
                   f"{spaces}stdout, stderr = await proc.communicate()"
        else:
            return f"{spaces}# TODO: Convert {line.strip()} to async subprocess"
    
    def _convert_subprocess_popen(self, line: str) -> str:
        """Convert subprocess.Popen to async equivalent."""
        indent = len(line) - len(line.lstrip())
        spaces = ' ' * indent
        return f"{spaces}# TODO: Convert Popen: {line.strip()}"
    
    def _convert_os_popen(self, line: str) -> str:
        """Convert os.popen to async equivalent."""
        indent = len(line) - len(line.lstrip())
        spaces = ' ' * indent
        return f"{spaces}# TODO: Convert os.popen: {line.strip()}"
    
    def _add_file_io_patch(self, file_path: Path, line_num: int, line: str, pattern_type: str, is_critical: bool):
        """Generate patch for file I/O operations."""
        severity = 'medium' if is_critical else 'low'
        
        # Convert: with open('file', 'r') as f:
        # To: async with aiofiles.open('file', 'r') as f:
        new_pattern = line.replace('with open', 'async with aiofiles.open')
        
        patch = AsyncPatch(
            file_path=file_path,
            line_number=line_num,
            old_pattern=line.strip(),
            new_pattern=new_pattern.strip(),
            severity=severity,
            category='file_io'
        )
        self.patches.append(patch)
        self.stats['blocking_calls'] += 1
    
    def _add_sleep_patch(self, file_path: Path, line_num: int, line: str, is_critical: bool):
        """Generate patch for time.sleep calls."""
        severity = 'high' if is_critical else 'medium'
        
        # Convert: time.sleep(1)
        # To: await asyncio.sleep(1)
        new_pattern = line.replace('time.sleep', 'await asyncio.sleep')
        
        patch = AsyncPatch(
            file_path=file_path,
            line_number=line_num,
            old_pattern=line.strip(),
            new_pattern=new_pattern.strip(),
            severity=severity,
            category='sleep'
        )
        self.patches.append(patch)
        self.stats['blocking_calls'] += 1
    
    def generate_report(self) -> str:
        """Generate comprehensive async migration report."""
        report = [
            "=" * 80,
            "CHRONOS-FORGE ASYNC MIGRATION REPORT",
            "=" * 80,
            "",
            f"Files Scanned: {self.stats['files_scanned']}",
            f"Blocking Calls Found: {self.stats['blocking_calls']}",
            f"Critical Issues: {self.stats['critical_issues']}",
            f"Patches Generated: {self.stats['patches_generated']}",
            "",
            "=" * 80,
            "PATCHES BY SEVERITY",
            "=" * 80,
            ""
        ]
        
        # Group by severity
        by_severity = {}
        for patch in self.patches:
            if patch.severity not in by_severity:
                by_severity[patch.severity] = []
            by_severity[patch.severity].append(patch)
        
        for severity in ['critical', 'high', 'medium', 'low']:
            if severity in by_severity:
                report.append(f"\n{severity.upper()}: {len(by_severity[severity])} issues")
                report.append("-" * 80)
                for patch in by_severity[severity][:10]:  # Show first 10
                    report.append(f"  [{patch.file_path.name}:{patch.line_number}] {patch.category}")
                    report.append(f"    OLD: {patch.old_pattern[:60]}")
                    report.append(f"    NEW: {patch.new_pattern[:60]}")
                    report.append("")
        
        return '\n'.join(report)
    
    def export_patches_json(self, output_path: Path):
        """Export patches to JSON for programmatic processing."""
        patches_data = [
            {
                'file': str(p.file_path.relative_to(self.root)),
                'line': p.line_number,
                'old': p.old_pattern,
                'new': p.new_pattern,
                'severity': p.severity,
                'category': p.category,
            }
            for p in self.patches
        ]
        
        output_path.write_text(json.dumps({
            'stats': self.stats,
            'patches': patches_data
        }, indent=2))
        print(f'[CHRONOS] Exported patches to {output_path}')
    
    def apply_critical_patches(self):
        """Apply only critical severity patches automatically."""
        print('[CHRONOS] Applying CRITICAL patches...')
        
        critical_patches = [p for p in self.patches if p.severity == 'critical']
        print(f'[CHRONOS] {len(critical_patches)} critical patches to apply')
        
        # Group by file
        by_file = {}
        for patch in critical_patches:
            if patch.file_path not in by_file:
                by_file[patch.file_path] = []
            by_file[patch.file_path].append(patch)
        
        for file_path, patches in by_file.items():
            print(f'[CHRONOS] Patching {file_path.name}...')
            # Note: Actual patching requires careful AST manipulation
            # For now, we generate a backup and TODO markers
            self._apply_file_patches(file_path, patches)
    
    def _apply_file_patches(self, file_path: Path, patches: List[AsyncPatch]):
        """Apply patches to a single file."""
        # Create backup
        backup_path = file_path.with_suffix('.py.async_backup')
        content = file_path.read_text()
        backup_path.write_text(content)
        
        lines = content.split('\n')
        
        # Sort patches by line number (reverse to avoid offset issues)
        patches.sort(key=lambda p: p.line_number, reverse=True)
        
        for patch in patches:
            line_idx = patch.line_number - 1
            if line_idx < len(lines):
                # Insert TODO comment
                indent = len(lines[line_idx]) - len(lines[line_idx].lstrip())
                lines.insert(line_idx, ' ' * indent + f'# [CHRONOS-ASYNC-TODO] {patch.category}')
        
        file_path.write_text('\n'.join(lines))
        print(f'  ✓ Added {len(patches)} TODO markers to {file_path.name}')


def main():
    parser = argparse.ArgumentParser(description='CHRONOS-FORGE Async Patcher')
    parser.add_argument('--scan', action='store_true', help='Scan and generate report')
    parser.add_argument('--patch', action='store_true', help='Apply critical patches')
    parser.add_argument('--verify', action='store_true', help='Verify async conversions')
    parser.add_argument('--output', type=str, default='async_patches.json', help='Output JSON file')
    
    args = parser.parse_args()
    
    root = Path(__file__).parent
    patcher = AsyncPatcher(root)
    
    if args.scan or not any([args.scan, args.patch, args.verify]):
        patches = patcher.scan_repository()
        print(patcher.generate_report())
        patcher.export_patches_json(root / args.output)
    
    if args.patch:
        patches = patcher.scan_repository()
        patcher.apply_critical_patches()
    
    if args.verify:
        print('[CHRONOS] Verification mode not yet implemented')


if __name__ == '__main__':
    main()
