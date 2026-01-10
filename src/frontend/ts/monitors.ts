#!/usr/bin/env tsx
/**
 * Monitor Detection - TypeScript port from Python monitors.py  
 * Parses xrandr output for multi-monitor geometry
 */
import { execSync } from 'child_process';

export interface Monitor {
    name: string;
    width: number;
    height: number;
    offsetX: number;
    offsetY: number;
    isPrimary: boolean;
}

export function parseXrandr(): Monitor[] {
    try {
        const output = execSync('xrandr', { encoding: 'utf-8' });
        const monitors: Monitor[] = [];

        // Pattern: DP-1 connected primary 2560x1440+0+0
        const pattern = /(\S+)\s+connected\s+(primary\s+)?(\d+)x(\d+)\+(\d+)\+(\d+)/g;
        let match;

        while ((match = pattern.exec(output)) !== null) {
            monitors.push({
                name: match[1],
                isPrimary: !!match[2],
                width: parseInt(match[3]),
                height: parseInt(match[4]),
                offsetX: parseInt(match[5]),
                offsetY: parseInt(match[6])
            });
        }

        return monitors;
    } catch {
        return [];
    }
}

export function getMonitorByIndex(index: number): Monitor | null {
    const monitors = parseXrandr().sort((a, b) => a.offsetX - b.offsetX);
    return monitors[index] || null;
}

export function getMonitorByName(name: string): Monitor | null {
    return parseXrandr().find(m => m.name === name) || null;
}

export function detectScaling(): number {
    const monitors = parseXrandr();
    if (monitors.length === 0) return 1.0;

    try {
        const wmctrlOut = execSync('wmctrl -lG', { encoding: 'utf-8' });
        const totalWidth = monitors.reduce((sum, m) => sum + m.width, 0);
        let maxWmctrlX = 0;

        for (const line of wmctrlOut.trim().split('\n')) {
            const parts = line.split(/\s+/);
            if (parts.length >= 5) {
                const x = parseInt(parts[2]);
                maxWmctrlX = Math.max(maxWmctrlX, x);
            }
        }

        // If wmctrl reports coords ~2x physical, we need 0.5 input scaling
        return maxWmctrlX > totalWidth * 1.5 ? 0.5 : 1.0;
    } catch {
        return 1.0;
    }
}

// CLI Test
if (import.meta.url === `file://${process.argv[1]}`) {
    const monitors = parseXrandr().sort((a, b) => a.offsetX - b.offsetX);
    console.log(`Found ${monitors.length} monitor(s):`);
    monitors.forEach((m, i) => {
        const primary = m.isPrimary ? ' [PRIMARY]' : '';
        console.log(`  ${i}: ${m.name}${primary} - ${m.width}x${m.height} @ +${m.offsetX}+${m.offsetY}`);
    });
    console.log(`\nDetected WM scaling: ${detectScaling()}`);
}
