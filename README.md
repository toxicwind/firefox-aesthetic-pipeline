<div align="center">

# 🌊 Firefox Liquid

### *Jony Ive Performance Edition*

[![Status](https://img.shields.io/badge/status-operational-00ff00?style=for-the-badge&logo=firefox&logoColor=white)](#)
[![Mode](https://img.shields.io/badge/mode-CHRONOS--FORGE-8b5cf6?style=for-the-badge)](#)
[![Entropy](https://img.shields.io/badge/entropy-stabilized-06b6d4?style=for-the-badge)](#)

*Zero shell scripts. Pure Python backplane. Semantic entropy clustering.*

[Features](#-features) • [Installation](#-installation) • [Architecture](#-architecture) • [Usage](#-usage)

</div>

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 🎨 **Visual Pipeline**
- HIG-compliant Monterey/WhiteSur themes
- Live CSS hot-reload via WebSocket
- Hardware-accelerated compositing
- Adaptive color system integration

</td>
<td width="50%">

### ⚡ **Performance Engine**
- NVIDIA/Wayland crash mitigation
- WebGPU hardening layer
- Profile-based isolation
- Zero-copy memory operations

</td>
</tr>
<tr>
<td width="50%">

### 🛠️ **Developer Tools**
- Unified `fx` CLI interface
- FastAPI REST control surface
- Playwright E2E verification
- Forensic AST excavation

</td>
<td width="50%">

### 🧬 **Architecture**
- Type-safe Python codebase
- No bash dependency hell
- Emergent API clustering
- Async-first operations

</td>
</tr>
</table>

## 🚀 Installation

```bash
# Clone with submodules
git clone --recursive https://github.com/toxicwind/firefox-aesthetic-pipeline
cd firefox-aesthetic-pipeline

# Install dependencies
pnpm install
pip install -r requirements.txt

# Initialize profiles
./fx init
```

## 📐 Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI[🔧 fx CLI]
        REST[🌐 FastAPI Server]
        WS[⚡ WebSocket]
    end
    
    subgraph "emergent_api Core"
        SHELL[shell_ops]
        E2E[e2e_ops]
        FORENSICS[forensics_ops]
        HIG[hig_ops]
        CSS[css_manager]
    end
    
    subgraph "Firefox Runtime"
        PROFILE[Liquid Profile]
        PREFS[user.js]
        CHROME[userChrome.css]
    end
    
    CLI --> SHELL
    REST --> E2E
    WS --> CSS
    
    SHELL --> PROFILE
    HIG --> CHROME
    CSS --> CHROME
    FORENSICS --> PREFS
    
    style CLI fill:#8b5cf6
    style REST fill:#06b6d4
    style WS fill:#10b981
```

## 💻 Usage

### Quick Start

```bash
# Launch Firefox Liquid
./fx launch

# Apply visual theme
./fx theme monterey-liquid

# Start development server
pnpm dev
```

### System Healing

```bash
# Unify dock entries (eliminates duplicate icons)
python3 heal_system.py

# Verify installation integrity
./fx diagnostics
```

### Advanced Operations

```bash
# Enable WebSocket hot-reload
./fx serve --live-reload

# NVIDIA/Wayland optimization
./fx optimize --hardware nvidia --display wayland

# Forensic mode (excavate legacy logic)
./fx excavate --target custom_broken_deprecated/
```

## 📁 Project Structure

```
firefox-aesthetic-pipeline/
├── emergent_api/          # Core Python API
│   ├── shell_ops.py       # Profile & process management
│   ├── e2e_ops.py         # Visual verification
│   ├── hig_ops.py         # HIG theme integration
│   └── css_manager.py     # Live CSS orchestration
├── css/                   # Compiled stylesheets
│   └── hig/              # HIG foundation
├── themes/                # Visual theme variants
│   └── whitesur/         # WhiteSur integration
├── vendor/                # External dependencies
│   └── WhiteSur-firefox-theme/
├── fx                     # Unified CLI entry point
└── heal_system.py        # Dock unification utility
```

## 🔧 Configuration

### Environment Variables

```bash
# Disable WebGPU (fallback for unstable drivers)
export FX_DISABLE_WEBGPU=1

# Enable debug logging
export FX_DEBUG=1

# Custom profile directory
export FX_PROFILE_DIR=~/.mozilla/firefox/custom.profile
```

### Firefox Preferences

Key optimizations in `user.js`:

```javascript
// Hardware acceleration
user_pref("gfx.webrender.all", true);
user_pref("layers.acceleration.force-enabled", true);

// Wayland optimization
user_pref("widget.wayland.use-move-to-rect", true);

// Theme integration
user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);
```

## 🎯 Status Matrix

| Component | Status | Version | Notes |
|-----------|--------|---------|-------|
| Core Pipeline | ✅ Operational | 2.0.0 | Zero shell scripts |
| CSS Hot-Reload | ✅ Operational | 1.5.0 | Sub-second latency |
| NVIDIA Fix | ✅ Stable | 1.2.0 | WebGPU hardening |
| HIG Integration | ✅ Complete | 1.0.0 | Monterey compliance |
| E2E Testing | 🔄 Active | 0.9.0 | Playwright backend |
| Forensics | 🔄 Experimental | 0.5.0 | AST excavation |

## 📚 Documentation

- [Architecture 2026](ARCHITECTURE_2026.md) — System design philosophy
- [WhiteSur Integration](WHITESUR_INTEGRATION.md) — Theme pipeline details
- [Async Migration](ASYNC_MIGRATION_COMPLETE.md) — Concurrency model
- [Start Here](START_HERE.md) — Developer onboarding

## 🤝 Contributing

This project follows semantic entropy clustering—not MVC. Before contributing:

1. Read [ARCHITECTURE_2026.md](ARCHITECTURE_2026.md)
2. Ensure zero shell script dependencies
3. Follow async-first patterns
4. Add E2E tests for visual changes

## 📄 License

See [LICENSE](LICENSE) for details.

---

<div align="center">

**Built with** 🔥 **by** [@toxicwind](https://github.com/toxicwind)

*Powered by Chronos-Forge • Gemini 3 Flash • GitHub Copilot*

</div>
