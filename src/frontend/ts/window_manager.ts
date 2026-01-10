#!/usr/bin/env tsx
/**
 * Window Manager - TypeScript port from Python window_manager.py
 * GOLDEN RULE: NO SLEEP - uses async/await with wmctrl
 */
import { execSync, exec } from 'child_process';
import { promisify } from 'util';

const execAsync = promisify(exec);

export interface Window {
    wid: string;
    desktop: number;
    x: number;
    y: number;
    w: number;
    h: number;
    host: string;
    title: string;
}

/** Get all windows with geometry via wmctrl */
export async function getWindows(): Promise<Window[]> {
    try {
        const { stdout } = await execAsync('wmctrl -lG');
        const windows: Window[] = [];

        for (const line of stdout.trim().split('\n')) {
            if (!line) continue;
            const parts = line.split(/\s+/, 8);
            if (parts.length >= 8) {
                windows.push({
                    wid: parts[0],
                    desktop: parseInt(parts[1]),
                    x: parseInt(parts[2]),
                    y: parseInt(parts[3]),
                    w: parseInt(parts[4]),
                    h: parseInt(parts[5]),
                    host: parts[6],
                    title: parts[7]
                });
            }
        }
        return windows;
    } catch {
        return [];
    }
}

/** Find window by title fragment (case-insensitive) */
export async function findWindow(titleFragment: string): Promise<Window | null> {
    const windows = await getWindows();
    const lowerFrag = titleFragment.toLowerCase();
    return windows.find(w => w.title.toLowerCase().includes(lowerFrag)) || null;
}

/** Set window geometry - NO SLEEP, awaits wmctrl completion */
export async function setGeometry(
    wid: string,
    x: number,
    y: number,
    w: number,
    h: number,
    scale: number = 1.0
): Promise<void> {
    const sx = Math.floor(x * scale);
    const sy = Math.floor(y * scale);
    const sw = Math.floor(w * scale);
    const sh = Math.floor(h * scale);

    await execAsync(`wmctrl -i -r ${wid} -e 0,${sx},${sy},${sw},${sh}`);
    // NO SLEEP - wmctrl is synchronous, returns when complete
}

/** Set window state (add/remove/toggle maximized, fullscreen, etc) */
export async function setState(
    wid: string,
    action: 'add' | 'remove' | 'toggle',
    properties: string
): Promise<void> {
    await execAsync(`wmctrl -i -r ${wid} -b ${action},${properties}`);
}

/** Activate (raise and focus) window */
export async function activateWindow(wid: string): Promise<void> {
    await execAsync(`wmctrl -i -a ${wid}`);
}

// CLI Test
if (import.meta.url === `file://${process.argv[1]}`) {
    const windows = await getWindows();
    console.log(`Found ${windows.length} window(s):`);
    windows.forEach(w => {
        console.log(`  ${w.wid}: ${w.title.slice(0, 50)} @ (${w.x},${w.y}) ${w.w}x${w.h}`);
    });
}
