#!/usr/bin/env python3
import os
import shutil
import subprocess
from pathlib import Path

def heal_dock():
    print("🚀 Initializing Emergent Dock Unification...")

    apps_dir = Path("/home/toxic/.local/share/applications")
    quarantine_dir = apps_dir / "QUARANTINE_ICONS"
    quarantine_dir.mkdir(parents=True, exist_ok=True)

    # 0. Clean up any stray desktop files in the antigravity workspace that could create duplicates
    antigravity_apps = Path("/home/toxic/antigravity-white/home/.local/share/applications")
    if antigravity_apps.exists():
        for firefox_file in antigravity_apps.glob("*firefox*.desktop"):
            print(f"🧹 Removing duplicate from workspace: {firefox_file.name}")
            firefox_file.unlink()

    # 1. Broad Sweep: Quarantine all redundant firefox entries
    targets = list(apps_dir.glob("*firefox*"))
    for target in targets:
        if target.is_dir() and target.name == "QUARANTINE_ICONS":
            continue
        print(f"📦 Quarantining: {target.name}")
        shutil.move(str(target), str(quarantine_dir / target.name))

    # 2. Create the ONE TRUE "Liquid Firefox" entry
    master_desktop = apps_dir / "firefox-liquid.desktop"
    desktop_content = """[Desktop Entry]
Version=1.0
Type=Application
Name=Firefox Liquid
Comment=Jony Ive Performance Edition (Stabilized)
Exec=/home/toxic/.local/bin/firefox-liquid %u
Icon=firefox
Terminal=false
StartupNotify=true
StartupWMClass=firefox
Categories=Network;WebBrowser;
Actions=new-window;new-private-window;

[Desktop Action new-window]
Name=Open a New Window
Exec=/home/toxic/.local/bin/firefox-liquid --new-window

[Desktop Action new-private-window]
Name=Open a New Private Window
Exec=/home/toxic/.local/bin/firefox-liquid --private-window
"""
    master_desktop.write_text(desktop_content)
    print(f"✨ Master entry created: {master_desktop}")

    # 3. Kill current instances safely
    print("💀 Terminating actual Firefox browser processes...")
    # Use -x to match exact process name or be very specific with -f
    # We want to avoid killing the language server which has 'firefox' in its path
    subprocess.run(["pkill", "-9", "-x", "firefox"], check=False)
    subprocess.run(["pkill", "-9", "-f", "/usr/lib64/firefox/firefox"], check=False)

    # 4. Refresh GNOME shell (or similar) cache if possible
    # Not strictly necessary but helps

    # 5. Relaunch
    print("🏎️ Relaunching in Liquid Mode...")
    subprocess.Popen(["/home/toxic/.local/bin/firefox-liquid", "about:newtab"],
                     start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("✅ System Healed.")

if __name__ == "__main__":
    heal_dock()
