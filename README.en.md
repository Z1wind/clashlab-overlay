<div align="center">

# ClashLab · Clash of Clans base annotator & recognizer

**Out-of-process · zero injection · screen-only** — screenshot → 4-corner calibration → auto-labeling → base scoring → tactics.

[![License: MIT](https://img.shields.io/badge/license-MIT-3da639.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.13-3776ab.svg)](requirements.txt)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-0078d4.svg)]()

[中文](README.md) · English

</div>

> Unofficial tool. Not affiliated with Supercell. Overlay-style tools may violate the game ToS — use at your own risk. MIT licensed: no telemetry, no servers, no account, no memory reading, no process injection.

![PANEL](docs/screenshots/panel.png)

## Download (v0.3.9)

| File | Size | What |
|---|---|---|
| [ClashLabAnnotator_v6.2.exe](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabAnnotator_v6.2.exe) | 217,640,104 B | Base annotator (portable exe) |
| [ClashLabOverlay_v1.2.exe](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabOverlay_v1.2.exe) | 109,353,578 B | Real-time overlay (HUD / panel / tactics) |
| [ClashLabOverlay_v1.2_config.zip](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabOverlay_v1.2_config.zip) | 18,041 B | Overlay config pack |

## Annotator in three steps

1. Click the four base corners (top → right → bottom → left; any order, auto-reordered).
2. Press space — the model labels the whole 44×44 grid, edge tiles included.
3. Fix mistakes: right-click deletes, click empty space to add; cyan dashed circles are missed-building candidates.

Shortcuts: space = auto-label · J = fill gaps · N/P = next/prev · 1–9 = pick building · Tab = palette · F = names · H = highlight · E = export · ? = help.

## Recognition model

Hybrid gate + ArcFace nearest-prototype classifier, 96px crops on a 44×44 grid.

| Metric | Value |
|---|---|
| Training data | 37 bases / 2,876 building instances (TH15 ×10, TH16 ×27) |
| Classes | 40 |
| Type accuracy | **99.0%** |
| Exact cell placement | **63.2%** |
| Detection coverage | **85.1%** |

In-training-set metrics; unseen bases will be lower. See [docs/RETRAIN.md](docs/RETRAIN.md).

## Development

    git clone https://github.com/Z1wind/clashlab-overlay.git
    cd clashlab-overlay
    python -m pip install -r requirements.txt
    python -m unittest discover -s tests
    python tools/desktop_app.py

Build the exe with [PACKAGING.md](PACKAGING.md).

## Credits

- Layout reference: [coclayout.com](https://coclayout.com/zh-CN)
- Scoring metrics ported from [clash-blueprint-engine](https://github.com/koniz-dev/clash-blueprint-engine) (MIT)
- Layout validation: [clash-of-clans-base-validator](https://github.com/Peter537/clash-of-clans-base-validator) (MIT)
- Building assets / official Chinese strings: [ClashKingAssets](https://github.com/ClashKingInc/ClashKingAssets)

## License

MIT. For learning and research only; follow Supercell's Terms of Service and local law.
