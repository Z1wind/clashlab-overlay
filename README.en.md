<div align="center">

# ClashLab · Clash of Clans tactical visualization

English · 简体中文（部落冲突战术可视化） · 繁體中文（部落衝突戰術視覺化） · HUD overlay · base recognition · defense scoring

**Out-of-process · zero injection · screen-only** — recon screenshot → calibration → recognition → defense scoring → tactical marks → real-time HUD.

[![License: MIT](https://img.shields.io/badge/license-MIT-3da639.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.13-3776ab.svg)](requirements.txt)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-0078d4.svg)]()

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · English

</div>

> Unofficial tool, not affiliated with Supercell. Overlay-style tools may violate the game ToS. MIT: no telemetry, no servers, no account, no memory reading, no injection.

![PANEL](docs/screenshots/panel.png)

## What it does

- **Real-time HUD overlay** — hero pathing, arrow regions, target marks drawn over the game window (click-through)
- **Map calibration** — 44×44 DLT homography, auto re-calibrating on window changes
- **Defense scoring** — 7 weighted metrics → 0–100 + S/A/B/C/D/F grade with weak-point directions
- **Weakness → tactics** — brief generated from core offset / air & ground coverage gaps
- **Queen arrow regions** — deploy ring + arrow lines + air-defense clustering → 2–4 candidate regions
- **Hero pathing** — post-arrow movement, damage estimate, ability timing
- **2D simulation** — candidate drop points and expected destruction

## Download (v0.3.9)

| File | Size | What |
|---|---|---|
| [ClashLabOverlay_v1.2.exe](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabOverlay_v1.2.exe) | 109,353,578 B | **Tactical overlay (main)** |
| [ClashLabOverlay_v1.2_config.zip](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabOverlay_v1.2_config.zip) | 18,041 B | Config pack |
| [ClashLabAnnotator_v6.3.exe](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabAnnotator_v6.3.exe) | 217,640,646 B | Companion annotator (optional) |

## Quick start

    git clone https://github.com/Z1wind/clashlab-overlay.git
    cd clashlab-overlay
    python -m pip install -r requirements.txt
    python run_overlay.py --show --mode HUD --always-on-top --run-seconds 8
    python -m unittest discover -s tests

Calibration: annotate a recon screenshot with the companion annotator → "Export HUD calibration" → the overlay adopts it at startup. See [docs/CALIB_FLOW.md](docs/CALIB_FLOW.md).

## Recognition model

- 42 bases / 3,828 building instances (TH15 ×10, TH16 ×32), 40 classes
- Type accuracy ~99%, exact cell placement **68.2%**, detection coverage **87.5%** (in-training-set)
- Rebuild / retrain: [docs/RETRAIN.md](docs/RETRAIN.md)

## Companion: base annotator

Labels buildings for the recognition model (gallery · 4-corner calibration · auto-labeling · export JSON).
Usage and model metrics: [annotator/README.md](annotator/README.md).

## Credits

- Layout reference: [coclayout.com](https://coclayout.com/zh-CN)
- Scoring metrics ported from [clash-blueprint-engine](https://github.com/koniz-dev/clash-blueprint-engine) (MIT)
- Building assets / official Chinese strings: [ClashKingAssets](https://github.com/ClashKingInc/ClashKingAssets)

## Known limitations

- Wall extraction is not implemented — compartment / wall-efficiency scores are N/A;
- Hero pathing and tactical templates are heuristics, not win-rate guarantees;
- Tested on Windows only (LDPlayer 1280×720); scrcpy / ADB are fallbacks;
- Recognition accuracy is capped by the amount of labels; TH13/14/17/18 have no model yet.

## License

MIT. For learning and research only.
