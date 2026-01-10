#!/usr/bin/env tsx
/**
 * Firefox Hype Controller - Playwright-based Firefox automation
 * REPLACES custom Marionette driver - uses official Playwright Firefox
 * GOLDEN RULES: NO SLEEP (async), MS-FAST (<100ms CSS injection), EVIDENCE-GATED
 */
import { firefox, type Browser, type BrowserContext, type Page } from 'playwright-core';
import { watch, type FSWatcher } from 'chokidar';
import { readFile } from 'fs/promises';

export class FirefoxHypeController {
    private browser: Browser | null = null;
    private context: BrowserContext | null = null;
    private watcher: FSWatcher | null = null;

    /**
     * MS-FAST: Connect to existing Firefox via CDP (NOT launch maximized)
     * Firefox must be started with: --remote-debugging-port=9222
     */
    async connectToProfile(cdpPort: number = 9222): Promise<void> {
        console.log(`[CONNECT] Connecting to Firefox CDP on port ${cdpPort}...`);
        const start = performance.now();

        this.browser = await firefox.connectOverCDP(`http://localhost:${cdpPort}`);
        this.context = this.browser.contexts()[0];

        const latency = performance.now() - start;
        console.log(`[CONNECT] ✅ Connected in ${latency.toFixed(2)}ms`);
    }

    /**
     * REACTIVE: Inject CSS via CDP (0-copy memory injection)
     * Target: <100ms injection latency
     */
    async injectCSS(cssContent: string, pageUrl?: string): Promise<number> {
        const start = performance.now();

        let page: Page;
        if (pageUrl) {
            page = await this.getOrCreatePage(pageUrl);
        } else {
            const pages = this.context!.pages();
            page = pages[0] || await this.context!.newPage();
        }

        await page.addStyleTag({ content: cssContent });

        const latency = performance.now() - start;
        console.log(`[CSS-INJECT] ${latency.toFixed(2)}ms`);
        return latency;
    }

    /**
     * ASYNC: Hot-reload watcher with inotify (NO SLEEP)
     * Uses chokidar for cross-platform file watching with debounce
     */
    startCSSWatcher(cssPaths: string[], debounceMs: number = 50): void {
        console.log(`[WATCHER] Starting inotify watcher on ${cssPaths.length} path(s)...`);

        this.watcher = watch(cssPaths, {
            persistent: true,
            ignoreInitial: true,
            awaitWriteFinish: {
                stabilityThreshold: debounceMs,
                pollInterval: 10
            }
        });

        this.watcher.on('change', async (path) => {
            try {
                const css = await readFile(path, 'utf-8');
                const latency = await this.injectCSS(css);
                console.log(`[HOT-RELOAD] ${path} @ ${latency.toFixed(2)}ms`);
            } catch (error) {
                console.error(`[HOT-RELOAD] Failed to inject ${path}:`, error);
            }
        });

        console.log(`[WATCHER] ✅ Active with ${debounceMs}ms debounce`);
    }

    /**
     * EVIDENCE-GATED: Screenshot with latency metrics
     * Returns latency in milliseconds for performance tracking
     */
    async screenshot(outputPath: string, fullPage: boolean = false): Promise<number> {
        const start = performance.now();
        const page = this.context!.pages()[0];

        await page.screenshot({
            path: outputPath,
            fullPage,
            type: 'png'
        });

        const latency = performance.now() - start;
        console.log(`[SCREENSHOT] ${outputPath} @ ${latency.toFixed(2)}ms`);
        return latency;
    }

    /**
     * Helper: Get existing page or create new one at URL
     */
    private async getOrCreatePage(url: string): Promise<Page> {
        const pages = this.context!.pages();
        let page = pages.find(p => p.url() === url);

        if (!page) {
            page = await this.context!.newPage();
            await page.goto(url);
        }

        return page;
    }

    /**
     * Execute arbitrary JavaScript in browser context
     */
    async executeScript(script: string): Promise<any> {
        const page = this.context!.pages()[0];
        return page.evaluate(script);
    }

    /**
     * Graceful shutdown (NOT pkill -9)
     */
    async close(): Promise<void> {
        if (this.watcher) {
            await this.watcher.close();
            console.log(`[WATCHER] Stopped`);
        }

        if (this.browser) {
            await this.browser.close();
            console.log(`[BROWSER] Disconnected`);
        }
    }
}

// CLI Test
if (import.meta.url === `file://${process.argv[1]}`) {
    const controller = new FirefoxHypeController();

    try {
        await controller.connectToProfile(9222);

        // Test CSS injection
        const testCSS = ':root { --test-var: #ff0000; }';
        const latency = await controller.injectCSS(testCSS);
        console.log(`CSS injection latency: ${latency.toFixed(2)}ms`);

        // Test screenshot
        const screenshotLatency = await controller.screenshot('/tmp/firefox-hype-test.png');
        console.log(`Screenshot latency: ${screenshotLatency.toFixed(2)}ms`);

        await controller.close();
    } catch (error) {
        console.error('Test failed:', error);
        process.exit(1);
    }
}
