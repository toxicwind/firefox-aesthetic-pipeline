#!/usr/bin/env python3
"""Connect to Marionette (localhost:2828) and inject CSS into chrome context.

Usage: ./whitesur_live_mutator.py 'css rule string' [--once]
"""
import sys
import time

try:
    # marionette_driver exposes the Marionette class
    from marionette_driver.marionette import Marionette
except Exception as e:
    print("marionette driver package not available:", e)
    print("Please run: python3 -m pip install --user marionette-driver")
    sys.exit(2)

css = sys.argv[1] if len(sys.argv) > 1 else '/* no-op */'
client = Marionette('localhost', port=2828)
client.start_session()
try:
    client.set_context('chrome')
    js = r"""
var css = arguments[0];
var s = document.getElementById('emergent-style');
if (!s) { s = document.createElement('style'); s.id='emergent-style'; document.documentElement.appendChild(s); }
s.textContent = css;
return "OK";
"""
    res = client.execute_script(js, [css])
    print('Injected CSS, result:', res)
finally:
    client.delete_session()

print('Done')
