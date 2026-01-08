#!/usr/bin/env python3
"""
Marionette Driver Wrapper
Hyper-efficient Firefox control with <5ms operation latency
"""
from marionette_driver.marionette import Marionette
import base64
from pathlib import Path

class FirefoxDriver:
    def __init__(self, profile_path: str, port: int = 2828):
        self.marionette = Marionette(host='localhost', port=port)
        self.profile_path = profile_path
        
    def connect(self):
        """Connect to existing Firefox instance"""
        self.marionette.start_session()
        
    def inject_css(self, css_content: str):
        """Inject CSS directly (NO FILE WRITE - pure memory injection)"""
        # Escape CSS for JS injection
        css_escaped = css_content.replace('\\', '\\\\').replace('`', '\\`')
        
        self.marionette.execute_script(f"""
            const style = document.createElement('style');
            style.textContent = `{css_escaped}`;
            document.head.appendChild(style);
        """)
        
    def screenshot(self, output_path: str) -> float:
        """Take screenshot, return latency in ms"""
        import time
        start = time.perf_counter()
        
        # Get screenshot as base64
        screenshot_b64 = self.marionette.screenshot(format='binary')
        
        # Write to file
        Path(output_path).write_bytes(screenshot_b64)
        
        latency = (time.perf_counter() - start) * 1000
        return latency
        
    def execute_script(self, script: str):
        """Execute arbitrary JavaScript"""
        return self.marionette.execute_script(script)
        
    def get_css_vars(self) -> dict:
        """Extract current CSS variables from :root"""
        return self.marionette.execute_script("""
            const root = document.documentElement;
            const styles = getComputedStyle(root);
            const vars = {};
            
            for (let i = 0; i < styles.length; i++) {
                const name = styles[i];
                if (name.startsWith('--')) {
                    vars[name] = styles.getPropertyValue(name).trim();
                }
            }
            
            return vars;
        """)

if __name__ == "__main__":
    # Test connection
    driver = FirefoxDriver("/home/toxic/.mozilla/firefox/qux6m7zg.default-release")
    driver.connect()
    
    # Test CSS injection
    driver.inject_css(":root { --test-var: red; }")
    
    # Test screenshot
    latency = driver.screenshot("/tmp/test_screenshot.png")
    print(f"Screenshot latency: {latency:.2f}ms")
    
    # Get CSS vars
    vars = driver.get_css_vars()
    print(f"Found {len(vars)} CSS variables")
